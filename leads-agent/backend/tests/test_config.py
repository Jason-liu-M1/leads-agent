"""Tests for configuration — validates new Bing and search engine settings."""

import os
import pytest
from unittest.mock import patch


class TestConfigSettings:
    """Verify config.py correctly loads new environment variables."""

    def test_bing_search_api_key_exists(self):
        """Settings class must have BING_SEARCH_API_KEY attribute."""
        from app.config import Settings
        assert hasattr(Settings, "BING_SEARCH_API_KEY")

    def test_search_engine_exists(self):
        """Settings class must have SEARCH_ENGINE attribute."""
        from app.config import Settings
        assert hasattr(Settings, "SEARCH_ENGINE")

    def test_default_search_engine_is_bing(self):
        """Default SEARCH_ENGINE should be 'bing'."""
        with patch.dict(os.environ, {}, clear=True):
            # Remove env vars to test defaults
            for key in ["SEARCH_ENGINE", "BING_SEARCH_API_KEY", "GOOGLE_SEARCH_API_KEY",
                        "GOOGLE_SEARCH_CX", "OPENAI_API_KEY", "DATABASE_URL",
                        "APP_HOST", "APP_PORT", "DEMO_MODE"]:
                os.environ.pop(key, None)

            from app.config import Settings
            settings = Settings()
            assert settings.SEARCH_ENGINE == "bing"

    def test_bing_key_from_env(self):
        """BING_SEARCH_API_KEY should be loaded from environment."""
        with patch.dict(os.environ, {"BING_SEARCH_API_KEY": "test-key-xyz"}, clear=False):
            from app.config import Settings
            settings = Settings()
            assert settings.BING_SEARCH_API_KEY == "test-key-xyz"

    def test_search_engine_from_env(self):
        """SEARCH_ENGINE should be loaded from environment."""
        with patch.dict(os.environ, {"SEARCH_ENGINE": "auto"}, clear=False):
            from app.config import Settings
            settings = Settings()
            assert settings.SEARCH_ENGINE == "auto"

    def test_existing_google_settings_preserved(self):
        """Existing Google Search settings should still be present."""
        from app.config import Settings
        assert hasattr(Settings, "GOOGLE_SEARCH_API_KEY")
        assert hasattr(Settings, "GOOGLE_SEARCH_CX")

    def test_demo_mode_setting_preserved(self):
        """DEMO_MODE setting should still be present."""
        from app.config import Settings
        assert hasattr(Settings, "DEMO_MODE")
