"""Creator Studio ORM models covering BrandKit, SocialAccount, Projects, and 6-step artifacts."""

from datetime import date, datetime
import uuid

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, JSONType, TenantMixin, TimestampMixin, utcnow


class BrandKit(Base, TimestampMixin, TenantMixin):
    __tablename__ = "brand_kits"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    shop_name: Mapped[str] = mapped_column(String(200), nullable=False)
    tagline: Mapped[str] = mapped_column(String(300), default="", nullable=False)
    tone: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    brand_voice: Mapped[str] = mapped_column(Text, default="", nullable=False)
    forbidden_claims: Mapped[str] = mapped_column(Text, default="", nullable=False)
    default_cta: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    heading_font: Mapped[str] = mapped_column(String(120), default="Be Vietnam Pro", nullable=False)
    body_font: Mapped[str] = mapped_column(String(120), default="Inter", nullable=False)
    bg_color: Mapped[str] = mapped_column(String(20), default="#FAFAFA", nullable=False)
    text_color: Mapped[str] = mapped_column(String(20), default="#09090B", nullable=False)
    accent_color: Mapped[str] = mapped_column(String(20), default="#2563EB", nullable=False)
    visual_style: Mapped[str] = mapped_column(Text, default="", nullable=False)
    logo_position_note: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class SocialAccount(Base, TimestampMixin, TenantMixin):
    __tablename__ = "social_accounts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    platform: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    account_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    account_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str | None] = mapped_column(String(120), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    encrypted_access_token: Mapped[str] = mapped_column(Text, nullable=False)
    token_type: Mapped[str] = mapped_column(String(64), default="page", nullable=False)
    token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)


class Project(Base, TimestampMixin, TenantMixin):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="draft", index=True, nullable=False)
    platforms: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    published_manual_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    published_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    brief: Mapped["Brief | None"] = relationship(
        "Brief", back_populates="project", uselist=False, cascade="all, delete-orphan"
    )
    ideas: Mapped[list["Idea"]] = relationship(
        "Idea", back_populates="project", cascade="all, delete-orphan"
    )
    variants: Mapped[list["PostVariant"]] = relationship(
        "PostVariant", back_populates="project", cascade="all, delete-orphan"
    )
    assets: Mapped[list["Asset"]] = relationship(
        "Asset", back_populates="project", cascade="all, delete-orphan"
    )


class Brief(Base, TimestampMixin, TenantMixin):
    __tablename__ = "briefs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    topic: Mapped[str] = mapped_column(String(500), nullable=False)
    audience: Mapped[str] = mapped_column(String(500), nullable=False)
    objective: Mapped[str] = mapped_column(String(64), default="engagement", nullable=False)
    platforms: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    format_by_platform: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)
    product: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    pain_point: Mapped[str] = mapped_column(Text, default="", nullable=False)
    insight: Mapped[str] = mapped_column(Text, default="", nullable=False)
    key_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    tone: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    content_pillar: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    angle: Mapped[str] = mapped_column(String(300), default="", nullable=False)
    keywords: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    facts: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    source_urls: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    offer: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    brand_voice: Mapped[str] = mapped_column(Text, default="", nullable=False)
    forbidden_claims: Mapped[str] = mapped_column(Text, default="", nullable=False)
    cta: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    language: Mapped[str] = mapped_column(String(32), default="vi", nullable=False)
    target_duration_seconds: Mapped[int | None] = mapped_column(Integer, default=30, nullable=True)
    research_summary: Mapped[dict | None] = mapped_column(JSONType, nullable=True)

    project: Mapped["Project"] = relationship("Project", back_populates="brief")


class Idea(Base, TimestampMixin, TenantMixin):
    __tablename__ = "ideas"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    hook: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    angle: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    content_pillar: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    reason: Mapped[str] = mapped_column(Text, default="", nullable=False)
    assumptions: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    is_selected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_mock: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="ideas")


class PostVariant(Base, TimestampMixin, TenantMixin):
    __tablename__ = "post_variants"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    idea_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ideas.id", ondelete="SET NULL"),
        nullable=True,
    )
    platform: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    format: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="draft", index=True, nullable=False)
    hook: Mapped[str] = mapped_column(Text, default="", nullable=False)
    context: Mapped[str] = mapped_column(Text, default="", nullable=False)
    body: Mapped[str] = mapped_column(Text, default="", nullable=False)
    cta: Mapped[str] = mapped_column(Text, default="", nullable=False)
    hashtags: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    keywords: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    cover_text: Mapped[str] = mapped_column(String(300), default="", nullable=False)
    image_plan: Mapped[dict | None] = mapped_column(JSONType, nullable=True)
    video_plan: Mapped[dict | None] = mapped_column(JSONType, nullable=True)
    assumptions: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    warnings: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    is_mock: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    checklist_state: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="variants")
    revisions: Mapped[list["Revision"]] = relationship(
        "Revision", back_populates="variant", cascade="all, delete-orphan"
    )
    reviews: Mapped[list["Review"]] = relationship(
        "Review", back_populates="variant", cascade="all, delete-orphan"
    )
    metric_snapshots: Mapped[list["MetricSnapshot"]] = relationship(
        "MetricSnapshot", back_populates="variant", cascade="all, delete-orphan"
    )
    assets: Mapped[list["Asset"]] = relationship("Asset", back_populates="variant")


class Revision(Base, TimestampMixin, TenantMixin):
    __tablename__ = "revisions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    variant_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("post_variants.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    source: Mapped[str] = mapped_column(String(32), default="manual", nullable=False)
    note: Mapped[str] = mapped_column(String(300), default="", nullable=False)
    snapshot_json: Mapped[dict] = mapped_column(JSONType, default=dict, nullable=False)

    variant: Mapped["PostVariant"] = relationship("PostVariant", back_populates="revisions")


class Asset(Base, TimestampMixin, TenantMixin):
    __tablename__ = "assets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    variant_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("post_variants.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    storage_url: Mapped[str] = mapped_column(String(500), nullable=False)
    kind: Mapped[str] = mapped_column(String(32), default="image", nullable=False)
    is_compressed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="assets")
    variant: Mapped["PostVariant | None"] = relationship("PostVariant", back_populates="assets")


class Review(Base, TimestampMixin, TenantMixin):
    __tablename__ = "reviews"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    variant_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("post_variants.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    total_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    criteria_scores: Mapped[list[dict]] = mapped_column(JSONType, default=list, nullable=False)
    warnings: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)
    is_mock: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    variant: Mapped["PostVariant"] = relationship("PostVariant", back_populates="reviews")


class MetricSnapshot(Base, TimestampMixin, TenantMixin):
    __tablename__ = "metric_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    variant_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("post_variants.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    platform: Mapped[str] = mapped_column(String(32), nullable=False)
    measured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    reach: Mapped[int | None] = mapped_column(Integer, nullable=True)
    impressions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    views: Mapped[int | None] = mapped_column(Integer, nullable=True)
    likes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    comments: Mapped[int | None] = mapped_column(Integer, nullable=True)
    shares: Mapped[int | None] = mapped_column(Integer, nullable=True)
    saves: Mapped[int | None] = mapped_column(Integer, nullable=True)
    completed_views: Mapped[int | None] = mapped_column(Integer, nullable=True)
    clicks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    conversions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    average_watch_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    variant: Mapped["PostVariant"] = relationship(
        "PostVariant", back_populates="metric_snapshots"
    )


class AIDailyUsage(Base):
    """Persistent UTC-day counter for public demo Gemini quota governance."""

    __tablename__ = "ai_daily_usage"

    usage_date: Mapped[date] = mapped_column(Date, primary_key=True)
    request_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
