"""Tests for Lead Schemas — validates search_engine field in LeadSearchRequest."""

import pytest
from pydantic import ValidationError

from app.schemas.lead import LeadSearchRequest


class TestLeadSearchRequest:
    """Verify LeadSearchRequest schema has search_engine field with correct defaults."""

    def test_search_engine_field_exists(self):
        """LeadSearchRequest must have search_engine field."""
        req = LeadSearchRequest()
        assert hasattr(req, "search_engine")

    def test_search_engine_default_is_bing(self):
        """Default search_engine should be 'bing'."""
        req = LeadSearchRequest()
        assert req.search_engine == "bing"

    def test_search_engine_can_be_set_to_google(self):
        """search_engine can be set to 'google'."""
        req = LeadSearchRequest(search_engine="google")
        assert req.search_engine == "google"

    def test_search_engine_can_be_set_to_auto(self):
        """search_engine can be set to 'auto'."""
        req = LeadSearchRequest(search_engine="auto")
        assert req.search_engine == "auto"

    def test_search_engine_can_be_none(self):
        """search_engine is Optional, so None should be accepted."""
        req = LeadSearchRequest(search_engine=None)
        assert req.search_engine is None

    def test_source_field_default_is_google(self):
        """Existing 'source' field default should remain 'google'."""
        req = LeadSearchRequest()
        assert req.source == "google"

    def test_all_existing_fields_preserved(self):
        """All existing fields should still be present."""
        req = LeadSearchRequest(
            country="USA",
            industry="electronics",
            keywords="laptop",
            source="google",
            search_engine="bing",
        )
        assert req.country == "USA"
        assert req.industry == "electronics"
        assert req.keywords == "laptop"
        assert req.source == "google"
        assert req.search_engine == "bing"

    def test_all_fields_optional(self):
        """All fields in LeadSearchRequest should be optional."""
        req = LeadSearchRequest()
        assert req.country is None
        assert req.industry is None
        assert req.keywords is None


class TestOtherSchemasUnchanged:
    """Verify other schemas are not affected by the upgrade."""

    def test_lead_create_schema_intact(self):
        """LeadCreate schema should still work."""
        from app.schemas.lead import LeadCreate
        lead = LeadCreate(company_name="Test Corp")
        assert lead.company_name == "Test Corp"

    def test_lead_update_schema_intact(self):
        """LeadUpdate schema should still work."""
        from app.schemas.lead import LeadUpdate
        update = LeadUpdate(status="investigated")
        assert update.status == "investigated"

    def test_lead_response_schema_intact(self):
        """LeadResponse schema should still work."""
        from app.schemas.lead import LeadResponse
        # LeadResponse requires id, created_at, updated_at etc.
        # Just verify the class exists and has expected fields
        assert hasattr(LeadResponse, "model_fields")
        fields = LeadResponse.model_fields
        assert "id" in fields
        assert "company_name" in fields
