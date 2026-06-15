"""Gemini LLM service — wraps Google Gemini API calls.

Provides the same interface as LLMService but uses Google's Gemini models
instead of OpenAI. Supports:
- Lead search (generate potential customer companies)
- Company research (business intelligence)
- Cold email generation
"""

import json
import logging
from typing import Any, Optional

import google.generativeai as genai

from app.config import settings
from app.utils.prompt_templates import (
    GENERATE_COLD_EMAIL_PROMPT,
    RESEARCH_COMPANY_PROMPT,
    SEARCH_LEADS_PROMPT,
)

logger = logging.getLogger(__name__)


class GeminiService:
    """Service for interacting with Google Gemini API."""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self._demo_mode = not self.api_key or self.api_key == "..."

        if not self._demo_mode:
            genai.configure(api_key=self.api_key)
            # Use Gemini 2.5 Flash for speed and cost efficiency
            self.model = genai.GenerativeModel(
                model_name="gemini-2.5-flash",
                generation_config=genai.GenerationConfig(
                    temperature=0.6,
                    max_output_tokens=4096,
                    response_mime_type="application/json",
                ),
            )
            logger.info("GeminiService initialized with model gemini-2.5-flash")
        else:
            self.model = None
            logger.info("GeminiService in demo mode (no API key)")

    def _call_gemini(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Make a Gemini API call and return parsed JSON.

        Args:
            system_prompt: The system instruction.
            user_prompt: The user message content.

        Returns:
            Parsed JSON dictionary.

        Raises:
            RuntimeError: If the API call fails or returns invalid JSON.
        """
        if self._demo_mode:
            raise RuntimeError("Gemini API key not configured")

        try:
            # Configure model with system instruction
            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash",
                system_instruction=system_prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.6,
                    max_output_tokens=4096,
                    response_mime_type="application/json",
                ),
            )

            response = model.generate_content(user_prompt)

            if not response.text:
                raise RuntimeError("Gemini returned empty response")

            result = json.loads(response.text)
            return result

        except json.JSONDecodeError as e:
            logger.error("Gemini returned invalid JSON: %s", str(e))
            raise RuntimeError("Gemini returned invalid JSON") from e
        except Exception as e:
            logger.error("Gemini API call failed: %s", str(e))
            raise RuntimeError(f"Gemini API call failed: {str(e)}") from e

    def search_leads(
        self,
        keywords: str,
        country: str = "",
        industry: str = "",
        num_results: int = 10,
    ) -> list[dict[str, Any]]:
        """Search for potential customer companies using Gemini.

        Args:
            keywords: Search keywords.
            country: Target country/region.
            industry: Target industry.
            num_results: Number of results to return.

        Returns:
            A list of dictionaries with keys: company_name, website,
            snippet, country.
        """
        if self._demo_mode:
            logger.info("Gemini demo mode: returning mock search leads")
            return self._mock_search_leads(keywords, country, num_results)

        prompt = SEARCH_LEADS_PROMPT.format(
            keywords=keywords,
            country=country or "Global",
            industry=industry or "General",
            num_results=num_results,
        )

        result = self._call_gemini(
            system_prompt="You are a B2B lead generation expert. Generate a list of real companies matching the criteria. Return valid JSON only.",
            user_prompt=prompt,
        )

        leads = result.get("leads", [])
        return leads

    def research_company(
        self,
        company_name: str,
        website: str,
        country: str,
        industry: str,
        snippet: str = "",
    ) -> dict[str, Any]:
        """Research a company using Gemini.

        Args:
            company_name: The company name.
            website: The company website URL.
            country: The company's country.
            industry: The industry/sector.
            snippet: Search result snippet about the company.

        Returns:
            A dictionary with business intelligence data.
        """
        if self._demo_mode:
            logger.info("Gemini demo mode: returning mock company research")
            return self._mock_research_company(company_name, website, country, industry)

        prompt = RESEARCH_COMPANY_PROMPT.format(
            company_name=company_name or "Unknown",
            website=website or "N/A",
            country=country or "Unknown",
            industry=industry or "General",
            snippet=snippet or "No search snippet available",
        )

        return self._call_gemini(
            system_prompt="You are a senior business intelligence analyst specializing in international trade. Analyze the company and return valid JSON only.",
            user_prompt=prompt,
        )

    def generate_cold_email(
        self,
        company_info: dict[str, Any],
        product_info: str,
        tone: str = "professional",
        custom_instructions: Optional[str] = None,
    ) -> dict[str, str]:
        """Generate a cold email draft using Gemini.

        Args:
            company_info: Structured information about the target company.
            product_info: Description of our product/service.
            tone: Email tone (professional, friendly, formal, casual).
            custom_instructions: Additional instructions for email generation.

        Returns:
            A dictionary with keys: subject, body.
        """
        if self._demo_mode:
            logger.info("Gemini demo mode: returning mock cold email")
            return self._mock_generate_cold_email(company_info, product_info, tone)

        company_info_str = json.dumps(company_info, ensure_ascii=False, indent=2)
        custom_section = (
            f"\n- Additional instructions: {custom_instructions}"
            if custom_instructions
            else ""
        )

        prompt = GENERATE_COLD_EMAIL_PROMPT.format(
            product_info=product_info,
            company_info=company_info_str,
            tone=tone,
            custom_instructions=custom_section,
        )

        return self._call_gemini(
            system_prompt="You are an expert B2B cold email writer. Generate a professional cold email. Return valid JSON only.",
            user_prompt=prompt,
        )

    # ── Mock data methods (for demo mode) ──────────────────────────────

    def _mock_search_leads(
        self, keywords: str, country: str, num_results: int
    ) -> list[dict[str, Any]]:
        """Return mock lead search results for demo mode."""
        mock_data = [
            {"company_name": "TechGear Solutions", "website": "https://www.techgearsolutions.com", "snippet": "Leading distributor of laptop accessories in Germany. Specializing in protective sleeves and cases for business professionals.", "country": "Germany"},
            {"company_name": "OfficePro Supplies", "website": "https://www.officeprosupplies.com", "snippet": "Wholesale supplier of office and computer accessories based in USA. Serving over 500 retail stores nationwide.", "country": "USA"},
            {"company_name": "Japan Digital Goods", "website": "https://www.japandigitalgoods.jp", "snippet": "Tokyo-based importer of digital accessories and laptop peripherals. Focusing on premium quality products for the Japanese market.", "country": "Japan"},
            {"company_name": "EuroTech Distribution", "website": "https://www.eurotechdist.eu", "snippet": "Pan-European distributor of IT accessories headquartered in Netherlands. Supplying major electronics retailers across EU.", "country": "Netherlands"},
            {"company_name": "SmartOffice Inc.", "website": "https://www.smartofficeinc.com", "snippet": "Canada's leading B2B technology supplier for corporate offices. Providing laptop accessories and protective gear to Fortune 500 companies.", "country": "Canada"},
        ]
        return mock_data[:num_results]

    def _mock_research_company(self, company_name: str, website: str, country: str, industry: str) -> dict[str, Any]:
        """Return mock company research for demo mode."""
        return {
            "overview": f"{company_name} is a leading distributor of laptop accessories and computer peripherals, serving B2B clients across their region with premium quality products.",
            "products": "Laptop sleeves, cases, bags, docking stations, and computer accessories",
            "scale": "Medium-sized company with 50-200 employees",
            "headquarters": country or "Regional headquarters",
            "founded_year": "2010",
            "key_contacts": [
                {"name": "Procurement Manager", "title": "Purchasing Director"}
            ],
            "purchasing_needs": "Laptop protection accessories, silicone sleeves, premium cases for business laptops",
            "partnership_opportunity": "Medium — likely interested in expanding product lines",
        }

    def _mock_generate_cold_email(
        self,
        company_info: dict[str, Any],
        product_info: str,
        tone: str = "professional",
    ) -> dict[str, str]:
        """Return mock cold email for demo mode."""
        company_name = company_info.get("company_name", "your company")
        return {
            "subject": f"Premium Silicone Laptop Sleeves - Partnership Opportunity with {company_name}",
            "body": f"""Dear Purchasing Team,

I hope this email finds you well. My name is Jason, and I represent UTOPAtouch, a manufacturer specializing in premium silicone laptop sleeves.

I came across {company_name} and was impressed by your focus on quality laptop accessories. I believe our S-touch silicone laptop sleeves would be a great addition to your product lineup.

**Why UTOPAtouch S-touch?**
- Premium food-grade silicone material, soft yet durable
- Perfect fit for 13" to 16" laptops
- Waterproof and shock-resistant protection
- Competitive wholesale pricing at $16-18 per unit
- MOQ: 500 units with custom branding options

Would you be open to a brief call next week to discuss how we can support your business?

Best regards,
Jason
UTOPAtouch
""",
        }
