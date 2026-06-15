"""Tests for Bing Search Service — validates Bing Web Search API v7 integration."""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock

from app.services.bing_search_service import BingSearchService
from app.services.search_service import SearchResult, SearchService


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def bing_service():
    """Create a BingSearchService instance with a fake API key."""
    with patch.object(BingSearchService, "__init__", lambda self: None):
        svc = BingSearchService()
        svc.api_key = "test-bing-key-12345"
        return svc


@pytest.fixture
def bing_service_no_key():
    """Create a BingSearchService instance without API key (demo mode)."""
    with patch.object(BingSearchService, "__init__", lambda self: None):
        svc = BingSearchService()
        svc.api_key = ""
        return svc


@pytest.fixture
def bing_service_placeholder_key():
    """Create a BingSearchService instance with placeholder key '...'."""
    with patch.object(BingSearchService, "__init__", lambda self: None):
        svc = BingSearchService()
        svc.api_key = "..."
        return svc


# ---------------------------------------------------------------------------
# 1. Bing API Endpoint and Headers
# ---------------------------------------------------------------------------

class TestBingApiConfiguration:
    """Verify Bing API endpoint URL and header format."""

    def test_base_url_is_bing_v7(self):
        """BASE_URL must point to Bing Web Search API v7."""
        assert BingSearchService.BASE_URL == "https://api.bing.microsoft.com/v7.0/search"

    @pytest.mark.asyncio
    async def test_request_headers_include_subscription_key(self, bing_service):
        """Bing API requests must use Ocp-Apim-Subscription-Key header."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"webPages": {"value": []}}
        mock_response.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                await bing_service.search(keywords="test")

            # Verify the call was made
            mock_get.assert_called_once()
            call_args = mock_get.call_args
            headers = call_args.kwargs.get("headers") or call_args[1].get("headers")
            assert "Ocp-Apim-Subscription-Key" in headers
            assert headers["Ocp-Apim-Subscription-Key"] == "test-bing-key-12345"


# ---------------------------------------------------------------------------
# 2. Search Parameters
# ---------------------------------------------------------------------------

class TestBingSearchParams:
    """Verify Bing API request parameters."""

    @pytest.mark.asyncio
    async def test_query_params_include_q_and_count(self, bing_service):
        """Bing API must send 'q' and 'count' parameters."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"webPages": {"value": []}}
        mock_response.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                await bing_service.search(keywords="laptop sleeve", country="USA", industry="electronics")

            call_args = mock_get.call_args
            params = call_args.kwargs.get("params") or call_args[1].get("params")
            assert "q" in params
            assert "laptop" in params["q"]
            assert "count" in params

    @pytest.mark.asyncio
    async def test_count_capped_at_50(self, bing_service):
        """Bing API count must be capped at 50."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"webPages": {"value": []}}
        mock_response.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                await bing_service.search(keywords="test", num_results=100)

            call_args = mock_get.call_args
            params = call_args.kwargs.get("params") or call_args[1].get("params")
            assert params["count"] == 50

    @pytest.mark.asyncio
    async def test_country_code_added_as_cc_param(self, bing_service):
        """When country is specified, 'cc' parameter should be added."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"webPages": {"value": []}}
        mock_response.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                await bing_service.search(keywords="test", country="USA")

            call_args = mock_get.call_args
            params = call_args.kwargs.get("params") or call_args[1].get("params")
            assert "cc" in params
            assert params["cc"] == "US"


# ---------------------------------------------------------------------------
# 3. Demo / Mock Mode
# ---------------------------------------------------------------------------

class TestBingMockMode:
    """Verify mock data fallback when API key is not configured."""

    @pytest.mark.asyncio
    async def test_no_api_key_returns_mock_results(self, bing_service_no_key):
        """When API key is empty, should return mock results."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await bing_service_no_key.search(keywords="laptop")
        assert isinstance(results, list)
        assert len(results) > 0
        assert all(isinstance(r, SearchResult) for r in results)

    @pytest.mark.asyncio
    async def test_placeholder_key_returns_mock_results(self, bing_service_placeholder_key):
        """When API key is '...', should return mock results."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await bing_service_placeholder_key.search(keywords="laptop")
        assert isinstance(results, list)
        assert len(results) > 0

    @pytest.mark.asyncio
    async def test_demo_mode_returns_mock_results(self, bing_service):
        """When DEMO_MODE is True, should return mock results even with API key."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = True
            results = await bing_service.search(keywords="laptop")
        assert isinstance(results, list)
        assert len(results) > 0

    @pytest.mark.asyncio
    async def test_mock_results_match_search_service(self):
        """BingSearchService._MOCK_RESULTS should reference SearchService._MOCK_RESULTS."""
        assert BingSearchService._MOCK_RESULTS is SearchService._MOCK_RESULTS

    @pytest.mark.asyncio
    async def test_mock_results_country_filter(self, bing_service_no_key):
        """Mock results should be filtered by country when specified."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await bing_service_no_key.search(keywords="laptop", country="Germany")
        for r in results:
            assert r.country.lower() == "germany"

    @pytest.mark.asyncio
    async def test_mock_results_num_results_limit(self, bing_service_no_key):
        """Mock results should respect num_results parameter."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await bing_service_no_key.search(keywords="laptop", num_results=2)
        assert len(results) <= 2


# ---------------------------------------------------------------------------
# 4. Bing API Response Parsing
# ---------------------------------------------------------------------------

class TestBingResponseParsing:
    """Verify correct parsing of Bing API JSON response."""

    @pytest.mark.asyncio
    async def test_parse_webPages_response(self, bing_service):
        """Should correctly parse webPages.value from Bing response."""
        bing_response = {
            "webPages": {
                "value": [
                    {
                        "name": "TestCompany - Laptop Accessories",
                        "url": "https://www.testcompany.com",
                        "snippet": "Leading distributor of laptop accessories in Germany.",
                    },
                    {
                        "name": "Another Corp | Computer Parts",
                        "url": "https://www.anothercorp.com",
                        "snippet": "Wholesale computer parts in USA.",
                    },
                ]
            }
        }

        mock_response = MagicMock()
        mock_response.json.return_value = bing_response
        mock_response.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                results = await bing_service.search(keywords="laptop", country="Germany")

        assert len(results) == 2
        assert results[0].title == "TestCompany - Laptop Accessories"
        assert results[0].link == "https://www.testcompany.com"
        assert results[0].snippet == "Leading distributor of laptop accessories in Germany."
        assert results[0].company_name == "TestCompany"  # extracted before dash
        assert results[1].company_name == "Another Corp"  # extracted before pipe

    @pytest.mark.asyncio
    async def test_empty_response_returns_empty_list(self, bing_service):
        """Bing API returning no webPages should yield empty list."""
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_response.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_response

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                results = await bing_service.search(keywords="nonexistent")

        assert results == []


# ---------------------------------------------------------------------------
# 5. Error Handling
# ---------------------------------------------------------------------------

class TestBingErrorHandling:
    """Verify error handling for Bing API failures."""

    @pytest.mark.asyncio
    async def test_http_error_raises_runtime_error(self, bing_service):
        """HTTP status error should raise RuntimeError."""
        import httpx

        mock_response = MagicMock()
        mock_response.status_code = 403
        mock_response.text = "Forbidden"

        http_error = httpx.HTTPStatusError(
            "403 Forbidden", request=MagicMock(), response=mock_response
        )

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = http_error

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                with pytest.raises(RuntimeError, match="Bing Search API error: 403"):
                    await bing_service.search(keywords="test")

    @pytest.mark.asyncio
    async def test_request_error_raises_runtime_error(self, bing_service):
        """Network request error should raise RuntimeError."""
        import httpx

        with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = httpx.RequestError("Connection timeout")

            with patch("app.config.settings") as mock_settings:
                mock_settings.DEMO_MODE = False
                with pytest.raises(RuntimeError, match="Bing Search API request failed"):
                    await bing_service.search(keywords="test")


# ---------------------------------------------------------------------------
# 6. Country Code Mapping
# ---------------------------------------------------------------------------

class TestCountryCodeMapping:
    """Verify country name to ISO code conversion."""

    def test_usa_mapping(self):
        assert BingSearchService._country_to_code("USA") == "US"

    def test_united_states_mapping(self):
        assert BingSearchService._country_to_code("united states") == "US"

    def test_uk_mapping(self):
        assert BingSearchService._country_to_code("UK") == "GB"

    def test_germany_mapping(self):
        assert BingSearchService._country_to_code("Germany") == "DE"

    def test_china_mapping(self):
        assert BingSearchService._country_to_code("China") == "CN"

    def test_japan_mapping(self):
        assert BingSearchService._country_to_code("Japan") == "JP"

    def test_unknown_country_returns_empty(self):
        assert BingSearchService._country_to_code("Atlantis") == ""

    def test_case_insensitive(self):
        assert BingSearchService._country_to_code("GERMANY") == "DE"
        assert BingSearchService._country_to_code("japan") == "JP"

    def test_whitespace_trimmed(self):
        assert BingSearchService._country_to_code("  USA  ") == "US"
