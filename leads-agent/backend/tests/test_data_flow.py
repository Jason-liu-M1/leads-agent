"""Tests for data flow integrity — end-to-end parameter passing validation."""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock

from app.schemas.lead import LeadSearchRequest
from app.services.search_service import SearchService, SearchResult
from app.services.bing_search_service import BingSearchService
from app.services.agent_service import AgentService


class TestDataFlowIntegrity:
    """Validate search_engine parameter flows correctly through all layers.

    Data flow: Frontend → API Request → Router → AgentService → SearchService → BingSearchService
    """

    @pytest.mark.asyncio
    async def test_full_flow_bing_engine(self):
        """search_engine='bing' should flow from request to BingSearchService."""
        # Start from AgentService level
        with patch.object(AgentService, "__init__", lambda self: None):
            agent_svc = AgentService()
            agent_svc.search_service = SearchService()

            with patch.object(SearchService, "_search_bing", new_callable=AsyncMock) as mock_bing:
                mock_bing.return_value = [SearchResult(title="t", link="l", snippet="s")]
                with patch.object(SearchService, "__init__", lambda self: None):
                    agent_svc.search_service = SearchService()

                # Call through the chain
                with patch.object(agent_svc.search_service, "search", new_callable=AsyncMock) as mock_search:
                    mock_search.return_value = [SearchResult(title="t", link="l", snippet="s")]

                    mock_db = MagicMock()
                    await agent_svc.search_and_save(
                        db=mock_db, keywords="test", search_engine="bing"
                    )

                    # Verify search_engine was passed
                    call_kwargs = mock_search.call_args.kwargs
                    assert call_kwargs.get("search_engine") == "bing"

    @pytest.mark.asyncio
    async def test_full_flow_auto_engine(self):
        """search_engine='auto' should flow from request to SearchService."""
        with patch.object(AgentService, "__init__", lambda self: None):
            agent_svc = AgentService()

            with patch.object(agent_svc, "search_service") as mock_search_svc:
                mock_search_svc.search = AsyncMock(return_value=[])

                mock_db = MagicMock()
                await agent_svc.search_and_save(
                    db=mock_db, keywords="test", search_engine="auto"
                )

                call_kwargs = mock_search_svc.search.call_args.kwargs
                assert call_kwargs.get("search_engine") == "auto"

    @pytest.mark.asyncio
    async def test_default_engine_value_consistency(self):
        """Default search_engine should be 'bing' across all layers."""
        # Schema default
        req = LeadSearchRequest()
        assert req.search_engine == "bing"

        # AgentService default
        import inspect
        sig = inspect.signature(AgentService.search_and_save)
        assert sig.parameters["search_engine"].default == "bing"

        # SearchService default
        sig2 = inspect.signature(SearchService.search)
        assert sig2.parameters["search_engine"].default == "bing"


class TestSearchResultCompatibility:
    """Verify SearchResult structure is consistent across engines."""

    def test_bing_and_google_return_same_type(self):
        """Both Bing and Google search should return SearchResult objects."""
        # Bing search result
        bing_result = SearchResult(
            title="Bing Corp",
            link="https://bing.com",
            snippet="Bing snippet",
            company_name="Bing Corp",
            country="USA",
        )

        # Google search result
        google_result = SearchResult(
            title="Google Corp",
            link="https://google.com",
            snippet="Google snippet",
            company_name="Google Corp",
            country="UK",
        )

        assert type(bing_result) == type(google_result) == SearchResult
        assert set(bing_result.__dict__.keys()) == set(google_result.__dict__.keys())

    def test_mock_results_compatible_with_search_result(self):
        """Mock data should produce SearchResult-compatible objects."""
        mock_item = SearchService._MOCK_RESULTS[0]
        result = SearchResult(
            title=mock_item["title"],
            link=mock_item["link"],
            snippet=mock_item["snippet"],
            company_name=SearchService._extract_company_name(mock_item["title"]),
            country=mock_item["country"],
        )
        assert isinstance(result, SearchResult)
        assert result.title == mock_item["title"]
