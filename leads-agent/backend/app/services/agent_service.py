"""Agent service — orchestrates the full workflow: search → investigate → generate email.

Supports both OpenAI and Gemini as LLM backends.
"""

import json
import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.email_draft import EmailDraft
from app.models.lead import Lead
from app.models.product_profile import ProductProfile
from app.services.llm_service import LLMService
from app.services.gemini_service import GeminiService
from app.services.search_service import SearchService

logger = logging.getLogger(__name__)


class AgentService:
    """Orchestrates the complete lead discovery and engagement workflow.

    Coordinates between search and LLM services to:
    1. Search for potential customers
    2. Investigate company backgrounds (via OpenAI or Gemini)
    3. Generate cold email drafts
    """

    def __init__(self):
        self.search_service = SearchService()
        self.llm_service = LLMService()
        self.gemini_service = GeminiService()

    def _get_llm(self, engine: str = "openai"):
        """Get the appropriate LLM service based on engine choice.

        Args:
            engine: "openai" or "gemini"

        Returns:
            LLMService or GeminiService instance.
        """
        if engine == "gemini":
            return self.gemini_service
        return self.llm_service

    async def search_and_save(
        self,
        db: Session,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        source: str = "google",
        search_engine: str = "openai",
    ) -> list[Lead]:
        """Search for potential customers and save results to database.

        Args:
            db: Database session.
            keywords: Search keywords.
            country: Target country.
            industry: Target industry.
            source: Data source identifier.
            search_engine: Search engine to use ('bing', 'google', 'openai', 'gemini', 'auto').

        Returns:
            List of newly created Lead objects.
        """
        # Step 1: Search
        search_results = await self.search_service.search(
            keywords=keywords,
            country=country,
            industry=industry,
            search_engine=search_engine,
        )

        # Step 2: Save results as leads
        created_leads: list[Lead] = []
        for result in search_results:
            # Skip if company already exists
            existing = (
                db.query(Lead)
                .filter(Lead.company_name == result.company_name)
                .first()
            )
            if existing:
                continue

            lead = Lead(
                company_name=result.company_name,
                website=result.link,
                country=result.country,
                industry=industry or "",
                source_url=result.link,
                status="pending",
            )
            db.add(lead)
            created_leads.append(lead)

        db.commit()
        for lead in created_leads:
            db.refresh(lead)

        return created_leads

    async def investigate_company(self, db: Session, lead_id: int, engine: str = "openai") -> Company:
        """Investigate a company using LLM (OpenAI or Gemini).

        Uses LLM's knowledge + the lead's company info to generate
        a comprehensive business intelligence report.

        Args:
            db: Database session.
            lead_id: The ID of the lead to investigate.
            engine: LLM engine to use ("openai" or "gemini").

        Returns:
            The created or updated Company object.

        Raises:
            ValueError: If the lead is not found.
            RuntimeError: If LLM processing fails.
        """
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            raise ValueError(f"Lead with id {lead_id} not found")

        # Check if investigation already exists
        existing_company = (
            db.query(Company).filter(Company.lead_id == lead_id).first()
        )

        # Select LLM backend
        llm = self._get_llm(engine)

        # Use LLM to research the company (no Playwright scraping)
        company_info = llm.research_company(
            company_name=lead.company_name or "",
            website=lead.website or "",
            country=lead.country or "",
            industry=lead.industry or "",
            snippet=getattr(lead, "source_url", "") or "",
        )

        # Save to database
        if existing_company:
            company = existing_company
        else:
            company = Company(lead_id=lead_id)

        company.overview = company_info.get("overview")
        company.products = company_info.get("products")
        company.scale = company_info.get("scale")
        company.headquarters = company_info.get("headquarters")
        company.founded_year = company_info.get("founded_year")
        company.key_contacts = (
            json.dumps(company_info.get("key_contacts", []), ensure_ascii=False)
            if company_info.get("key_contacts")
            else None
        )
        company.raw_report = json.dumps(company_info, ensure_ascii=False, indent=2)
        company.scraped_at = __import__("datetime").datetime.utcnow()

        if not existing_company:
            db.add(company)

        # Update lead status
        lead.status = "investigated"

        db.commit()
        db.refresh(company)
        return company

    def generate_email(
        self,
        db: Session,
        lead_id: int,
        product_profile_id: Optional[int] = None,
        tone: str = "professional",
        custom_instructions: Optional[str] = None,
        engine: str = "openai",
    ) -> EmailDraft:
        """Generate a cold email draft for a lead.

        Args:
            db: Database session.
            lead_id: The ID of the target lead.
            product_profile_id: Optional product profile to use.
            tone: Email tone.
            custom_instructions: Additional instructions.
            engine: LLM engine to use ("openai" or "gemini").

        Returns:
            The created EmailDraft object.

        Raises:
            ValueError: If the lead or product profile is not found.
            RuntimeError: If email generation fails.
        """
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            raise ValueError(f"Lead with id {lead_id} not found")

        # Get company info
        company = db.query(Company).filter(Company.lead_id == lead_id).first()
        if not company:
            raise ValueError(f"No company investigation found for lead {lead_id}. Please investigate first.")

        company_info = {
            "overview": company.overview,
            "products": company.products,
            "scale": company.scale,
            "headquarters": company.headquarters,
            "founded_year": company.founded_year,
            "key_contacts": (
                json.loads(company.key_contacts)
                if company.key_contacts
                else []
            ),
        }

        # Get product info
        product_info = ""
        if product_profile_id:
            profile = (
                db.query(ProductProfile)
                .filter(ProductProfile.id == product_profile_id)
                .first()
            )
            if not profile:
                raise ValueError(f"Product profile with id {product_profile_id} not found")
            product_info = self._format_product_info(profile)
        else:
            # Use default profile
            default_profile = (
                db.query(ProductProfile)
                .filter(ProductProfile.is_default == True)
                .first()
            )
            if default_profile:
                product_info = self._format_product_info(default_profile)
            else:
                product_info = "General international trade products and services."

        # Select LLM backend
        llm = self._get_llm(engine)

        # Generate email via LLM
        email_result = llm.generate_cold_email(
            company_info=company_info,
            product_info=product_info,
            tone=tone,
            custom_instructions=custom_instructions,
        )

        # Save to database
        draft = EmailDraft(
            lead_id=lead_id,
            product_profile_id=product_profile_id,
            subject=email_result.get("subject", ""),
            body=email_result.get("body", ""),
            tone=tone,
        )
        db.add(draft)

        # Update lead status
        lead.status = "contacted"

        db.commit()
        db.refresh(draft)
        return draft

    @staticmethod
    def _format_product_info(profile: ProductProfile) -> str:
        """Format a product profile into a readable string for the LLM.

        Args:
            profile: The ProductProfile object.

        Returns:
            Formatted string representation.
        """
        parts = [f"Company: {profile.company_name}"]
        if profile.description:
            parts.append(f"Description: {profile.description}")
        if profile.main_products:
            parts.append(f"Main Products: {profile.main_products}")
        if profile.advantages:
            parts.append(f"Advantages: {profile.advantages}")
        if profile.target_markets:
            parts.append(f"Target Markets: {profile.target_markets}")
        return "\n".join(parts)
