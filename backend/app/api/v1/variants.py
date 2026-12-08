"""PostVariant editing, AI rewrite, revisions, media/assets, review, checklist, publish, export, and analytics."""

from __future__ import annotations

import io
from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, File, Query, Response, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import TenantContext, get_tenant_context
from app.core.config import Settings, get_settings
from app.core.database import get_db, utcnow
from app.core.errors import CreatorAPIError
from app.models.creator import (
    Asset,
    Brief,
    MetricSnapshot,
    PostVariant,
    Project,
    Review,
    Revision,
    SocialAccount,
)
from app.core.security import TokenCipher
from app.schemas.creator import (
    AssetRead,
    ChecklistUpdateRequest,
    ComputedMetricsRead,
    FacebookPublishRequest,
    FacebookPublishResponse,
    MediaPlanRequest,
    MetricSnapshotCreateRequest,
    MetricSnapshotWithAnalysisRead,
    MetricsAnalysisRead,
    ReviewRead,
    RevisionRead,
    RewriteRequest,
    RewriteResponse,
    StatusUpdateRequest,
    VariantPatchRequest,
    VariantRead,
    normalize_hashtags,
)
from app.services.ai.provider import get_ai_provider
from app.services.creator.analytics import compute_snapshot_metrics
from app.services.creator.brand_context import get_active_brand_kit, serialize_brand_context
from app.services.creator.exporter import export_variant_json, export_variant_markdown
from app.services.creator.revisions import apply_revision_restore, record_revision
from app.services.creator.rubric import (
    compute_rubric_result,
    ensure_checklist_complete,
    normalize_checklist_state,
)
from app.services.creator.timeline import validate_video_timeline
from app.services.facebook.publisher import publish_facebook_variant
from app.services.storage.r2_storage import R2StorageService

router = APIRouter(prefix="/variants", tags=["variants"])

ALLOWED_IMAGE_MIMES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
ALLOWED_VIDEO_MIMES = {
    "video/mp4": ".mp4",
    "video/webm": ".webm",
    "video/quicktime": ".mov",
}


def _get_variant_or_404(
    db: Session, variant_id: uuid.UUID, workspace_id: uuid.UUID
) -> PostVariant:
    variant = db.scalar(
        select(PostVariant)
        .options(selectinload(PostVariant.assets), selectinload(PostVariant.reviews))
        .where(PostVariant.id == variant_id, PostVariant.workspace_id == workspace_id)
    )
    if variant is None:
        raise CreatorAPIError(404, "VARIANT_NOT_FOUND", "Không tìm thấy biến thể bài đăng.")
    return variant


def _get_project_and_brief(db: Session, variant: PostVariant) -> tuple[Project, Brief | None]:
    project = db.get(Project, variant.project_id)
    if project is None:
        raise CreatorAPIError(404, "PROJECT_NOT_FOUND", "Không tìm thấy dự án.")
    brief = db.scalar(select(Brief).where(Brief.project_id == project.id))
    return project, brief


def _sync_project_status(db: Session, project: Project) -> None:
    variants = db.scalars(select(PostVariant).where(PostVariant.project_id == project.id)).all()
    statuses = {v.status for v in variants}
    if "published_manual" in statuses:
        project.status = "published_manual"
        if project.published_manual_at is None:
            project.published_manual_at = utcnow()
    elif statuses and all(s == "ready" for s in statuses):
        project.status = "ready"
    elif "ready" in statuses and project.status == "draft":
        project.status = "ready"
    else:
        project.status = "draft"


@router.get("/{variant_id}", response_model=VariantRead)
def get_variant(
    variant_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> PostVariant:
    return _get_variant_or_404(db, variant_id, tenant.workspace_id)


@router.patch("/{variant_id}", response_model=VariantRead)
def patch_variant(
    variant_id: uuid.UUID,
    payload: VariantPatchRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> PostVariant:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)

    if payload.video_plan is not None:
        validate_video_timeline(payload.video_plan)

    if payload.hook is not None:
        variant.hook = payload.hook
    if payload.context is not None:
        variant.context = payload.context
    if payload.body is not None:
        variant.body = payload.body
    if payload.cta is not None:
        variant.cta = payload.cta
    if payload.hashtags is not None:
        variant.hashtags = normalize_hashtags(payload.hashtags)
    if payload.keywords is not None:
        variant.keywords = [k.strip() for k in payload.keywords if k.strip()]
    if payload.cover_text is not None:
        variant.cover_text = payload.cover_text[:300]
    if payload.image_plan is not None:
        variant.image_plan = payload.image_plan
    if payload.video_plan is not None:
        variant.video_plan = payload.video_plan

    db.flush()
    record_revision(
        db,
        variant=variant,
        source="manual",
        note=payload.note or "Lưu chỉnh sửa thủ công",
    )
    db.commit()
    return _get_variant_or_404(db, variant.id, tenant.workspace_id)


@router.post("/{variant_id}/rewrite", response_model=RewriteResponse)
def rewrite_variant_section(
    variant_id: uuid.UUID,
    payload: RewriteRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> RewriteResponse:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    _, brief = _get_project_and_brief(db, variant)
    if brief is None:
        raise CreatorAPIError(400, "BRIEF_REQUIRED", "Cần có Content Brief trước khi viết lại.")

    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))
    ai = get_ai_provider(brand_kit=brand_ctx, client_ip=tenant.client_ip, db=db)

    raw_val = getattr(variant, payload.target, "")
    original_text = " ".join(raw_val) if isinstance(raw_val, list) else str(raw_val or "")

    res, is_mock = ai.rewrite_section(
        brief, variant, payload.target, payload.action, payload.tone, payload.instruction
    )
    return RewriteResponse(
        target=payload.target,
        original_text=original_text,
        proposals=res.proposals,
        is_mock=is_mock,
        warning=res.warning,
    )


@router.get("/{variant_id}/revisions", response_model=list[RevisionRead])
def list_revisions(
    variant_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[Revision]:
    _get_variant_or_404(db, variant_id, tenant.workspace_id)
    return list(
        db.scalars(
            select(Revision)
            .where(Revision.variant_id == variant_id, Revision.workspace_id == tenant.workspace_id)
            .order_by(Revision.version_number.desc())
        ).all()
    )


@router.post("/{variant_id}/revisions/{revision_id}/restore", response_model=VariantRead)
def restore_variant_revision(
    variant_id: uuid.UUID,
    revision_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> PostVariant:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    rev = db.scalar(
        select(Revision).where(
            Revision.id == revision_id,
            Revision.variant_id == variant.id,
            Revision.workspace_id == tenant.workspace_id,
        )
    )
    if rev is None:
        raise CreatorAPIError(404, "REVISION_NOT_FOUND", "Không tìm thấy phiên bản cần khôi phục.")

    apply_revision_restore(db, variant, rev)
    db.commit()
    return _get_variant_or_404(db, variant.id, tenant.workspace_id)


@router.post("/{variant_id}/media-plan", response_model=VariantRead)
def generate_media_plan(
    variant_id: uuid.UUID,
    payload: MediaPlanRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> PostVariant:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    _, brief = _get_project_and_brief(db, variant)
    if brief is None:
        raise CreatorAPIError(400, "BRIEF_REQUIRED", "Cần có Content Brief trước khi tạo Media Plan.")

    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))
    ai = get_ai_provider(brand_kit=brand_ctx, client_ip=tenant.client_ip, db=db)

    if variant.format == "short_video":
        vp, is_mock = ai.generate_video_plan(brief, variant, payload.duration_seconds)
        plan_dict = vp.model_dump()
        validate_video_timeline(plan_dict)
        variant.video_plan = plan_dict
        variant.image_plan = None
    else:
        img_type = payload.image_type
        if variant.format == "carousel" and img_type == "single":
            img_type = "carousel"
        slides = max(2, payload.slide_count) if img_type == "carousel" else payload.slide_count
        ip, is_mock = ai.generate_image_plan(brief, variant, img_type, slides)
        variant.image_plan = ip.model_dump()
        variant.video_plan = None

    variant.is_mock = variant.is_mock or is_mock
    db.flush()
    record_revision(db, variant=variant, source="ai_generate", note="Cập nhật Media Plan")
    db.commit()
    return _get_variant_or_404(db, variant.id, tenant.workspace_id)


@router.post("/{variant_id}/assets", response_model=AssetRead, status_code=status.HTTP_201_CREATED)
async def upload_variant_asset(
    variant_id: uuid.UUID,
    file: UploadFile = File(...),
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> Asset:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    mime = (file.content_type or "").lower()

    if mime in ALLOWED_IMAGE_MIMES:
        kind = "image"
        ext = ALLOWED_IMAGE_MIMES[mime]
        max_bytes = settings.max_image_upload_mb * 1024 * 1024
    elif mime in ALLOWED_VIDEO_MIMES:
        kind = "video"
        ext = ALLOWED_VIDEO_MIMES[mime]
        max_bytes = settings.max_video_upload_mb * 1024 * 1024
    else:
        raise CreatorAPIError(
            400,
            "UNSUPPORTED_MEDIA_TYPE",
            "Định dạng tệp không hỗ trợ. Chỉ chấp nhận JPEG/PNG/WebP hoặc MP4/WebM/MOV.",
        )

    raw = await file.read()
    if not raw:
        raise CreatorAPIError(400, "EMPTY_FILE", "Tệp tải lên bị rỗng.")
    if len(raw) > max_bytes:
        limit_mb = settings.max_image_upload_mb if kind == "image" else settings.max_video_upload_mb
        raise CreatorAPIError(
            413,
            "FILE_TOO_LARGE",
            f"Tệp vượt quá giới hạn tối đa {limit_mb}MB.",
        )

    width: int | None = None
    height: int | None = None
    if kind == "image":
        try:
            with Image.open(io.BytesIO(raw)) as img:
                oriented = ImageOps.exif_transpose(img)
                width, height = oriented.size
        except (UnidentifiedImageError, OSError):
            raise CreatorAPIError(400, "INVALID_IMAGE", "Tệp ảnh bị lỗi hoặc không đúng định dạng.")

    storage_url = R2StorageService().save_asset(
        project_id=variant.project_id,
        ext=ext,
        mime_type=mime,
        content=raw,
    )

    safe_name = Path(file.filename or f"asset{ext}").name[:255]
    asset = Asset(
        user_id=tenant.user_id,
        workspace_id=tenant.workspace_id,
        project_id=variant.project_id,
        variant_id=variant.id,
        file_name=safe_name,
        mime_type=mime,
        file_size=len(raw),
        width=width,
        height=height,
        storage_url=storage_url,
        kind=kind,
        is_compressed=False,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


@router.delete("/{variant_id}/assets/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_variant_asset(
    variant_id: uuid.UUID,
    asset_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Response:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    asset = db.scalar(
        select(Asset).where(
            Asset.id == asset_id,
            Asset.variant_id == variant.id,
            Asset.workspace_id == tenant.workspace_id,
        )
    )
    if asset is None:
        raise CreatorAPIError(404, "ASSET_NOT_FOUND", "Không tìm thấy tệp media.")

    R2StorageService().delete_asset_url(asset.storage_url)
    db.delete(asset)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{variant_id}/reviews", response_model=list[ReviewRead])
def list_reviews(
    variant_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[Review]:
    _get_variant_or_404(db, variant_id, tenant.workspace_id)
    return list(
        db.scalars(
            select(Review)
            .where(Review.variant_id == variant_id, Review.workspace_id == tenant.workspace_id)
            .order_by(Review.created_at.desc())
        ).all()
    )


@router.post("/{variant_id}/review", response_model=ReviewRead)
def run_variant_review(
    variant_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Review:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    _, brief = _get_project_and_brief(db, variant)
    if brief is None:
        raise CreatorAPIError(400, "BRIEF_REQUIRED", "Cần có Content Brief trước khi chấm điểm Rubric.")

    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))
    ai = get_ai_provider(brand_kit=brand_ctx, client_ip=tenant.client_ip, db=db)

    ai_out, is_mock = ai.review_variant(brief, variant)
    total_score, criteria_scores, auto_warnings = compute_rubric_result(
        hook=variant.hook,
        body=variant.body,
        cta=variant.cta,
        platform=variant.platform,
        has_media_plan=bool(variant.image_plan or variant.video_plan),
        brief_facts=list(brief.facts or []),
        ai_criteria=[c.model_dump() for c in ai_out.criteria],
    )

    warnings = list(dict.fromkeys([*auto_warnings, *ai_out.warnings]))
    review = Review(
        user_id=tenant.user_id,
        workspace_id=tenant.workspace_id,
        variant_id=variant.id,
        total_score=total_score,
        criteria_scores=criteria_scores,
        warnings=warnings,
        is_mock=is_mock,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


@router.put("/{variant_id}/checklist", response_model=VariantRead)
def update_checklist(
    variant_id: uuid.UUID,
    payload: ChecklistUpdateRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> PostVariant:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    variant.checklist_state = normalize_checklist_state(payload.checklist_state)
    db.commit()
    return _get_variant_or_404(db, variant.id, tenant.workspace_id)


@router.post("/{variant_id}/status", response_model=VariantRead)
def update_variant_status(
    variant_id: uuid.UUID,
    payload: StatusUpdateRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> PostVariant:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    project, _ = _get_project_and_brief(db, variant)

    if payload.status in ("ready", "published_manual"):
        ensure_checklist_complete(variant.checklist_state)

    variant.status = payload.status
    if payload.status == "published_manual":
        project.published_manual_at = utcnow()
        if payload.published_notes:
            project.published_notes = payload.published_notes
    _sync_project_status(db, project)
    db.commit()
    return _get_variant_or_404(db, variant.id, tenant.workspace_id)


@router.post("/{variant_id}/publish-facebook", response_model=FacebookPublishResponse)
def publish_variant_to_facebook(
    variant_id: uuid.UUID,
    payload: FacebookPublishRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> FacebookPublishResponse:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    project, _ = _get_project_and_brief(db, variant)

    if variant.platform != "facebook":
        raise CreatorAPIError(
            422,
            "UNSUPPORTED_PUBLISH_PLATFORM",
            "Đăng trực tiếp chỉ hỗ trợ biến thể Facebook. Với TikTok, hãy dùng Xuất file (.md/.json).",
        )

    ensure_checklist_complete(variant.checklist_state)

    access_token: str | None = None
    page_id = payload.page_id
    page_name: str | None = None

    if not settings.demo_mode and payload.social_account_id is not None:
        acc = db.scalar(
            select(SocialAccount).where(
                SocialAccount.id == payload.social_account_id,
                SocialAccount.workspace_id == tenant.workspace_id,
            )
        )
        if acc is None:
            raise CreatorAPIError(404, "SOCIAL_ACCOUNT_NOT_FOUND", "Không tìm thấy Fanpage đã chọn.")
        access_token = TokenCipher(settings.token_encryption_key).decrypt(acc.encrypted_access_token)
        page_id = acc.account_id
        page_name = acc.account_name

    result = publish_facebook_variant(
        variant=variant,
        assets=list(variant.assets),
        page_id=page_id,
        access_token=access_token,
        page_name=page_name,
    )

    variant.status = "published_manual"
    project.published_manual_at = utcnow()
    note_prefix = "[Simulated Demo]" if result["simulated"] else "[Facebook Live]"
    project.published_notes = f"{note_prefix} {result['page_name']} • Post ID: {result['post_id']}"
    _sync_project_status(db, project)
    db.commit()

    refreshed = _get_variant_or_404(db, variant.id, tenant.workspace_id)
    return FacebookPublishResponse(**result, variant=VariantRead.model_validate(refreshed))


@router.get("/{variant_id}/export")
def export_variant(
    variant_id: uuid.UUID,
    format: str = Query(default="md", pattern="^(md|json)$"),
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Response:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    project, brief = _get_project_and_brief(db, variant)

    if format == "json":
        content = export_variant_json(project, brief, variant)
        media_type = "application/json; charset=utf-8"
        filename = f"autocontent-{variant.platform}-{str(variant.id)[:8]}.json"
    else:
        content = export_variant_markdown(project, brief, variant)
        media_type = "text/markdown; charset=utf-8"
        filename = f"autocontent-{variant.platform}-{str(variant.id)[:8]}.md"

    return Response(
        content=content.encode("utf-8"),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _build_metric_read(
    snapshot: MetricSnapshot,
    brief: Brief | None,
    variant: PostVariant,
    brand_ctx: dict | None,
    client_ip: str,
    db: Session | None,
    consume_quota: bool,
) -> MetricSnapshotWithAnalysisRead:
    raw_dict = {
        "reach": snapshot.reach,
        "impressions": snapshot.impressions,
        "views": snapshot.views,
        "likes": snapshot.likes,
        "comments": snapshot.comments,
        "shares": snapshot.shares,
        "saves": snapshot.saves,
        "completed_views": snapshot.completed_views,
        "clicks": snapshot.clicks,
        "conversions": snapshot.conversions,
        "average_watch_seconds": snapshot.average_watch_seconds,
        "duration_seconds": snapshot.duration_seconds,
    }
    computed = compute_snapshot_metrics(raw_dict)
    ai = get_ai_provider(
        brand_kit=brand_ctx,
        client_ip=client_ip,
        db=db,
        consume_quota=consume_quota,
    )
    analysis_out, is_mock = ai.analyze_metrics(brief, variant, computed) if brief else (
        get_ai_provider(brand_kit=brand_ctx, client_ip=client_ip, db=None, consume_quota=False).analyze_metrics(
            None, variant, computed
        )
    )

    return MetricSnapshotWithAnalysisRead(
        id=snapshot.id,
        variant_id=snapshot.variant_id,
        platform=snapshot.platform,
        measured_at=snapshot.measured_at,
        reach=snapshot.reach,
        impressions=snapshot.impressions,
        views=snapshot.views,
        likes=snapshot.likes,
        comments=snapshot.comments,
        shares=snapshot.shares,
        saves=snapshot.saves,
        completed_views=snapshot.completed_views,
        clicks=snapshot.clicks,
        conversions=snapshot.conversions,
        average_watch_seconds=snapshot.average_watch_seconds,
        duration_seconds=snapshot.duration_seconds,
        notes=snapshot.notes,
        computed=ComputedMetricsRead(**computed),
        analysis=MetricsAnalysisRead(
            summary=analysis_out.summary,
            hypotheses=analysis_out.hypotheses,
            warnings=analysis_out.warnings,
            is_mock=is_mock,
        ),
        created_at=snapshot.created_at,
    )


@router.get("/{variant_id}/metrics", response_model=list[MetricSnapshotWithAnalysisRead])
def list_variant_metrics(
    variant_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[MetricSnapshotWithAnalysisRead]:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    _, brief = _get_project_and_brief(db, variant)
    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))

    rows = db.scalars(
        select(MetricSnapshot)
        .where(
            MetricSnapshot.variant_id == variant.id,
            MetricSnapshot.workspace_id == tenant.workspace_id,
        )
        .order_by(MetricSnapshot.measured_at.desc())
    ).all()

    # Keep list read deterministic without burning Gemini quota on page loads
    return [
        _build_metric_read(
            snap, brief, variant, brand_ctx, tenant.client_ip, db=None, consume_quota=False
        )
        for snap in rows
    ]


@router.post(
    "/{variant_id}/metrics",
    response_model=MetricSnapshotWithAnalysisRead,
    status_code=status.HTTP_201_CREATED,
)
def create_variant_metric_snapshot(
    variant_id: uuid.UUID,
    payload: MetricSnapshotCreateRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> MetricSnapshotWithAnalysisRead:
    variant = _get_variant_or_404(db, variant_id, tenant.workspace_id)
    _, brief = _get_project_and_brief(db, variant)
    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))

    snap = MetricSnapshot(
        user_id=tenant.user_id,
        workspace_id=tenant.workspace_id,
        variant_id=variant.id,
        platform=variant.platform,
        measured_at=payload.measured_at or utcnow(),
        reach=payload.reach,
        impressions=payload.impressions,
        views=payload.views,
        likes=payload.likes,
        comments=payload.comments,
        shares=payload.shares,
        saves=payload.saves,
        completed_views=payload.completed_views,
        clicks=payload.clicks,
        conversions=payload.conversions,
        average_watch_seconds=payload.average_watch_seconds,
        duration_seconds=payload.duration_seconds,
        notes=payload.notes,
    )
    db.add(snap)
    db.commit()
    db.refresh(snap)

    return _build_metric_read(
        snap, brief, variant, brand_ctx, tenant.client_ip, db=db, consume_quota=True
    )


@router.delete("/{variant_id}/metrics/{snapshot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_metric_snapshot(
    variant_id: uuid.UUID,
    snapshot_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Response:
    _get_variant_or_404(db, variant_id, tenant.workspace_id)
    snap = db.scalar(
        select(MetricSnapshot).where(
            MetricSnapshot.id == snapshot_id,
            MetricSnapshot.variant_id == variant_id,
            MetricSnapshot.workspace_id == tenant.workspace_id,
        )
    )
    if snap is None:
        raise CreatorAPIError(
            404, "METRIC_SNAPSHOT_NOT_FOUND", "Không tìm thấy bản ghi số liệu."
        )
    db.delete(snap)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
