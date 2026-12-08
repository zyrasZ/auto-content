"""FastAPI dependency injection: session-isolated TenantContext & guest cleanup."""

from dataclasses import dataclass
from datetime import timedelta
import logging
import threading
import time
import uuid

from fastapi import BackgroundTasks, Depends, Header, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import SessionLocal, get_db, utcnow
from app.core.errors import CreatorAPIError
from app.core.security import sign_demo_session, verify_demo_session
from app.models.creator import Project
from app.models.tenancy import User, Workspace
from app.services.creator.demo_seed import seed_demo_workspace
from app.services.storage.r2_storage import R2StorageService

logger = logging.getLogger(__name__)
_cleanup_lock = threading.Lock()
_last_cleanup_ts = 0.0


@dataclass(frozen=True)
class TenantContext:
    user_id: uuid.UUID
    workspace_id: uuid.UUID
    session_token: str
    is_new_session: bool
    client_ip: str


def extract_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip() or "unknown"
    return request.client.host if request.client else "unknown"


def cleanup_stale_demo_workspaces(ttl_hours: int) -> int:
    """Delete expired recruiter_demo workspaces and their R2/local assets."""
    cutoff = utcnow() - timedelta(hours=ttl_hours)
    deleted = 0
    db = SessionLocal()
    try:
        stale_ws = db.scalars(
            select(Workspace).where(
                Workspace.plan_tier == "recruiter_demo",
                Workspace.updated_at < cutoff,
            )
        ).all()
        if not stale_ws:
            return 0
        storage = R2StorageService()
        for ws in stale_ws:
            project_ids = db.scalars(
                select(Project.id).where(Project.workspace_id == ws.id)
            ).all()
            for pid in project_ids:
                storage.delete_project_prefix(pid)
            owner = db.get(User, ws.owner_id)
            db.delete(ws)
            if owner is not None and owner.email.endswith("@guest.local"):
                db.delete(owner)
            deleted += 1
        db.commit()
    except Exception as exc:
        logger.warning("Stale demo workspace cleanup skipped: %s", exc)
        db.rollback()
    finally:
        db.close()
    return deleted


def _maybe_schedule_cleanup(background_tasks: BackgroundTasks, settings: Settings) -> None:
    global _last_cleanup_ts
    now = time.monotonic()
    with _cleanup_lock:
        if now - _last_cleanup_ts < 3600:
            return
        _last_cleanup_ts = now
    background_tasks.add_task(cleanup_stale_demo_workspaces, settings.demo_session_ttl_hours)


def _create_isolated_guest_workspace(db: Session, settings: Settings) -> tuple[User, Workspace, str]:
    guest_key = uuid.uuid4().hex[:12]
    user = User(
        email=f"demo_{guest_key}@guest.local",
        full_name="Public Guest Creator",
        is_active=True,
    )
    db.add(user)
    db.flush()

    ws = Workspace(
        name=f"Guest Studio ({guest_key[:6]})",
        slug=f"demo-{guest_key}",
        plan_tier="recruiter_demo",
        owner_id=user.id,
    )
    db.add(ws)
    db.flush()

    user.default_workspace_id = ws.id
    db.commit()

    seed_demo_workspace(db, user_id=user.id, workspace_id=ws.id)
    token = sign_demo_session(ws.id, settings.jwt_secret_key)
    return user, ws, token


def get_tenant_context(
    request: Request,
    response: Response,
    background_tasks: BackgroundTasks,
    x_demo_session: str | None = Header(default=None, alias="X-Demo-Session"),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> TenantContext:
    """Resolve isolated workspace from signed X-Demo-Session header or HttpOnly cookie."""
    client_ip = extract_client_ip(request)
    cookie_token = request.cookies.get(settings.demo_session_cookie_name)
    raw_token = x_demo_session or cookie_token

    ws_id = verify_demo_session(raw_token, settings.jwt_secret_key)
    if ws_id is not None:
        ws = db.get(Workspace, ws_id)
        if ws is not None:
            ws.updated_at = utcnow()
            db.commit()
            token = raw_token or sign_demo_session(ws.id, settings.jwt_secret_key)
            response.headers["X-Demo-Session"] = token
            return TenantContext(
                user_id=ws.owner_id,
                workspace_id=ws.id,
                session_token=token,
                is_new_session=False,
                client_ip=client_ip,
            )

    if not settings.demo_mode and not settings.mvp_auto_workspace:
        raise CreatorAPIError(401, "UNAUTHORIZED", "Phiên làm việc không hợp lệ.")

    _maybe_schedule_cleanup(background_tasks, settings)
    user, ws, token = _create_isolated_guest_workspace(db, settings)
    response.headers["X-Demo-Session"] = token
    response.set_cookie(
        key=settings.demo_session_cookie_name,
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.app_env == "production",
        max_age=settings.demo_session_ttl_hours * 3600,
    )
    return TenantContext(
        user_id=user.id,
        workspace_id=ws.id,
        session_token=token,
        is_new_session=True,
        client_ip=client_ip,
    )
