"""LLM service — wraps OpenAI GPT-4o API calls."""

import json
import logging
from typing import Any, Optional

from openai import OpenAI

from app.config import settings
from app.utils.prompt_templates import (
    EXTRACT_COMPANY_INFO_PROMPT,
    GENERATE_COLD_EMAIL_PROMPT,
    RESEARCH_COMPANY_PROMPT,
    SEARCH_LEADS_PROMPT,
)

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with OpenAI GPT-4o."""

    def __init__(self):
        # 支持代理（国内访问 OpenAI 需要代理）
        proxy = settings.HTTPS_PROXY or settings.HTTP_PROXY or None
        http_client = None
        if proxy:
            import httpx as _httpx
            http_client = _httpx.Client(proxy=proxy)
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY, http_client=http_client)
        self.model = "gpt-4o"
        self._demo_mode = not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "sk-..." or settings.OPENAI_API_KEY == "..."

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

    def research_company(self, company_name: str, website: str, country: str, industry: str, snippet: str = "") -> dict[str, Any]:
        """Research a company using OpenAI GPT-4o instead of web scraping.

        Uses OpenAI's knowledge + provided company details to generate
        a comprehensive business intelligence report.

        Args:
            company_name: The company name.
            website: The company website URL.
            country: The company's country.
            industry: The industry/sector.
            snippet: Search result snippet about the company.

        Returns:
            A dictionary with keys: overview, products, scale, headquarters,
            founded_year, key_contacts, purchasing_needs, partnership_opportunity.

        Raises:
            RuntimeError: If the LLM call fails or returns invalid JSON.
        """
        if self._demo_mode:
            logger.info("Demo mode: returning mock company research")
            return self._mock_research_company(company_name, website, country, industry)

        prompt = RESEARCH_COMPANY_PROMPT.format(
            company_name=company_name or "Unknown",
            website=website or "N/A",
            country=country or "Unknown",
            industry=industry or "General",
            snippet=snippet or "No search snippet available",
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a senior business intelligence analyst specializing in international trade. Analyze the company and return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.4,
                max_tokens=2000,
                response_format={"type": "json_object"},
            )

            content = response.choices[0].message.content
            result = json.loads(content)
            return result

        except json.JSONDecodeError as e:
            logger.error("LLM returned invalid JSON for company research: %s", str(e))
            raise RuntimeError("LLM returned invalid JSON for company research") from e
        except Exception as e:
            logger.error("LLM call failed for company research: %s", str(e))
            raise RuntimeError(f"LLM call failed: {str(e)}") from e

    def search_leads(
        self,
        keywords: str,
        country: str = "",
        industry: str = "",
        num_results: int = 10,
    ) -> list[dict[str, Any]]:
        """Search for potential customer companies using OpenAI GPT-4o.

        Uses OpenAI's knowledge to generate a list of real companies
        that match the search criteria, as an alternative to search APIs.

        Args:
            keywords: Search keywords.
            country: Target country/region.
            industry: Target industry.
            num_results: Number of results to return.

        Returns:
            A list of dictionaries, each with keys: company_name, website,
            snippet, country.

        Raises:
            RuntimeError: If the LLM call fails or returns invalid JSON.
        """
        if self._demo_mode:
            logger.info("Demo mode: returning mock search leads")
            return self._mock_search_leads(keywords, country, num_results)

        prompt = SEARCH_LEADS_PROMPT.format(
            keywords=keywords,
            country=country or "Global",
            industry=industry or "General",
            num_results=num_results,
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a B2B lead generation expert. Generate a list of real companies matching the criteria. Return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
                max_tokens=3000,
                response_format={"type": "json_object"},
            )

            content = response.choices[0].message.content
            result = json.loads(content)
            leads = result.get("leads", [])
            return leads

        except json.JSONDecodeError as e:
            logger.error("LLM returned invalid JSON for lead search: %s", str(e))
            raise RuntimeError("LLM returned invalid JSON for lead search") from e
        except Exception as e:
            logger.error("LLM call failed for lead search: %s", str(e))
            raise RuntimeError(f"LLM call failed: {str(e)}") from e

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

    def _mock_extract_company_info(self, raw_content: str) -> dict[str, Any]:
        """Return mock company info for demo mode."""
        return {
            "overview": "A leading distributor of laptop accessories and computer peripherals, serving B2B clients across their region with premium quality products.",
            "products": "Laptop sleeves, cases, bags, docking stations, and computer accessories",
            "scale": "Medium-sized company with 50-200 employees",
            "headquarters": "Regional headquarters",
            "founded_year": "2010",
            "key_contacts": [
                {"name": "Procurement Manager", "role": "Purchasing Director", "email": "procurement@example.com"}
            ],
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

Our products have been well-received in the European and North American markets, with clients reporting 40% higher customer satisfaction compared to traditional fabric sleeves.

Would you be open to a brief call next week to discuss how we can support your business? I'd be happy to send samples for your evaluation.

Looking forward to hearing from you.

Best regards,
Jason
UTOPAtouch
Email: jason@utopatouch.com
""",
        }

    def extract_company_info(self, raw_content: str) -> dict[str, Any]:
        """Extract structured company information from raw scraped content.

        Args:
            raw_content: The raw text content scraped from a company website.

        Returns:
            A dictionary with keys: overview, products, scale, headquarters,
            founded_year, key_contacts.

        Raises:
            RuntimeError: If the LLM call fails or returns invalid JSON.
        """
        if self._demo_mode:
            logger.info("Demo mode: returning mock company info")
            return self._mock_extract_company_info(raw_content)

        prompt = EXTRACT_COMPANY_INFO_PROMPT.format(raw_content=raw_content[:8000])

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a business intelligence analyst. Extract structured company information from the provided text. Return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=2000,
                response_format={"type": "json_object"},
            )

            content = response.choices[0].message.content
            result = json.loads(content)
            return result

        except json.JSONDecodeError as e:
            logger.error("LLM returned invalid JSON: %s", str(e))
            raise RuntimeError("LLM returned invalid JSON for company extraction") from e
        except Exception as e:
            logger.error("LLM call failed for company extraction: %s", str(e))
            raise RuntimeError(f"LLM call failed: {str(e)}") from e

    def generate_cold_email(
        self,
        company_info: dict[str, Any],
        product_info: str,
        tone: str = "professional",
        custom_instructions: Optional[str] = None,
    ) -> dict[str, str]:
        """Generate a cold email draft based on company and product information.

        Args:
            company_info: Structured information about the target company.
            product_info: Description of our product/service.
            tone: Email tone (professional, friendly, formal, casual).
            custom_instructions: Additional instructions for email generation.

        Returns:
            A dictionary with keys: subject, body.

        Raises:
            RuntimeError: If the LLM call fails or returns invalid JSON.
        """
        if self._demo_mode:
            logger.info("Demo mode: returning mock cold email")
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

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert B2B cold email writer. Generate a professional cold email. Return valid JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=2000,
                response_format={"type": "json_object"},
            )

            content = response.choices[0].message.content
            result = json.loads(content)
            return result

        except json.JSONDecodeError as e:
            logger.error("LLM returned invalid JSON for email: %s", str(e))
            raise RuntimeError("LLM returned invalid JSON for email generation") from e
        except Exception as e:
            logger.error("LLM call failed for email generation: %s", str(e))
            raise RuntimeError(f"LLM call failed: {str(e)}") from e
