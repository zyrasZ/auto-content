"""Pydantic v2 request/response DTOs and domain validators for AutoContent."""

from __future__ import annotations

from datetime import datetime
import re
from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.errors import CreatorAPIError

PlatformLiteral = Literal["facebook", "tiktok"]
FormatLiteral = Literal["image_post", "carousel", "short_video"]
ProjectStatusLiteral = Literal["draft", "ready", "published_manual"]
ObjectiveLiteral = Literal[
    "awareness", "education", "engagement", "trust", "traffic", "leads", "sales", "retention"
]
FormulaLiteral = Literal["aida", "pas", "bab", "storytelling", "free"]

_HEX_RE = re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")


def _dedupe_platforms(platforms: list[str]) -> list[str]:
    seen: list[str] = []
    for p in platforms:
        if p in ("facebook", "tiktok") and p not in seen:
            seen.append(p)
    return seen


def normalize_hashtags(tags: list[str]) -> list[str]:
    cleaned: list[str] = []
    for raw in tags:
        t = raw.strip()
        if not t:
            continue
        if not t.startswith("#"):
            t = f"#{t}"
        if t not in cleaned:
            cleaned.append(t)
    return cleaned


def ensure_platform_formats(
    platforms: list[str], format_by_platform: dict[str, str] | None
) -> tuple[list[str], dict[str, str]]:
    deduped = _dedupe_platforms(platforms)
    if not deduped:
        raise CreatorAPIError(
            422,
            "VALIDATION_ERROR",
            "Vui lòng chọn ít nhất 1 nền tảng (Facebook hoặc TikTok).",
            {"platforms": "Chọn ít nhất 1 nền tảng."},
        )

    fmt_map = dict(format_by_platform or {})
    normalized: dict[str, str] = {}
    for p in deduped:
        default_fmt = "image_post" if p == "facebook" else "short_video"
        chosen = fmt_map.get(p, default_fmt)
        if chosen not in ("image_post", "carousel", "short_video"):
            chosen = default_fmt
        # Business invariant: TikTok does not use single image_post; normalize to carousel
        if p == "tiktok" and chosen == "image_post":
            chosen = "carousel"
        normalized[p] = chosen
    return deduped, normalized


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Brand Kits ---

class BrandKitUpsertRequest(BaseModel):
    shop_name: str
    tagline: str = ""
    tone: str = ""
    brand_voice: str = ""
    forbidden_claims: str = ""
    default_cta: str = ""
    heading_font: str = "Be Vietnam Pro"
    body_font: str = "Inter"
    bg_color: str = "#FAFAFA"
    text_color: str = "#09090B"
    accent_color: str = "#2563EB"
    visual_style: str = ""
    logo_position_note: str = ""
    is_default: bool = False

    @field_validator("shop_name")
    @classmethod
    def validate_shop_name(cls, v: str) -> str:
        trimmed = v.strip()
        if len(trimmed) < 2:
            raise ValueError("Tên thương hiệu cần ít nhất 2 ký tự.")
        return trimmed

    @field_validator("bg_color", "text_color", "accent_color")
    @classmethod
    def validate_hex_color(cls, v: str) -> str:
        val = v.strip()
        if not _HEX_RE.match(val):
            raise ValueError("Mã màu phải là Hex hợp lệ (#RGB hoặc #RRGGBB).")
        return val.upper()


class BrandKitRead(ORMModel):
    id: uuid.UUID
    shop_name: str
    tagline: str
    tone: str
    brand_voice: str
    forbidden_claims: str
    default_cta: str
    heading_font: str
    body_font: str
    bg_color: str
    text_color: str
    accent_color: str
    visual_style: str
    logo_position_note: str
    is_default: bool
    created_at: datetime
    updated_at: datetime


# --- Briefs ---

class BriefUpsertRequest(BaseModel):
    topic: str
    audience: str
    objective: ObjectiveLiteral = "engagement"
    platforms: list[PlatformLiteral] = Field(min_length=1)
    format_by_platform: dict[str, FormatLiteral] = Field(default_factory=dict)
    product: str = ""
    pain_point: str = ""
    insight: str = ""
    key_message: str = ""
    tone: str = ""
    content_pillar: str = ""
    angle: str = ""
    keywords: list[str] = Field(default_factory=list)
    facts: list[str] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)
    offer: str = ""
    brand_voice: str = ""
    forbidden_claims: str = ""
    cta: str = ""
    language: str = "vi"
    target_duration_seconds: int | None = 30

    @field_validator("topic")
    @classmethod
    def validate_topic(cls, v: str) -> str:
        trimmed = v.strip()
        if len(trimmed) < 3:
            raise ValueError("Chủ đề cần ít nhất 3 ký tự.")
        return trimmed

    @field_validator("audience")
    @classmethod
    def validate_audience(cls, v: str) -> str:
        trimmed = v.strip()
        if len(trimmed) < 3:
            raise ValueError("Đối tượng mục tiêu cần ít nhất 3 ký tự.")
        return trimmed

    @field_validator("target_duration_seconds")
    @classmethod
    def validate_duration(cls, v: int | None) -> int | None:
        if v is not None and not (5 <= v <= 180):
            raise ValueError("Thời lượng mục tiêu phải từ 5 đến 180 giây.")
        return v

    @field_validator("source_urls")
    @classmethod
    def validate_source_urls(cls, v: list[str]) -> list[str]:
        cleaned: list[str] = []
        for url in v:
            u = url.strip()
            if not u:
                continue
            if not (u.startswith("http://") or u.startswith("https://")):
                raise ValueError("URL nguồn tham khảo phải bắt đầu bằng http:// hoặc https://.")
            cleaned.append(u)
        return cleaned

    @model_validator(mode="after")
    def normalize_platforms(self) -> "BriefUpsertRequest":
        deduped, fmt_map = ensure_platform_formats(list(self.platforms), dict(self.format_by_platform))
        self.platforms = deduped  # type: ignore[assignment]
        self.format_by_platform = fmt_map  # type: ignore[assignment]
        return self


class BriefRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    topic: str
    audience: str
    objective: str
    platforms: list[str]
    format_by_platform: dict[str, str]
    product: str
    pain_point: str
    insight: str
    key_message: str
    tone: str
    content_pillar: str
    angle: str
    keywords: list[str]
    facts: list[str]
    source_urls: list[str]
    offer: str
    brand_voice: str
    forbidden_claims: str
    cta: str
    language: str
    target_duration_seconds: int | None
    research_summary: dict | None
    created_at: datetime
    updated_at: datetime


# --- Ideas, Assets, Revisions, Reviews, Variants ---

class IdeaRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    hook: str
    angle: str
    content_pillar: str
    reason: str
    assumptions: list[str]
    is_selected: bool
    is_mock: bool
    created_at: datetime


class AssetRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    variant_id: uuid.UUID | None
    file_name: str
    mime_type: str
    file_size: int
    width: int | None
    height: int | None
    storage_url: str
    kind: str
    is_compressed: bool
    created_at: datetime


class RevisionRead(ORMModel):
    id: uuid.UUID
    variant_id: uuid.UUID
    version_number: int
    source: str
    note: str
    snapshot_json: dict
    created_at: datetime


class ReviewRead(ORMModel):
    id: uuid.UUID
    variant_id: uuid.UUID
    total_score: int | None
    criteria_scores: list[dict]
    warnings: list[str]
    is_mock: bool
    created_at: datetime


class VariantRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    idea_id: uuid.UUID | None
    platform: str
    format: str
    status: str
    hook: str
    context: str
    body: str
    cta: str
    hashtags: list[str]
    keywords: list[str]
    cover_text: str
    image_plan: dict | None
    video_plan: dict | None
    assumptions: list[str]
    warnings: list[str]
    is_mock: bool
    checklist_state: dict[str, bool]
    assets: list[AssetRead] = Field(default_factory=list)
    reviews: list[ReviewRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


# --- Projects ---

class ProjectCreateRequest(BaseModel):
    title: str
    platforms: list[PlatformLiteral] = Field(min_length=1)
    brief: BriefUpsertRequest | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        trimmed = v.strip()
        if len(trimmed) < 2:
            raise ValueError("Tên dự án cần ít nhất 2 ký tự.")
        return trimmed

    @model_validator(mode="after")
    def dedupe(self) -> "ProjectCreateRequest":
        self.platforms = _dedupe_platforms(list(self.platforms))  # type: ignore[assignment]
        if not self.platforms:
            raise ValueError("Cần chọn ít nhất 1 nền tảng.")
        return self


class ProjectPatchRequest(BaseModel):
    title: str | None = None
    status: ProjectStatusLiteral | None = None
    platforms: list[PlatformLiteral] | None = None
    published_notes: str | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return None
        trimmed = v.strip()
        if len(trimmed) < 2:
            raise ValueError("Tên dự án cần ít nhất 2 ký tự.")
        return trimmed


class ProjectListItemRead(ORMModel):
    id: uuid.UUID
    title: str
    status: str
    platforms: list[str]
    is_demo: bool
    published_manual_at: datetime | None
    published_notes: str
    variants_count: int = 0
    created_at: datetime
    updated_at: datetime


class ProjectDetailRead(ORMModel):
    id: uuid.UUID
    title: str
    status: str
    platforms: list[str]
    is_demo: bool
    published_manual_at: datetime | None
    published_notes: str
    brief: BriefRead | None = None
    ideas: list[IdeaRead] = Field(default_factory=list)
    variants: list[VariantRead] = Field(default_factory=list)
    assets: list[AssetRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


# --- Variant Actions ---

class GenerateVariantsRequest(BaseModel):
    idea_id: uuid.UUID | None = None
    formula: FormulaLiteral = "pas"
    overwrite_existing: bool = False


class VariantPatchRequest(BaseModel):
    hook: str | None = None
    context: str | None = None
    body: str | None = None
    cta: str | None = None
    hashtags: list[str] | None = None
    keywords: list[str] | None = None
    cover_text: str | None = None
    image_plan: dict | None = None
    video_plan: dict | None = None
    note: str = ""


class RewriteRequest(BaseModel):
    target: Literal["hook", "context", "body", "cta", "hashtags"]
    action: Literal["3_hooks", "shorten", "expand", "change_tone", "custom"]
    tone: str | None = None
    instruction: str | None = None


class RewriteResponse(BaseModel):
    target: str
    original_text: str
    proposals: list[str]
    is_mock: bool
    warning: str = ""


class MediaPlanRequest(BaseModel):
    image_type: Literal["single", "carousel", "infographic", "meme", "quote", "before_after"] = "single"
    slide_count: int = Field(default=1, ge=1, le=10)
    duration_seconds: int = Field(default=30, ge=10, le=180)


class ChecklistUpdateRequest(BaseModel):
    checklist_state: dict[str, bool]


class StatusUpdateRequest(BaseModel):
    status: ProjectStatusLiteral
    published_notes: str = ""


class FacebookPublishRequest(BaseModel):
    social_account_id: uuid.UUID | None = None
    page_id: str | None = None
    use_env_fallback: bool = True


class FacebookPublishResponse(BaseModel):
    success: bool
    simulated: bool = False
    page_id: str
    page_name: str
    post_id: str
    permalink_url: str | None = None
    published_mode: str
    media_count: int
    variant: VariantRead


# --- Analytics ---

class MetricSnapshotCreateRequest(BaseModel):
    measured_at: datetime | None = None
    reach: int | None = Field(default=None, ge=0)
    impressions: int | None = Field(default=None, ge=0)
    views: int | None = Field(default=None, ge=0)
    likes: int | None = Field(default=None, ge=0)
    comments: int | None = Field(default=None, ge=0)
    shares: int | None = Field(default=None, ge=0)
    saves: int | None = Field(default=None, ge=0)
    completed_views: int | None = Field(default=None, ge=0)
    clicks: int | None = Field(default=None, ge=0)
    conversions: int | None = Field(default=None, ge=0)
    average_watch_seconds: float | None = Field(default=None, ge=0)
    duration_seconds: float | None = Field(default=None, ge=0)
    notes: str = ""


class ComputedMetricsRead(BaseModel):
    engagement: int | None = None
    missing_engagement_components: list[str] = Field(default_factory=list)
    er_by_reach_pct: float | None = None
    er_by_impressions_pct: float | None = None
    er_by_views_pct: float | None = None
    ctr_pct: float | None = None
    conversion_rate_pct: float | None = None
    average_watch_pct: float | None = None
    completion_rate_pct: float | None = None


class MetricsAnalysisRead(BaseModel):
    summary: str
    hypotheses: list[str]
    warnings: list[str]
    is_mock: bool


class MetricSnapshotWithAnalysisRead(ORMModel):
    id: uuid.UUID
    variant_id: uuid.UUID
    platform: str
    measured_at: datetime
    reach: int | None
    impressions: int | None
    views: int | None
    likes: int | None
    comments: int | None
    shares: int | None
    saves: int | None
    completed_views: int | None
    clicks: int | None
    conversions: int | None
    average_watch_seconds: float | None
    duration_seconds: float | None
    notes: str
    computed: ComputedMetricsRead
    analysis: MetricsAnalysisRead
    created_at: datetime
