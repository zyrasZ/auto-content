"""Projects, Content Briefs, Research, Ideas, and Variant generation endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import TenantContext, get_tenant_context
from app.core.database import get_db
from app.core.errors import CreatorAPIError
from app.models.creator import Brief, Idea, PostVariant, Project
from app.schemas.creator import (
    BriefRead,
    BriefUpsertRequest,
    GenerateVariantsRequest,
    IdeaRead,
    ProjectCreateRequest,
    ProjectDetailRead,
    ProjectListItemRead,
    ProjectPatchRequest,
    VariantRead,
    ensure_platform_formats,
    normalize_hashtags,
)
from app.services.ai.provider import get_ai_provider
from app.services.creator.brand_context import get_active_brand_kit, serialize_brand_context
from app.services.creator.demo_seed import create_demo_project_sample
from app.services.creator.revisions import record_revision
from app.services.creator.rubric import DEFAULT_CHECKLIST_STATE
from app.services.storage.r2_storage import R2StorageService

router = APIRouter(prefix="/projects", tags=["projects"])


def _get_project_or_404(db: Session, project_id: uuid.UUID, workspace_id: uuid.UUID) -> Project:
    project = db.scalar(
        select(Project)
        .options(
            selectinload(Project.brief),
            selectinload(Project.ideas),
            selectinload(Project.variants).selectinload(PostVariant.assets),
            selectinload(Project.variants).selectinload(PostVariant.reviews),
            selectinload(Project.assets),
        )
        .where(Project.id == project_id, Project.workspace_id == workspace_id)
    )
    if project is None:
        raise CreatorAPIError(404, "PROJECT_NOT_FOUND", "Không tìm thấy dự án.")
    return project


def _require_brief(db: Session, project_id: uuid.UUID, workspace_id: uuid.UUID) -> tuple[Project, Brief]:
    project = _get_project_or_404(db, project_id, workspace_id)
    if project.brief is None:
        raise CreatorAPIError(
            400,
            "BRIEF_REQUIRED",
            "Vui lòng lưu Content Brief ở Bước 1 trước khi thực hiện bước này.",
        )
    return project, project.brief


@router.get("", response_model=list[ProjectListItemRead])
def list_projects(
    q: str = Query(default=""),
    platform: str = Query(default=""),
    project_status: str = Query(default="", alias="status"),
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[ProjectListItemRead]:
    rows = db.scalars(
        select(Project)
        .options(selectinload(Project.variants))
        .where(Project.workspace_id == tenant.workspace_id)
        .order_by(Project.updated_at.desc())
    ).all()

    q_norm = q.strip().lower()
    p_norm = platform.strip().lower()
    s_norm = project_status.strip().lower()

    result: list[ProjectListItemRead] = []
    for row in rows:
        if q_norm and q_norm not in row.title.lower():
            continue
        if p_norm and p_norm not in (row.platforms or []):
            continue
        if s_norm and row.status != s_norm:
            continue
        result.append(
            ProjectListItemRead(
                id=row.id,
                title=row.title,
                status=row.status,
                platforms=list(row.platforms or []),
                is_demo=row.is_demo,
                published_manual_at=row.published_manual_at,
                published_notes=row.published_notes,
                variants_count=len(row.variants),
                created_at=row.created_at,
                updated_at=row.updated_at,
            )
        )
    return result


@router.post("", response_model=ProjectDetailRead, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreateRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Project:
    project = Project(
        user_id=tenant.user_id,
        workspace_id=tenant.workspace_id,
        title=payload.title,
        status="draft",
        platforms=list(payload.platforms),
        is_demo=False,
    )
    db.add(project)
    db.flush()

    if payload.brief is not None:
        brief = Brief(
            user_id=tenant.user_id,
            workspace_id=tenant.workspace_id,
            project_id=project.id,
            **payload.brief.model_dump(),
        )
        db.add(brief)
        project.platforms = list(payload.brief.platforms)

    db.commit()
    return _get_project_or_404(db, project.id, tenant.workspace_id)


@router.post("/demo", response_model=ProjectDetailRead, status_code=status.HTTP_201_CREATED)
def create_demo_project(
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Project:
    project = create_demo_project_sample(
        db, user_id=tenant.user_id, workspace_id=tenant.workspace_id
    )
    return _get_project_or_404(db, project.id, tenant.workspace_id)


@router.get("/{project_id}", response_model=ProjectDetailRead)
def get_project(
    project_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Project:
    return _get_project_or_404(db, project_id, tenant.workspace_id)


@router.patch("/{project_id}", response_model=ProjectDetailRead)
def patch_project(
    project_id: uuid.UUID,
    payload: ProjectPatchRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Project:
    project = _get_project_or_404(db, project_id, tenant.workspace_id)
    if payload.title is not None:
        project.title = payload.title
    if payload.status is not None:
        project.status = payload.status
    if payload.platforms is not None:
        deduped, _ = ensure_platform_formats(list(payload.platforms), {})
        project.platforms = deduped
    if payload.published_notes is not None:
        project.published_notes = payload.published_notes
    db.commit()
    return _get_project_or_404(db, project.id, tenant.workspace_id)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Response:
    project = _get_project_or_404(db, project_id, tenant.workspace_id)
    R2StorageService().delete_project_prefix(project.id)
    db.delete(project)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{project_id}/brief", response_model=BriefRead)
def upsert_brief(
    project_id: uuid.UUID,
    payload: BriefUpsertRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Brief:
    project = _get_project_or_404(db, project_id, tenant.workspace_id)
    data = payload.model_dump()

    if project.brief is None:
        brief = Brief(
            user_id=tenant.user_id,
            workspace_id=tenant.workspace_id,
            project_id=project.id,
            **data,
        )
        db.add(brief)
    else:
        brief = project.brief
        for k, v in data.items():
            setattr(brief, k, v)

    project.platforms = list(payload.platforms)
    db.commit()
    db.refresh(brief)
    return brief


@router.post("/{project_id}/research", response_model=BriefRead)
def generate_research(
    project_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> Brief:
    _, brief = _require_brief(db, project_id, tenant.workspace_id)
    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))
    ai = get_ai_provider(brand_kit=brand_ctx, client_ip=tenant.client_ip, db=db)

    output, is_mock = ai.generate_research(brief)
    summary = output.model_dump()
    summary["isMock"] = is_mock
    summary["fallbackReason"] = ai.fallback_reason if is_mock else ""
    brief.research_summary = summary
    db.commit()
    db.refresh(brief)
    return brief


@router.post("/{project_id}/ideas", response_model=list[IdeaRead])
def generate_ideas(
    project_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[Idea]:
    _, brief = _require_brief(db, project_id, tenant.workspace_id)
    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))
    ai = get_ai_provider(brand_kit=brand_ctx, client_ip=tenant.client_ip, db=db)

    output, is_mock = ai.generate_ideas(brief)

    # Preserve selected ideas while clearing unselected ones
    existing = db.scalars(
        select(Idea).where(Idea.project_id == project_id, Idea.workspace_id == tenant.workspace_id)
    ).all()
    has_selected = False
    for item in existing:
        if item.is_selected:
            has_selected = True
        else:
            db.delete(item)
    db.flush()

    for idx, gen in enumerate(output.ideas):
        idea = Idea(
            user_id=tenant.user_id,
            workspace_id=tenant.workspace_id,
            project_id=project_id,
            title=gen.title[:300],
            hook=gen.hook[:500],
            angle=gen.angle[:500],
            content_pillar=gen.content_pillar[:150],
            reason=gen.reason,
            assumptions=list(gen.assumptions),
            is_selected=(not has_selected and idx == 0),
            is_mock=is_mock,
        )
        db.add(idea)

    db.commit()
    return list(
        db.scalars(
            select(Idea)
            .where(Idea.project_id == project_id, Idea.workspace_id == tenant.workspace_id)
            .order_by(Idea.is_selected.desc(), Idea.created_at.asc())
        ).all()
    )


@router.post("/{project_id}/ideas/{idea_id}/select", response_model=list[IdeaRead])
def select_idea(
    project_id: uuid.UUID,
    idea_id: uuid.UUID,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[Idea]:
    _get_project_or_404(db, project_id, tenant.workspace_id)
    ideas = db.scalars(
        select(Idea).where(Idea.project_id == project_id, Idea.workspace_id == tenant.workspace_id)
    ).all()
    target = next((i for i in ideas if i.id == idea_id), None)
    if target is None:
        raise CreatorAPIError(404, "IDEA_NOT_FOUND", "Không tìm thấy ý tưởng cần chọn.")

    for i in ideas:
        i.is_selected = i.id == idea_id
    db.commit()

    return list(
        db.scalars(
            select(Idea)
            .where(Idea.project_id == project_id, Idea.workspace_id == tenant.workspace_id)
            .order_by(Idea.is_selected.desc(), Idea.created_at.asc())
        ).all()
    )


@router.post("/{project_id}/variants", response_model=list[VariantRead])
def generate_variants(
    project_id: uuid.UUID,
    payload: GenerateVariantsRequest,
    tenant: TenantContext = Depends(get_tenant_context),
    db: Session = Depends(get_db),
) -> list[PostVariant]:
    project, brief = _require_brief(db, project_id, tenant.workspace_id)
    brand_ctx = serialize_brand_context(get_active_brand_kit(db, tenant.workspace_id))

    selected_idea: Idea | None = None
    if payload.idea_id is not None:
        selected_idea = db.scalar(
            select(Idea).where(
                Idea.id == payload.idea_id,
                Idea.project_id == project_id,
                Idea.workspace_id == tenant.workspace_id,
            )
        )
    if selected_idea is None:
        selected_idea = db.scalar(
            select(Idea).where(
                Idea.project_id == project_id,
                Idea.workspace_id == tenant.workspace_id,
                Idea.is_selected.is_(True),
            )
        )

    existing_by_platform = {v.platform: v for v in project.variants}
    platforms, fmt_map = ensure_platform_formats(list(brief.platforms), dict(brief.format_by_platform))

    # Only consume AI quota when at least one platform will be generated
    to_generate = [
        p for p in platforms if (p not in existing_by_platform) or payload.overwrite_existing
    ]
    if to_generate:
        ai = get_ai_provider(brand_kit=brand_ctx, client_ip=tenant.client_ip, db=db)
        for plat in to_generate:
            fmt = fmt_map[plat]
            draft, is_mock = ai.generate_variant(brief, selected_idea, plat, fmt, payload.formula)
            existing = existing_by_platform.get(plat)

            if existing is not None:
                record_revision(
                    db,
                    variant=existing,
                    source="ai_generate",
                    note="Snapshot trước khi tạo lại bản nháp",
                )
                variant = existing
            else:
                variant = PostVariant(
                    user_id=tenant.user_id,
                    workspace_id=tenant.workspace_id,
                    project_id=project.id,
                    platform=plat,
                    format=fmt,
                    status="draft",
                    checklist_state=dict(DEFAULT_CHECKLIST_STATE),
                )
                db.add(variant)
                db.flush()

            variant.idea_id = selected_idea.id if selected_idea else None
            variant.format = fmt
            variant.hook = draft.hook
            variant.context = draft.context
            variant.body = draft.body
            variant.cta = draft.cta
            variant.hashtags = normalize_hashtags(draft.hashtags)
            variant.keywords = list(draft.keywords)
            variant.cover_text = draft.cover_text[:300]
            variant.assumptions = list(draft.assumptions)
            variant.warnings = list(draft.warnings)
            variant.is_mock = is_mock

            # Auto-generate matching media plan so Step 4 is ready immediately
            if fmt == "short_video":
                vp, vp_mock = ai.generate_video_plan(
                    brief, variant, brief.target_duration_seconds or 30
                )
                variant.video_plan = vp.model_dump()
                variant.image_plan = None
                variant.is_mock = variant.is_mock or vp_mock
            else:
                img_type = "carousel" if fmt == "carousel" else "single"
                slides = 4 if fmt == "carousel" else 1
                ip, ip_mock = ai.generate_image_plan(brief, variant, img_type, slides)
                variant.image_plan = ip.model_dump()
                variant.video_plan = None
                variant.is_mock = variant.is_mock or ip_mock

            db.flush()
            record_revision(
                db,
                variant=variant,
                source="ai_generate",
                note=f"Tạo bản nháp {plat.upper()} ({payload.formula.upper()})",
            )

        db.commit()

    return list(
        db.scalars(
            select(PostVariant)
            .options(selectinload(PostVariant.assets), selectinload(PostVariant.reviews))
            .where(
                PostVariant.project_id == project.id,
                PostVariant.workspace_id == tenant.workspace_id,
            )
            .order_by(PostVariant.created_at.asc())
        ).all()
    )
