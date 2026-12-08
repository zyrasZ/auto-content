"""Facebook integration endpoints (strictly simulated/gated in Public DEMO_MODE)."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import TenantContext, get_tenant_context
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.core.errors import CreatorAPIError
from app.core.security import TokenCipher, sign_oauth_state
from app.models.creator import SocialAccount

router = APIRouter(prefix="/facebook", tags=["facebook"])

DEMO_PAGES = [
    {
        "id": "demo_page_luna",
        "account_id": "demo_page_luna",
        "account_name": "Luna Botanical (Demo Fanpage)",
        "category": "Beauty, Cosmetic & Personal Care",
        "simulated": True,
        "is_active": True,
    }
]


class ConnectTokenRequest(BaseModel):
    page_id: str
    page_name: str = ""
    access_token: str


def _guard_demo_restricted(settings: Settings) -> None:
    if settings.demo_mode:
        raise CreatorAPIError(
            403,
            "DEMO_FEATURE_RESTRICTED",
            "Kết nối Meta OAuth và Token thật đã bị khóa ở Chế độ Demo Công khai.",
        )


@router.get("/status")
def facebook_status(
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    if settings.demo_mode:
        return {
            "demo_mode": True,
            "has_app_credentials": False,
            "has_env_token": False,
            "graph_version": settings.facebook_graph_version,
            "pages": DEMO_PAGES,
        }

    accounts = db.scalars(
        select(SocialAccount).where(
            SocialAccount.workspace_id == tenant.workspace_id,
            SocialAccount.platform == "facebook",
            SocialAccount.is_active.is_(True),
        )
    ).all()
    return {
        "demo_mode": False,
        "has_app_credentials": bool(settings.facebook_app_id and settings.facebook_app_secret),
        "has_env_token": bool(settings.facebook_access_token and settings.facebook_page_id),
        "graph_version": settings.facebook_graph_version,
        "pages": [
            {
                "id": str(a.id),
                "account_id": a.account_id,
                "account_name": a.account_name,
                "category": a.category,
                "simulated": False,
                "is_active": a.is_active,
            }
            for a in accounts
        ],
    }


@router.get("/pages")
def list_facebook_pages(
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> list[dict]:
    if settings.demo_mode:
        return DEMO_PAGES
    accounts = db.scalars(
        select(SocialAccount).where(
            SocialAccount.workspace_id == tenant.workspace_id,
            SocialAccount.platform == "facebook",
            SocialAccount.is_active.is_(True),
        )
    ).all()
    return [
        {
            "id": str(a.id),
            "account_id": a.account_id,
            "account_name": a.account_name,
            "category": a.category,
            "simulated": False,
            "is_active": a.is_active,
        }
        for a in accounts
    ]


@router.post("/test-env")
def test_env_token(settings: Settings = Depends(get_settings)) -> dict:
    _guard_demo_restricted(settings)
    return {"ok": bool(settings.facebook_access_token and settings.facebook_page_id)}


@router.post("/pages/connect-token")
def connect_page_token(
    payload: ConnectTokenRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    _guard_demo_restricted(settings)
    cipher = TokenCipher(settings.token_encryption_key)
    account = SocialAccount(
        user_id=tenant.user_id,
        workspace_id=tenant.workspace_id,
        platform="facebook",
        account_id=payload.page_id.strip(),
        account_name=payload.page_name.strip() or f"Page {payload.page_id.strip()}",
        encrypted_access_token=cipher.encrypt(payload.access_token.strip()),
        token_type="page",
        is_active=True,
        metadata_json={},
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return {"id": str(account.id), "account_id": account.account_id, "account_name": account.account_name}


@router.delete("/pages/{page_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_connected_page(
    page_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Response:
    _guard_demo_restricted(settings)
    acc = db.scalar(
        select(SocialAccount).where(
            SocialAccount.id == page_id, SocialAccount.workspace_id == tenant.workspace_id
        )
    )
    if acc is None:
        raise CreatorAPIError(404, "SOCIAL_ACCOUNT_NOT_FOUND", "Không tìm thấy Fanpage đã kết nối.")
    db.delete(acc)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/auth-url")
def get_auth_url(settings: Settings = Depends(get_settings)) -> dict:
    _guard_demo_restricted(settings)
    state = sign_oauth_state("/projects", settings.jwt_secret_key)
    return {
        "auth_url": (
            f"https://www.facebook.com/{settings.facebook_graph_version}/dialog/oauth"
            f"?client_id={settings.facebook_app_id}&state={state}"
        )
    }


@router.get("/callback")
def oauth_callback(settings: Settings = Depends(get_settings)) -> dict:
    _guard_demo_restricted(settings)
    return {"ok": True}
