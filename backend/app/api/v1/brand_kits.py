"""Brand Guidelines (BrandKit) CRUD endpoints with single-default invariant."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import TenantContext, get_tenant_context
from app.core.database import get_db
from app.core.errors import CreatorAPIError
from app.models.creator import BrandKit
from app.schemas.creator import BrandKitRead, BrandKitUpsertRequest

router = APIRouter(prefix="/brand-kits", tags=["brand-kits"])


def _clear_sibling_defaults(db: Session, workspace_id: uuid.UUID, exclude_id: uuid.UUID | None = None) -> None:
    siblings = db.scalars(select(BrandKit).where(BrandKit.workspace_id == workspace_id)).all()
    for kit in siblings:
        if exclude_id is not None and kit.id == exclude_id:
            continue
        kit.is_default = False


@router.get("", response_model=list[BrandKitRead])
def list_brand_kits(
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[BrandKit]:
    return list(
        db.scalars(
            select(BrandKit)
            .where(BrandKit.workspace_id == tenant.workspace_id)
            .order_by(BrandKit.is_default.desc(), BrandKit.updated_at.desc())
        ).all()
    )


@router.post("", response_model=BrandKitRead, status_code=status.HTTP_201_CREATED)
def create_brand_kit(
    payload: BrandKitUpsertRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> BrandKit:
    existing_count = len(
        db.scalars(select(BrandKit.id).where(BrandKit.workspace_id == tenant.workspace_id)).all()
    )
    should_be_default = payload.is_default or existing_count == 0
    if should_be_default:
        _clear_sibling_defaults(db, tenant.workspace_id)

    kit = BrandKit(
        user_id=tenant.user_id,
        workspace_id=tenant.workspace_id,
        **payload.model_dump(exclude={"is_default"}),
        is_default=should_be_default,
    )
    db.add(kit)
    db.commit()
    db.refresh(kit)
    return kit


@router.put("/{kit_id}", response_model=BrandKitRead)
def update_brand_kit(
    kit_id: uuid.UUID,
    payload: BrandKitUpsertRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> BrandKit:
    kit = db.scalar(
        select(BrandKit).where(BrandKit.id == kit_id, BrandKit.workspace_id == tenant.workspace_id)
    )
    if kit is None:
        raise CreatorAPIError(404, "BRAND_KIT_NOT_FOUND", "Không tìm thấy Brand Kit.")

    if payload.is_default:
        _clear_sibling_defaults(db, tenant.workspace_id, exclude_id=kit.id)

    for field, val in payload.model_dump().items():
        setattr(kit, field, val)
    db.commit()
    db.refresh(kit)
    return kit


@router.delete("/{kit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_brand_kit(
    kit_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Response:
    kit = db.scalar(
        select(BrandKit).where(BrandKit.id == kit_id, BrandKit.workspace_id == tenant.workspace_id)
    )
    if kit is None:
        raise CreatorAPIError(404, "BRAND_KIT_NOT_FOUND", "Không tìm thấy Brand Kit.")

    was_default = kit.is_default
    db.delete(kit)
    db.flush()

    if was_default:
        newest = db.scalar(
            select(BrandKit)
            .where(BrandKit.workspace_id == tenant.workspace_id)
            .order_by(BrandKit.updated_at.desc())
        )
        if newest is not None:
            newest.is_default = True

    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
