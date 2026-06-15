"""Bing Search service — wraps Bing Web Search API v7.

Bing API 在中国大陆可直接访问，无需代理，适合作为默认搜索引擎。
当 API key 未配置时，自动降级到 mock 数据。
"""

import logging
from typing import Optional

import httpx

from app.config import settings
from app.services.search_service import SearchResult, SearchService

logger = logging.getLogger(__name__)


class BingSearchService:
    """Service for searching potential customers via Bing Web Search API v7."""

    BASE_URL = "https://api.bing.microsoft.com/v7.0/search"

    def __init__(self):
        self.api_key = settings.BING_SEARCH_API_KEY

    # Demo mock 数据 — 与 SearchService 中保持一致
    _MOCK_RESULTS: list[dict] = SearchService._MOCK_RESULTS

    async def search(
        self,
        keywords: str,
        country: Optional[str] = None,
        industry: Optional[str] = None,
        num_results: int = 10,
    ) -> list[SearchResult]:
        """通过 Bing Web Search API 搜索潜在客户。

        Args:
            keywords: 搜索关键词。
            country: 目标国家，用于过滤。
            industry: 行业/领域，用于过滤。
            num_results: 返回结果数量上限。

        Returns:
            SearchResult 列表。

        Raises:
            RuntimeError: 当 API 调用失败且无 mock 数据可用时。
        """
        # 如果 API key 未配置，降级到 mock 数据
        if not self.api_key or self.api_key == "..." or settings.DEMO_MODE:
            logger.info("Bing API key 未配置或处于 Demo 模式，返回 mock 搜索结果")
            return self._get_mock_results(keywords, country, num_results)

        # 构建查询字符串
        query_parts = [keywords]
        if industry:
            query_parts.append(industry)
        if country:
            query_parts.append(country)
        query = " ".join(query_parts)

        # 构建请求参数
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
        }
        params = {
            "q": query,
            "count": min(num_results, 50),  # Bing 单次最多返回 50 条
            "mkt": "en-US",  # 默认市场为美国英语
        }

        # 如果指定了国家代码，添加 cc 参数
        if country:
            cc = self._country_to_code(country)
            if cc:
                params["cc"] = cc

        try:
            # 支持代理（Bing API 国内一般不需要，但保留选项）
            proxy = settings.HTTPS_PROXY or settings.HTTP_PROXY or None
            async with httpx.AsyncClient(timeout=30.0, proxy=proxy) as client:
                response = await client.get(self.BASE_URL, headers=headers, params=params)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPStatusError as e:
            logger.error("Bing Search API 返回 HTTP %s: %s", e.response.status_code, e.response.text)
            raise RuntimeError(f"Bing Search API error: {e.response.status_code}") from e
        except httpx.RequestError as e:
            logger.error("Bing Search API 请求失败: %s", str(e))
            raise RuntimeError(f"Bing Search API request failed: {str(e)}") from e

        # 从 Bing 响应中提取搜索结果
        results: list[SearchResult] = []
        web_pages = data.get("webPages", {})
        items = web_pages.get("value", [])

        for item in items:
            title = item.get("name", "")
            link = item.get("url", "")
            snippet = item.get("snippet", "")

            # 提取公司名称和国家
            company_name = SearchService._extract_company_name(title)
            country_val = country or SearchService._extract_country(snippet)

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
        """返回 mock 搜索结果（Demo 模式）。"""
        results: list[SearchResult] = []
        keyword_lower = keywords.lower()

        for item in self._MOCK_RESULTS:
            # 简单的关键词相关性过滤
            snippet_lower = item["snippet"].lower()
            title_lower = item["title"].lower()
            if keyword_lower in snippet_lower or keyword_lower in title_lower or keyword_lower in ["laptop", "sleeve", "case", "accessory", "computer"]:
                # 国家过滤
                if country and country.lower() != item["country"].lower():
                    continue
                results.append(
                    SearchResult(
                        title=item["title"],
                        link=item["link"],
                        snippet=item["snippet"],
                        company_name=SearchService._extract_company_name(item["title"]),
                        country=item["country"],
                    )
                )

        # 如果没有关键词匹配，返回全部（用于宽泛搜索）
        if not results:
            for item in self._MOCK_RESULTS:
                if country and country.lower() != item["country"].lower():
                    continue
                results.append(
                    SearchResult(
                        title=item["title"],
                        link=item["link"],
                        snippet=item["snippet"],
                        company_name=SearchService._extract_company_name(item["title"]),
                        country=item["country"],
                    )
                )

        return results[:num_results]

    @staticmethod
    def _country_to_code(country: str) -> str:
        """将国家名称转换为 ISO 3166-1 alpha-2 国家代码（用于 Bing cc 参数）。

        Args:
            country: 国家英文名称。

        Returns:
            对应的国家代码，未匹配则返回空字符串。
        """
        country_map = {
            "usa": "US",
            "united states": "US",
            "united states of america": "US",
            "uk": "GB",
            "united kingdom": "GB",
            "germany": "DE",
            "france": "FR",
            "japan": "JP",
            "china": "CN",
            "india": "IN",
            "brazil": "BR",
            "canada": "CA",
            "australia": "AU",
            "italy": "IT",
            "spain": "ES",
            "netherlands": "NL",
            "south korea": "KR",
            "korea": "KR",
            "mexico": "MX",
            "russia": "RU",
            "singapore": "SG",
            "malaysia": "MY",
            "thailand": "TH",
            "vietnam": "VN",
            "indonesia": "ID",
            "philippines": "PH",
            "new zealand": "NZ",
            "sweden": "SE",
            "norway": "NO",
            "denmark": "DK",
            "finland": "FI",
            "poland": "PL",
            "belgium": "BE",
            "switzerland": "CH",
            "austria": "AT",
            "ireland": "IE",
            "portugal": "PT",
            "turkey": "TR",
            "saudi arabia": "SA",
            "uae": "AE",
            "united arab emirates": "AE",
            "israel": "IL",
            "south africa": "ZA",
            "argentina": "AR",
            "chile": "CL",
            "colombia": "CO",
            "peru": "PE",
            "egypt": "EG",
        }
        return country_map.get(country.lower().strip(), "")
