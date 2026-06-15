"""Tests for Agent Service — validates search_engine parameter passthrough."""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock

from app.services.agent_service import AgentService
from app.services.search_service import SearchResult


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def agent_service():
    """Create an AgentService with mocked dependencies."""
    with patch.object(AgentService, "__init__", lambda self: None):
        svc = AgentService()
        svc.search_service = MagicMock()
        svc.scraping_service = MagicMock()
        svc.llm_service = MagicMock()
        return svc


# ---------------------------------------------------------------------------
# 1. search_and_save — search_engine passthrough
# ---------------------------------------------------------------------------

class TestSearchEnginePassthrough:
    """Verify search_engine parameter is passed from AgentService to SearchService."""

    @pytest.mark.asyncio
    async def test_search_engine_bing_passed_through(self, agent_service):
        """search_engine='bing' should be passed to search_service.search."""
        agent_service.search_service.search = AsyncMock(return_value=[])

        mock_db = MagicMock()
        await agent_service.search_and_save(
            db=mock_db, keywords="test", search_engine="bing"
        )

        agent_service.search_service.search.assert_called_once()
        call_kwargs = agent_service.search_service.search.call_args
        assert call_kwargs.kwargs.get("search_engine") == "bing" or \
               (len(call_kwargs.args) > 0 and "bing" in str(call_kwargs))

    @pytest.mark.asyncio
    async def test_search_engine_google_passed_through(self, agent_service):
        """search_engine='google' should be passed to search_service.search."""
        agent_service.search_service.search = AsyncMock(return_value=[])

        mock_db = MagicMock()
        await agent_service.search_and_save(
            db=mock_db, keywords="test", search_engine="google"
        )

        call_kwargs = agent_service.search_service.search.call_args
        assert call_kwargs.kwargs.get("search_engine") == "google"

    @pytest.mark.asyncio
    async def test_search_engine_auto_passed_through(self, agent_service):
        """search_engine='auto' should be passed to search_service.search."""
        agent_service.search_service.search = AsyncMock(return_value=[])

        mock_db = MagicMock()
        await agent_service.search_and_save(
            db=mock_db, keywords="test", search_engine="auto"
        )

        call_kwargs = agent_service.search_service.search.call_args
        assert call_kwargs.kwargs.get("search_engine") == "auto"

    @pytest.mark.asyncio
    async def test_default_search_engine_is_bing(self, agent_service):
        """Default search_engine in search_and_save should be 'bing'."""
        agent_service.search_service.search = AsyncMock(return_value=[])

        mock_db = MagicMock()
        # Call without search_engine parameter
        await agent_service.search_and_save(
            db=mock_db, keywords="test"
        )

        call_kwargs = agent_service.search_service.search.call_args
        assert call_kwargs.kwargs.get("search_engine") == "bing"


# ---------------------------------------------------------------------------
# 2. search_and_save — search results saved as leads
# ---------------------------------------------------------------------------

class TestSearchAndSave:
    """Verify search results are correctly saved as leads."""

    @pytest.mark.asyncio
    async def test_search_results_saved_as_leads(self, agent_service):
        """Search results should be saved as Lead objects in the database."""
        mock_results = [
            SearchResult(title="Corp A - Tech", link="https://a.com", snippet="Test", company_name="Corp A", country="USA"),
            SearchResult(title="Corp B | Design", link="https://b.com", snippet="Test", company_name="Corp B", country="UK"),
        ]
        agent_service.search_service.search = AsyncMock(return_value=mock_results)

        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None  # No existing leads

        leads = await agent_service.search_and_save(
            db=mock_db, keywords="test", search_engine="bing"
        )

        assert len(leads) == 2
        assert leads[0].company_name == "Corp A"
        assert leads[0].website == "https://a.com"
        assert leads[1].company_name == "Corp B"

    @pytest.mark.asyncio
    async def test_duplicate_leads_skipped(self, agent_service):
        """Existing leads should be skipped, not duplicated."""
        mock_results = [
            SearchResult(title="Corp A - Tech", link="https://a.com", snippet="Test", company_name="Corp A", country="USA"),
        ]
        agent_service.search_service.search = AsyncMock(return_value=mock_results)

        mock_db = MagicMock()
        # Simulate existing lead
        mock_existing = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = mock_existing

        leads = await agent_service.search_and_save(
            db=mock_db, keywords="test", search_engine="bing"
        )

        assert len(leads) == 0  # Duplicate should be skipped
