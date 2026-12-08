"""Health check endpoint exposing non-secret boolean status only."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.rate_limit import get_daily_ai_usage

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    daily_used = get_daily_ai_usage(db) if db_status == "connected" else 0
    return {
        "status": "ok" if db_status == "connected" else "degraded",
        "database": db_status,
        "gemini_configured": bool(settings.gemini_api_key.strip()) and not settings.demo_force_mock,
        "gemini_model": settings.gemini_model,
        "demo_mode": settings.demo_mode,
        "daily_ai_used": daily_used,
        "daily_ai_limit": settings.demo_global_daily_ai_limit,
    }
