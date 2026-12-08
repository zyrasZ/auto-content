"""Revision snapshot creation and immutable version restoration."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.creator import PostVariant, Revision


def build_variant_snapshot(variant: PostVariant) -> dict:
    return {
        "hook": variant.hook,
        "context": variant.context,
        "body": variant.body,
        "cta": variant.cta,
        "hashtags": list(variant.hashtags or []),
        "keywords": list(variant.keywords or []),
        "cover_text": variant.cover_text,
        "image_plan": variant.image_plan,
        "video_plan": variant.video_plan,
    }


def record_revision(
    db: Session,
    *,
    variant: PostVariant,
    source: str,
    note: str = "",
) -> Revision:
    max_version = db.scalar(
        select(func.max(Revision.version_number)).where(Revision.variant_id == variant.id)
    )
    next_version = (max_version or 0) + 1
    rev = Revision(
        user_id=variant.user_id,
        workspace_id=variant.workspace_id,
        variant_id=variant.id,
        version_number=next_version,
        source=source,
        note=note[:300],
        snapshot_json=build_variant_snapshot(variant),
    )
    db.add(rev)
    db.flush()
    return rev


def apply_revision_restore(db: Session, variant: PostVariant, revision: Revision) -> Revision:
    snap = revision.snapshot_json or {}
    variant.hook = str(snap.get("hook", variant.hook))
    variant.context = str(snap.get("context", variant.context))
    variant.body = str(snap.get("body", variant.body))
    variant.cta = str(snap.get("cta", variant.cta))
    variant.hashtags = list(snap.get("hashtags", variant.hashtags or []))
    variant.keywords = list(snap.get("keywords", variant.keywords or []))
    variant.cover_text = str(snap.get("cover_text", variant.cover_text))
    variant.image_plan = snap.get("image_plan")
    variant.video_plan = snap.get("video_plan")
    db.flush()
    return record_revision(
        db,
        variant=variant,
        source="restore",
        note=f"Khôi phục từ phiên bản v{revision.version_number}",
    )
