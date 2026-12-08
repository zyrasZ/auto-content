"""Brand Kit helper utilities (single-default invariant & sanitized AI context)."""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.creator import BrandKit


def get_active_brand_kit(db: Session, workspace_id: uuid.UUID) -> BrandKit | None:
    kit = db.scalar(
        select(BrandKit)
        .where(BrandKit.workspace_id == workspace_id, BrandKit.is_default.is_(True))
        .order_by(BrandKit.updated_at.desc())
    )
    if kit is not None:
        return kit
    return db.scalar(
        select(BrandKit)
        .where(BrandKit.workspace_id == workspace_id)
        .order_by(BrandKit.updated_at.desc())
    )


def serialize_brand_context(kit: BrandKit | None) -> dict | None:
    if kit is None:
        return None
    return {
        "shop_name": kit.shop_name,
        "tagline": kit.tagline,
        "tone": kit.tone,
        "brand_voice": kit.brand_voice,
        "forbidden_claims": kit.forbidden_claims,
        "default_cta": kit.default_cta,
        "heading_font": kit.heading_font,
        "body_font": kit.body_font,
        "colors": {
            "bg": kit.bg_color,
            "text": kit.text_color,
            "accent": kit.accent_color,
        },
        "visual_style": kit.visual_style,
        "logo_position_note": kit.logo_position_note,
    }
