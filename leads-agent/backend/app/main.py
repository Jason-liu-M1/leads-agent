"""FastAPI application entry point."""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.database import init_db
from app.routers import (
    companies,
    crm,
    email_drafts,
    follow_ups,
    leads,
    notifications,
    settings as settings_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # Startup: initialize database tables
    init_db()

    # Start notification scheduler
    from app.services.notification_service import start_scheduler
    scheduler = start_scheduler()

    yield

    # Shutdown: stop scheduler
    if scheduler:
        scheduler.shutdown()


app = FastAPI(
    title="Foreign Trade Agent API",
    description="外贸客户智能开发 Agent 后端服务",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(leads.router, prefix="/api/v1", tags=["Leads"])
app.include_router(companies.router, prefix="/api/v1", tags=["Companies"])
app.include_router(email_drafts.router, prefix="/api/v1", tags=["Email Drafts"])
app.include_router(crm.router, prefix="/api/v1", tags=["CRM"])
app.include_router(follow_ups.router, prefix="/api/v1", tags=["Follow Ups"])
app.include_router(notifications.router, prefix="/api/v1", tags=["Notifications"])
app.include_router(settings_router.router, prefix="/api/v1", tags=["Settings"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


# ── 前端静态文件托管 ──
# 将 frontend/dist 目录挂载为静态文件，实现单端口访问
FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    # 挂载 assets 等静态资源
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="frontend-assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """SPA fallback: 所有非 API 路径返回 index.html"""
        # 如果是 API 路径，跳过（已由路由处理）
        if full_path.startswith("api/"):
            return {"code": 1002, "data": None, "message": "Not found"}
        # 检查是否是静态文件
        file_path = FRONTEND_DIST / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        # SPA fallback
        return FileResponse(str(FRONTEND_DIST / "index.html"))
