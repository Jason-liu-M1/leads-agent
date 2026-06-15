"""Search service — 多搜索引擎路由器，支持 Bing / Google / OpenAI / Gemini / Auto 模式。

根据 search_engine 参数路由到对应的搜索引擎实现：
- "bing": 使用 Bing Web Search API v7（国内可用，推荐）
- "google": 使用 Google Custom Search JSON API
- "openai": 使用 OpenAI GPT-4o 生成潜在客户线索
- "gemini": 使用 Google Gemini 生成潜在客户线索
- "auto": 优先 OpenAI，失败则 fallback 到 Gemini → Bing → Google → mock
"""

import logging
from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """A single search result from the engine."""

    title: str
    link: str
    snippet: str
    company_name: str = ""
    country: str = ""


class SearchService:
    """多搜索引擎路由服务，根据配置选择 Bing / Google / OpenAI / Gemini 搜索引擎。

    支持五种模式：
    - "bing": 使用 Bing Web Search API v7
    - "google": 使用 Google Custom Search API
    - "openai": 使用 OpenAI GPT-4o 生成线索
    - "gemini": 使用 Google Gemini 生成线索
    - "auto": 优先 OpenAI，失败则 fallback 到 Gemini → Bing → Google → mock
    """

    BASE_URL = "https://www.googleapis.com/customsearch/v1"

    def __init__(self):
        self.api_key = settings.GOOGLE_SEARCH_API_KEY
        self.cx = settings.GOOGLE_SEARCH_CX

    # Demo mock data for laptop sleeve / computer accessories buyers
    _MOCK_RESULTS: list[dict] = [
        {
            "title": "TechGear Solutions - Laptop Accessories & Cases",
            "link": "https://www.techgearsolutions.com",
            "snippet": "Leading distributor of laptop accessories in Germany. We specialize in protective sleeves, cases, and bags for business professionals. Looking for high-quality silicone laptop sleeves for our B2B clients.",
            "country": "Germany",
        },
        {
            "title": "OfficePro Supplies | Computer Accessories Wholesale",
            "link": "https://www.officeprosupplies.com",
            "snippet": "Wholesale supplier of office and computer accessories based in USA. We serve over 500 retail stores nationwide. Currently expanding our premium laptop protection product line.",
            "country": "USA",
        },
        {
            "title": "Japan Digital Goods - ノートPCアクセサリー",
            "link": "https://www.japandigitalgoods.jp",
            "snippet": "Tokyo-based importer of digital accessories and laptop peripherals. We focus on premium quality products for the Japanese market. Seeking innovative silicone laptop sleeve suppliers.",
            "country": "Japan",
        },
        {
            "title": "EuroTech Distribution - IT Accessories Europe",
            "link": "https://www.eurotechdist.eu",
            "snippet": "Pan-European distributor of IT accessories headquartered in Netherlands. We supply major electronics retailers across EU. Interested in adding silicone laptop sleeves to our 2024 catalog.",
            "country": "Netherlands",
        },
        {
            "title": "SmartOffice Inc. - Business Technology Solutions",
            "link": "https://www.smartofficeinc.com",
            "snippet": "Canada's leading B2B technology supplier for corporate offices. We provide laptop accessories, docking stations, and protective gear to Fortune 500 companies.",
            "country": "Canada",
        },
        {
            "title": "UK Laptop Accessories Ltd - Wholesale & Retail",
            "link": "https://www.uklaptopaccessories.co.uk",
            "snippet": "UK-based wholesale distributor specializing in laptop bags, sleeves, and cases. Serving independent retailers and online marketplaces across the United Kingdom.",
            "country": "UK",
        },
        {
            "title": "Aussie Tech Gear - Computer Accessories Australia",
            "link": "https://www.aussietechgear.com.au",
            "snippet": "Australian importer and distributor of computer accessories. We focus on premium products for the Australian and New Zealand markets. Looking for durable silicone laptop sleeve manufacturers.",
            "country": "Australia",
        },
        {
            "title": "Korea Digital Mart - IT Accessories Import",
            "link": "https://www.koreadigitalmart.kr",
            "snippet": "Seoul-based IT accessory importer serving the Korean market. We specialize in premium laptop protection products for corporate and consumer segments.",
            "country": "South Korea",
        },
    ]

    async def search(
        self,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        num_results: int = 10,
        search_engine: str = "openai",
    ) -> list[SearchResult]:
        """根据搜索引擎配置路由搜索请求。

        Args:
            keywords: 搜索关键词。
            country: 目标国家，用于过滤。
            industry: 行业/领域，用于过滤。
            num_results: 返回结果数量上限。
            search_engine: 搜索引擎选择，可选值: "bing", "google", "openai", "gemini", "auto"。

        Returns:
            SearchResult 列表。
        """
        # 使用全局默认搜索引擎配置（如果未显式指定）
        engine = search_engine or settings.SEARCH_ENGINE

        # 参数校验
        valid_engines = {"bing", "google", "openai", "gemini", "auto"}
        if engine not in valid_engines:
            logger.warning("不支持的搜索引擎 '%s'，回退到 'auto' 模式", engine)
            engine = "auto"

        if engine == "bing":
            return await self._search_bing(keywords, country, industry, num_results)
        elif engine == "google":
            return await self._search_google(keywords, country, industry, num_results)
        elif engine == "openai":
            return await self._search_openai(keywords, country, industry, num_results)
        elif engine == "gemini":
            return await self._search_gemini(keywords, country, industry, num_results)
        else:  # auto
            return await self._search_auto(keywords, country, industry, num_results)

    async def _search_auto(
        self,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        num_results: int = 10,
    ) -> list[SearchResult]:
        """自动模式：优先 OpenAI，失败则尝试 Gemini → Bing → Google → mock。"""
        # 第一步：尝试 OpenAI
        try:
            results = await self._search_openai(keywords, country, industry, num_results)
            if results:
                logger.info("Auto 模式: OpenAI 搜索成功，返回 %d 条结果", len(results))
                return results
        except Exception as e:
            logger.warning("Auto 模式: OpenAI 搜索失败 (%s)，尝试 Gemini...", str(e))

        # 第二步：尝试 Gemini
        try:
            results = await self._search_gemini(keywords, country, industry, num_results)
            if results:
                logger.info("Auto 模式: Gemini 搜索成功，返回 %d 条结果", len(results))
                return results
        except Exception as e:
            logger.warning("Auto 模式: Gemini 搜索失败 (%s)，尝试 Bing...", str(e))

        # 第三步：尝试 Bing
        bing_key = settings.BING_SEARCH_API_KEY
        if bing_key and bing_key != "...":
            try:
                results = await self._search_bing(keywords, country, industry, num_results)
                if results:
                    logger.info("Auto 模式: Bing 搜索成功，返回 %d 条结果", len(results))
                    return results
            except Exception as e:
                logger.warning("Auto 模式: Bing 搜索失败 (%s)，尝试 Google...", str(e))
        else:
            logger.info("Auto 模式: Bing API key 未配置，跳过 Bing")

        # 第四步：尝试 Google
        google_key = settings.GOOGLE_SEARCH_API_KEY
        if google_key and google_key != "...":
            try:
                results = await self._search_google(keywords, country, industry, num_results)
                if results:
                    logger.info("Auto 模式: Google 搜索成功，返回 %d 条结果", len(results))
                    return results
            except Exception as e:
                logger.warning("Auto 模式: Google 搜索失败 (%s)，fallback 到 mock", str(e))
        else:
            logger.info("Auto 模式: Google API key 未配置，跳过 Google")

        # 第五步：Fallback 到 mock 数据
        logger.info("Auto 模式: 所有搜索引擎不可用，返回 mock 数据")
        return self._get_mock_results(keywords, country, num_results)

    async def _search_openai(
        self,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        num_results: int = 10,
    ) -> list[SearchResult]:
        """使用 OpenAI GPT-4o 生成潜在客户线索。"""
        from app.services.llm_service import LLMService

        llm = LLMService()
        leads = llm.search_leads(
            keywords=keywords,
            country=country or "",
            industry=industry or "",
            num_results=num_results,
        )

        results: list[SearchResult] = []
        for item in leads:
            results.append(
                SearchResult(
                    title=item.get("company_name", ""),
                    link=item.get("website", ""),
                    snippet=item.get("snippet", ""),
                    company_name=item.get("company_name", ""),
                    country=item.get("country", country or ""),
                )
            )

        return results

    async def _search_gemini(
        self,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        num_results: int = 10,
    ) -> list[SearchResult]:
        """使用 Google Gemini 生成潜在客户线索。"""
        from app.services.gemini_service import GeminiService

        gemini = GeminiService()
        leads = gemini.search_leads(
            keywords=keywords,
            country=country or "",
            industry=industry or "",
            num_results=num_results,
        )

        results: list[SearchResult] = []
        for item in leads:
            results.append(
                SearchResult(
                    title=item.get("company_name", ""),
                    link=item.get("website", ""),
                    snippet=item.get("snippet", ""),
                    company_name=item.get("company_name", ""),
                    country=item.get("country", country or ""),
                )
            )

        return results

    async def _search_bing(
        self,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        num_results: int = 10,
    ) -> list[SearchResult]:
        """使用 Bing Web Search API 搜索。"""
        from app.services.bing_search_service import BingSearchService

        bing_service = BingSearchService()

        # 如果 API key 未配置，直接降级到 mock
        if not bing_service.api_key or bing_service.api_key == "...":
            logger.info("Bing API key 未配置，返回 mock 搜索结果")
            return bing_service._get_mock_results(keywords, country, num_results)

        return await bing_service.search(
            keywords=keywords,
            country=country,
            industry=industry,
            num_results=num_results,
        )

    async def _search_google(
        self,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        num_results: int = 10,
    ) -> list[SearchResult]:
        """使用 Google Custom Search API 搜索。"""
        from app.config import settings

        # 如果 API keys 未配置，fallback 到 demo mock data
        if not self.api_key or self.api_key == "..." or settings.DEMO_MODE:
            logger.info("Google API key 未配置或 Demo 模式，返回 mock 搜索结果")
            return self._get_mock_results(keywords, country, num_results)

        # 构建查询字符串
        query_parts = [keywords]
        if industry:
            query_parts.append(industry)
        if country:
            query_parts.append(country)
        query = " ".join(query_parts)

        params = {
            "key": self.api_key,
            "cx": self.cx,
            "q": query,
            "num": min(num_results, 10),
        }

        try:
            # 支持代理（国内访问 Google 需要代理）
            proxy = settings.HTTPS_PROXY or settings.HTTP_PROXY or None
            proxies = proxy if proxy else None
            async with httpx.AsyncClient(timeout=30.0, proxy=proxies) as client:
                response = await client.get(self.BASE_URL, params=params)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPStatusError as e:
            logger.error("Google Search API 返回 HTTP %s: %s", e.response.status_code, e.response.text)
            raise RuntimeError(f"Search API error: {e.response.status_code}") from e
        except httpx.RequestError as e:
            logger.error("Google Search API 请求失败: %s", str(e))
            raise RuntimeError(f"Search API request failed: {str(e)}") from e

        results: list[SearchResult] = []
        items = data.get("items", [])
        for item in items:
            title = item.get("title", "")
            link = item.get("link", "")
            snippet = item.get("snippet", "")

            # 从标题中提取公司名称
            company_name = self._extract_company_name(title)
            country_val = country or self._extract_country(snippet)

            results.append(
                SearchResult(
                    title=title,
                    link=link,
                    snippet=snippet,
                    company_name=company_name,
                    country=country_val,
                )
            )

        return results

    def _get_mock_results(
        self,
        keywords: str,
        country: Optional[str] = None,
        num_results: int = 10,
    ) -> list[SearchResult]:
        """Return mock search results for demo mode."""
        results: list[SearchResult] = []
        keyword_lower = keywords.lower()

        for item in self._MOCK_RESULTS:
            # Simple relevance filtering
            snippet_lower = item["snippet"].lower()
            title_lower = item["title"].lower()
            if keyword_lower in snippet_lower or keyword_lower in title_lower or keyword_lower in ["laptop", "sleeve", "case", "accessory", "computer"]:
                # Country filter
                if country and country.lower() != item["country"].lower():
                    continue
                results.append(
                    SearchResult(
                        title=item["title"],
                        link=item["link"],
                        snippet=item["snippet"],
                        company_name=self._extract_company_name(item["title"]),
                        country=item["country"],
                    )
                )

        # If no keyword match, return all (for broad searches)
        if not results:
            for item in self._MOCK_RESULTS:
                if country and country.lower() != item["country"].lower():
                    continue
                results.append(
                    SearchResult(
                        title=item["title"],
                        link=item["link"],
                        snippet=item["snippet"],
                        company_name=self._extract_company_name(item["title"]),
                        country=item["country"],
                    )
                )

        return results[:num_results]

    @staticmethod
    def _extract_company_name(title: str) -> str:
        """Extract company name from search result title.

        Simple heuristic: take the part before the first dash or pipe.
        """
        for sep in [" - ", " | ", " – "]:
            if sep in title:
                return title.split(sep)[0].strip()
        return title.strip()

    @staticmethod
    def _extract_country(snippet: str) -> str:
        """Attempt to extract country from snippet text.

        This is a simple heuristic and may not always be accurate.
        """
        # Common country patterns in snippets
        country_keywords = [
            "USA", "UK", "Germany", "France", "Japan", "China",
            "India", "Brazil", "Canada", "Australia", "Italy",
            "Spain", "Netherlands", "South Korea", "Mexico",
        ]
        snippet_lower = snippet.lower()
        for country in country_keywords:
            if country.lower() in snippet_lower:
                return country
        return ""
