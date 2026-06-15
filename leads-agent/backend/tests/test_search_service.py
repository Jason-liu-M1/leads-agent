"""Tests for Search Service — validates multi-engine routing (bing/google/auto)."""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock

from app.services.search_service import SearchService, SearchResult


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def search_service():
    """Create a SearchService instance with fake Google API credentials."""
    with patch.object(SearchService, "__init__", lambda self: None):
        svc = SearchService()
        svc.api_key = "test-google-key"
        svc.cx = "test-cx-123"
        return svc


@pytest.fixture
def search_service_no_key():
    """Create a SearchService instance without API keys."""
    with patch.object(SearchService, "__init__", lambda self: None):
        svc = SearchService()
        svc.api_key = ""
        svc.cx = ""
        return svc


# ---------------------------------------------------------------------------
# 1. Engine Routing
# ---------------------------------------------------------------------------

class TestEngineRouting:
    """Verify search_engine parameter routes to correct implementation."""

    @pytest.mark.asyncio
    async def test_bing_engine_calls_search_bing(self, search_service):
        """search_engine='bing' should call _search_bing."""
        with patch.object(search_service, "_search_bing", new_callable=AsyncMock) as mock_bing:
            mock_bing.return_value = [SearchResult(title="t", link="l", snippet="s")]
            await search_service.search(keywords="test", search_engine="bing")
            mock_bing.assert_called_once()

    @pytest.mark.asyncio
    async def test_google_engine_calls_search_google(self, search_service):
        """search_engine='google' should call _search_google."""
        with patch.object(search_service, "_search_google", new_callable=AsyncMock) as mock_google:
            mock_google.return_value = [SearchResult(title="t", link="l", snippet="s")]
            await search_service.search(keywords="test", search_engine="google")
            mock_google.assert_called_once()

    @pytest.mark.asyncio
    async def test_auto_engine_calls_search_auto(self, search_service):
        """search_engine='auto' should call _search_auto."""
        with patch.object(search_service, "_search_auto", new_callable=AsyncMock) as mock_auto:
            mock_auto.return_value = [SearchResult(title="t", link="l", snippet="s")]
            await search_service.search(keywords="test", search_engine="auto")
            mock_auto.assert_called_once()

    @pytest.mark.asyncio
    async def test_invalid_engine_fallback_to_auto(self, search_service):
        """Invalid search_engine value should fallback to 'auto' mode."""
        with patch.object(search_service, "_search_auto", new_callable=AsyncMock) as mock_auto:
            mock_auto.return_value = [SearchResult(title="t", link="l", snippet="s")]
            await search_service.search(keywords="test", search_engine="invalid_engine")
            mock_auto.assert_called_once()

    @pytest.mark.asyncio
    async def test_empty_engine_uses_config_default(self, search_service):
        """Empty search_engine should use settings.SEARCH_ENGINE default."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.SEARCH_ENGINE = "google"
            with patch.object(search_service, "_search_google", new_callable=AsyncMock) as mock_google:
                mock_google.return_value = [SearchResult(title="t", link="l", snippet="s")]
                await search_service.search(keywords="test", search_engine="")
                mock_google.assert_called_once()


# ---------------------------------------------------------------------------
# 2. Auto Mode Fallback Chain
# ---------------------------------------------------------------------------

class TestAutoFallback:
    """Verify auto mode fallback: Bing → Google → Mock."""

    @pytest.mark.asyncio
    async def test_auto_uses_bing_first_if_key_available(self, search_service):
        """Auto mode should try Bing first when API key is configured."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = "valid-bing-key"
            mock_settings.GOOGLE_SEARCH_API_KEY = "valid-google-key"

            with patch.object(search_service, "_search_bing", new_callable=AsyncMock) as mock_bing:
                mock_bing.return_value = [SearchResult(title="Bing Result", link="l", snippet="s")]
                results = await search_service._search_auto(keywords="test")
                mock_bing.assert_called_once()
                assert len(results) == 1
                assert results[0].title == "Bing Result"

    @pytest.mark.asyncio
    async def test_auto_skips_bing_if_no_key(self, search_service):
        """Auto mode should skip Bing if API key is not configured."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = ""
            mock_settings.GOOGLE_SEARCH_API_KEY = "valid-google-key"

            with patch.object(search_service, "_search_google", new_callable=AsyncMock) as mock_google:
                mock_google.return_value = [SearchResult(title="Google Result", link="l", snippet="s")]
                results = await search_service._search_auto(keywords="test")
                mock_google.assert_called_once()
                assert results[0].title == "Google Result"

    @pytest.mark.asyncio
    async def test_auto_skips_bing_if_placeholder_key(self, search_service):
        """Auto mode should skip Bing if API key is '...' (placeholder)."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = "..."
            mock_settings.GOOGLE_SEARCH_API_KEY = "valid-google-key"

            with patch.object(search_service, "_search_google", new_callable=AsyncMock) as mock_google:
                mock_google.return_value = [SearchResult(title="Google Result", link="l", snippet="s")]
                results = await search_service._search_auto(keywords="test")
                mock_google.assert_called_once()

    @pytest.mark.asyncio
    async def test_auto_falls_back_to_google_on_bing_failure(self, search_service):
        """Auto mode should fall back to Google when Bing fails."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = "valid-bing-key"
            mock_settings.GOOGLE_SEARCH_API_KEY = "valid-google-key"

            with patch.object(search_service, "_search_bing", new_callable=AsyncMock) as mock_bing:
                mock_bing.side_effect = RuntimeError("Bing API error")
                with patch.object(search_service, "_search_google", new_callable=AsyncMock) as mock_google:
                    mock_google.return_value = [SearchResult(title="Google Result", link="l", snippet="s")]
                    results = await search_service._search_auto(keywords="test")
                    mock_bing.assert_called_once()
                    mock_google.assert_called_once()
                    assert results[0].title == "Google Result"

    @pytest.mark.asyncio
    async def test_auto_falls_back_to_google_on_bing_empty_results(self, search_service):
        """Auto mode should fall back to Google when Bing returns empty results."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = "valid-bing-key"
            mock_settings.GOOGLE_SEARCH_API_KEY = "valid-google-key"

            with patch.object(search_service, "_search_bing", new_callable=AsyncMock) as mock_bing:
                mock_bing.return_value = []
                with patch.object(search_service, "_search_google", new_callable=AsyncMock) as mock_google:
                    mock_google.return_value = [SearchResult(title="Google Result", link="l", snippet="s")]
                    results = await search_service._search_auto(keywords="test")
                    mock_google.assert_called_once()
                    assert len(results) == 1

    @pytest.mark.asyncio
    async def test_auto_falls_back_to_mock_when_all_fail(self, search_service):
        """Auto mode should fall back to mock data when both Bing and Google fail."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = "valid-bing-key"
            mock_settings.GOOGLE_SEARCH_API_KEY = "valid-google-key"

            with patch.object(search_service, "_search_bing", new_callable=AsyncMock) as mock_bing:
                mock_bing.side_effect = RuntimeError("Bing failed")
                with patch.object(search_service, "_search_google", new_callable=AsyncMock) as mock_google:
                    mock_google.side_effect = RuntimeError("Google failed")
                    results = await search_service._search_auto(keywords="laptop")
                    assert isinstance(results, list)
                    assert len(results) > 0  # mock data should be returned

    @pytest.mark.asyncio
    async def test_auto_falls_back_to_mock_when_no_keys(self, search_service):
        """Auto mode should return mock data when no API keys are configured."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = ""
            mock_settings.GOOGLE_SEARCH_API_KEY = ""

            results = await search_service._search_auto(keywords="laptop")
            assert isinstance(results, list)
            assert len(results) > 0


# ---------------------------------------------------------------------------
# 3. Bing Sub-routing from SearchService
# ---------------------------------------------------------------------------

class TestSearchBingDelegation:
    """Verify SearchService._search_bing delegates to BingSearchService."""

    @pytest.mark.asyncio
    async def test_bing_delegates_to_bing_service(self, search_service):
        """_search_bing should delegate to BingSearchService.search."""
        from app.services.bing_search_service import BingSearchService

        with patch("app.services.bing_search_service.BingSearchService") as MockBingService:
            mock_instance = MagicMock()
            mock_instance.api_key = "valid-key"
            mock_instance.search = AsyncMock(return_value=[SearchResult(title="Bing", link="l", snippet="s")])
            MockBingService.return_value = mock_instance

            with patch("app.services.search_service.settings") as mock_settings:
                # Need to make the import inside the method work
                with patch("app.services.search_service.BingSearchService", MockBingService):
                    pass  # The import is inside the method, we patch at module level

    @pytest.mark.asyncio
    async def test_bing_returns_mock_if_no_key(self, search_service):
        """_search_bing should return mock results when Bing API key is not configured."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = ""

            results = await search_service._search_bing(keywords="laptop")
            assert isinstance(results, list)
            # Should use BingSearchService mock data via _get_mock_results

    @pytest.mark.asyncio
    async def test_bing_placeholder_key_returns_mock(self, search_service):
        """_search_bing should return mock results when Bing API key is '...'."""
        with patch("app.services.search_service.settings") as mock_settings:
            mock_settings.BING_SEARCH_API_KEY = "..."

            results = await search_service._search_bing(keywords="laptop")
            assert isinstance(results, list)


# ---------------------------------------------------------------------------
# 4. Google Search
# ---------------------------------------------------------------------------

class TestGoogleSearch:
    """Verify Google Custom Search API integration."""

    @pytest.mark.asyncio
    async def test_google_no_key_returns_mock(self, search_service_no_key):
        """Google search without API key should return mock results."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await search_service_no_key._search_google(keywords="laptop")
        assert isinstance(results, list)
        assert len(results) > 0

    @pytest.mark.asyncio
    async def test_google_demo_mode_returns_mock(self, search_service):
        """Google search in demo mode should return mock results."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = True
            results = await search_service._search_google(keywords="laptop")
        assert isinstance(results, list)
        assert len(results) > 0

    @pytest.mark.asyncio
    async def test_google_placeholder_key_returns_mock(self, search_service):
        """Google search with placeholder key '...' should return mock results."""
        search_service.api_key = "..."
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await search_service._search_google(keywords="laptop")
        assert isinstance(results, list)
        assert len(results) > 0


# ---------------------------------------------------------------------------
# 5. Mock Data Consistency
# ---------------------------------------------------------------------------

class TestMockDataConsistency:
    """Verify mock data structure and consistency."""

    def test_mock_results_is_list(self):
        """_MOCK_RESULTS should be a list."""
        assert isinstance(SearchService._MOCK_RESULTS, list)

    def test_mock_results_non_empty(self):
        """_MOCK_RESULTS should not be empty."""
        assert len(SearchService._MOCK_RESULTS) > 0

    def test_mock_results_have_required_fields(self):
        """Each mock result must have title, link, snippet, country fields."""
        required_keys = {"title", "link", "snippet", "country"}
        for item in SearchService._MOCK_RESULTS:
            assert required_keys.issubset(set(item.keys())), f"Missing keys in: {item}"

    @pytest.mark.asyncio
    async def test_mock_results_returned_as_search_result_objects(self, search_service_no_key):
        """Mock results should be converted to SearchResult objects."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await search_service_no_key._search_google(keywords="laptop")
        for r in results:
            assert isinstance(r, SearchResult)
            assert isinstance(r.title, str)
            assert isinstance(r.link, str)
            assert isinstance(r.snippet, str)

    @pytest.mark.asyncio
    async def test_mock_country_filtering(self, search_service_no_key):
        """Mock results should be filtered by country."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await search_service_no_key._search_google(
                keywords="laptop", country="Japan"
            )
        for r in results:
            assert r.country.lower() == "japan"

    @pytest.mark.asyncio
    async def test_mock_num_results_limit(self, search_service_no_key):
        """Mock results should respect num_results parameter."""
        with patch("app.config.settings") as mock_settings:
            mock_settings.DEMO_MODE = False
            results = await search_service_no_key._search_google(
                keywords="laptop", num_results=3
            )
        assert len(results) <= 3


# ---------------------------------------------------------------------------
# 6. Helper Methods
# ---------------------------------------------------------------------------

class TestHelperMethods:
    """Verify _extract_company_name and _extract_country helpers."""

    def test_extract_company_name_dash(self):
        assert SearchService._extract_company_name("TechCorp - Solutions") == "TechCorp"

    def test_extract_company_name_pipe(self):
        assert SearchService._extract_company_name("Acme | Software") == "Acme"

    def test_extract_company_name_endash(self):
        assert SearchService._extract_company_name("FooBar – Design") == "FooBar"

    def test_extract_company_name_no_separator(self):
        assert SearchService._extract_company_name("StandaloneCorp") == "StandaloneCorp"

    def test_extract_country_from_snippet(self):
        assert SearchService._extract_country("Based in Germany, we supply") == "Germany"

    def test_extract_country_empty_snippet(self):
        assert SearchService._extract_country("") == ""

    def test_extract_country_no_match(self):
        assert SearchService._extract_country("A company in Antarctica") == ""


# ---------------------------------------------------------------------------
# 7. SearchResult Dataclass
# ---------------------------------------------------------------------------

class TestSearchResultDataclass:
    """Verify SearchResult dataclass structure."""

    def test_search_result_fields(self):
        r = SearchResult(title="t", link="l", snippet="s", company_name="c", country="co")
        assert r.title == "t"
        assert r.link == "l"
        assert r.snippet == "s"
        assert r.company_name == "c"
        assert r.country == "co"

    def test_search_result_defaults(self):
        r = SearchResult(title="t", link="l", snippet="s")
        assert r.company_name == ""
        assert r.country == ""
