"""Demo session bootstrap and isolated workspace reset endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import TenantContext, get_tenant_context
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.errors import CreatorAPIError
from app.models.creator import BrandKit, Project
from app.services.creator.demo_seed import seed_demo_workspace
from app.services.storage.r2_storage import R2StorageService

router = APIRouter(prefix="/demo", tags=["demo"])


@router.post("/session")
def ensure_demo_session(tenant: TenantContext = Depends(get_tenant_context)) -> dict:
    """Explicitly initialize or validate guest session and return signed session token."""
    return {
        "session_token": tenant.session_token,
        "workspace_id": str(tenant.workspace_id),
        "is_new_session": tenant.is_new_session,
    }


@router.post("/reset")
def reset_demo_workspace(
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    if not settings.demo_mode:
        raise CreatorAPIError(403, "DEMO_FEATURE_RESTRICTED", "Reset Demo chỉ khả dụng ở DEMO_MODE.")

    storage = R2StorageService()
    projects = db.scalars(select(Project).where(Project.workspace_id == tenant.workspace_id)).all()
    for p in projects:
        storage.delete_project_prefix(p.id)
        db.delete(p)

    kits = db.scalars(select(BrandKit).where(BrandKit.workspace_id == tenant.workspace_id)).all()
    for k in kits:
        db.delete(k)
    db.commit()

    counts = seed_demo_workspace(db, user_id=tenant.user_id, workspace_id=tenant.workspace_id)
    return {
        "ok": True,
        "projects_seeded": counts["projects_seeded"],
        "brand_kits_seeded": counts["brand_kits_seeded"],
    }
