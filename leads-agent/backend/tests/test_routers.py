"""Tests for Leads Router — validates search_engine parameter in API endpoint."""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock

from app.routers.leads import router, agent_service
from app.schemas.lead import LeadSearchRequest


# ---------------------------------------------------------------------------
# 1. LeadSearchRequest — search_engine in API request
# ---------------------------------------------------------------------------

class TestLeadSearchRequestAPI:
    """Verify LeadSearchRequest correctly accepts search_engine via API."""

    def test_request_body_with_search_engine(self):
        """API request body should accept search_engine field."""
        req = LeadSearchRequest(
            keywords="laptop sleeve",
            country="USA",
            industry="electronics",
            search_engine="bing",
        )
        assert req.search_engine == "bing"

    def test_request_body_without_search_engine(self):
        """API request body should default search_engine to 'bing'."""
        req = LeadSearchRequest(keywords="laptop sleeve")
        assert req.search_engine == "bing"

    def test_request_body_auto_mode(self):
        """API request body should accept 'auto' for search_engine."""
        req = LeadSearchRequest(keywords="laptop sleeve", search_engine="auto")
        assert req.search_engine == "auto"


# ---------------------------------------------------------------------------
# 2. Router parameter passthrough
# ---------------------------------------------------------------------------

class TestRouterPassthrough:
    """Verify router passes search_engine to agent_service.search_and_save."""

    @pytest.mark.asyncio
    async def test_search_engine_passed_to_agent_service(self):
        """Router should pass request.search_engine to agent_service."""
        from app.routers import leads as leads_module

        mock_leads = [MagicMock()]
        mock_leads[0].company_name = "Test Corp"
        mock_leads[0].website = "https://test.com"
        mock_leads[0].country = "USA"
        mock_leads[0].industry = "electronics"
        mock_leads[0].source_url = "https://test.com"
        mock_leads[0].status = "pending"
        mock_leads[0].id = 1

        with patch.object(leads_module.agent_service, "search_and_save", new_callable=AsyncMock) as mock_search:
            mock_search.return_value = mock_leads

            mock_db = MagicMock()
            request = LeadSearchRequest(
                keywords="test",
                country="USA",
                search_engine="bing",
            )

            response = await leads_module.search_leads(request=request, db=mock_db)

            mock_search.assert_called_once()
            call_kwargs = mock_search.call_args.kwargs
            assert call_kwargs.get("search_engine") == "bing"


# ---------------------------------------------------------------------------
# 3. Backward Compatibility
# ---------------------------------------------------------------------------

class TestBackwardCompatibility:
    """Verify existing API behavior is preserved."""

    @pytest.mark.asyncio
    async def test_search_without_search_engine_still_works(self):
        """API should work when search_engine is not provided (uses default)."""
        from app.routers import leads as leads_module

        mock_leads = [MagicMock()]
        mock_leads[0].company_name = "Test Corp"
        mock_leads[0].website = "https://test.com"
        mock_leads[0].country = "USA"
        mock_leads[0].industry = "electronics"
        mock_leads[0].source_url = "https://test.com"
        mock_leads[0].status = "pending"
        mock_leads[0].id = 1

        with patch.object(leads_module.agent_service, "search_and_save", new_callable=AsyncMock) as mock_search:
            mock_search.return_value = mock_leads

            mock_db = MagicMock()
            request = LeadSearchRequest(keywords="test")

            response = await leads_module.search_leads(request=request, db=mock_db)
            # Should succeed without error
            assert response["code"] == 0
