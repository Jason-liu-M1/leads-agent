"""Configuration management for the application."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env file if it exists
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    """Application settings loaded from environment variables."""

    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Google Gemini
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # Google Custom Search
    GOOGLE_SEARCH_API_KEY: str = os.getenv("GOOGLE_SEARCH_API_KEY", "")
    GOOGLE_SEARCH_CX: str = os.getenv("GOOGLE_SEARCH_CX", "")

    # Bing Web Search API v7（国内可用，推荐）
    BING_SEARCH_API_KEY: str = os.getenv("BING_SEARCH_API_KEY", "")

    # 搜索引擎选择: "bing", "google", "openai", "gemini", "auto"
    # auto 模式优先 OpenAI，失败则 fallback 到 Gemini → Bing → Google
    SEARCH_ENGINE: str = os.getenv("SEARCH_ENGINE", "openai")

    # HTTP 代理（用于国内访问 Google/OpenAI 等服务）
    # 格式: http://127.0.0.1:7890 或 socks5://127.0.0.1:1080
    HTTP_PROXY: str = os.getenv("HTTP_PROXY", "")
    HTTPS_PROXY: str = os.getenv("HTTPS_PROXY", "")

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./foreign_trade_agent.db")

    # Server
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    # Pagination defaults
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # Demo mode: use mock data when API keys are not configured
    DEMO_MODE: bool = os.getenv("DEMO_MODE", "false").lower() == "true"


settings = Settings()
