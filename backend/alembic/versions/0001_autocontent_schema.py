"""Clean AutoContent schema covering all 12 active Creator tables + ai_daily_usage.

Revision ID: 0001_autocontent_schema
Revises:
Create Date: 2026-12-07
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_autocontent_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

JSONType = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False, server_default="Guest Creator"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("default_workspace_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "workspaces",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(120), nullable=False),
        sa.Column("plan_tier", sa.String(50), nullable=False, server_default="recruiter_demo"),
        sa.Column(
            "owner_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_workspaces_slug", "workspaces", ["slug"], unique=True)
    op.create_index("ix_workspaces_owner_id", "workspaces", ["owner_id"])

    op.create_table(
        "brand_kits",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("shop_name", sa.String(200), nullable=False),
        sa.Column("tagline", sa.String(300), nullable=False, server_default=""),
        sa.Column("tone", sa.String(120), nullable=False, server_default=""),
        sa.Column("brand_voice", sa.Text(), nullable=False, server_default=""),
        sa.Column("forbidden_claims", sa.Text(), nullable=False, server_default=""),
        sa.Column("default_cta", sa.String(500), nullable=False, server_default=""),
        sa.Column("heading_font", sa.String(120), nullable=False, server_default="Be Vietnam Pro"),
        sa.Column("body_font", sa.String(120), nullable=False, server_default="Inter"),
        sa.Column("bg_color", sa.String(20), nullable=False, server_default="#FAFAFA"),
        sa.Column("text_color", sa.String(20), nullable=False, server_default="#09090B"),
        sa.Column("accent_color", sa.String(20), nullable=False, server_default="#2563EB"),
        sa.Column("visual_style", sa.Text(), nullable=False, server_default=""),
        sa.Column("logo_position_note", sa.String(255), nullable=False, server_default=""),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_brand_kits_user_id", "brand_kits", ["user_id"])
    op.create_index("ix_brand_kits_workspace_id", "brand_kits", ["workspace_id"])

    op.create_table(
        "social_accounts",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("platform", sa.String(32), nullable=False),
        sa.Column("account_id", sa.String(128), nullable=False),
        sa.Column("account_name", sa.String(255), nullable=False),
        sa.Column("category", sa.String(120), nullable=True),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column("encrypted_access_token", sa.Text(), nullable=False),
        sa.Column("token_type", sa.String(64), nullable=False, server_default="page"),
        sa.Column("token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("metadata_json", JSONType, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_social_accounts_workspace_id", "social_accounts", ["workspace_id"])
    op.create_index("ix_social_accounts_platform", "social_accounts", ["platform"])
    op.create_index("ix_social_accounts_account_id", "social_accounts", ["account_id"])

    op.create_table(
        "projects",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="draft"),
        sa.Column("platforms", JSONType, nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("published_manual_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("published_notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_projects_workspace_id", "projects", ["workspace_id"])
    op.create_index("ix_projects_status", "projects", ["status"])

    op.create_table(
        "briefs",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Uuid(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic", sa.String(500), nullable=False),
        sa.Column("audience", sa.String(500), nullable=False),
        sa.Column("objective", sa.String(64), nullable=False, server_default="engagement"),
        sa.Column("platforms", JSONType, nullable=False),
        sa.Column("format_by_platform", JSONType, nullable=False),
        sa.Column("product", sa.String(500), nullable=False, server_default=""),
        sa.Column("pain_point", sa.Text(), nullable=False, server_default=""),
        sa.Column("insight", sa.Text(), nullable=False, server_default=""),
        sa.Column("key_message", sa.Text(), nullable=False, server_default=""),
        sa.Column("tone", sa.String(120), nullable=False, server_default=""),
        sa.Column("content_pillar", sa.String(150), nullable=False, server_default=""),
        sa.Column("angle", sa.String(300), nullable=False, server_default=""),
        sa.Column("keywords", JSONType, nullable=False),
        sa.Column("facts", JSONType, nullable=False),
        sa.Column("source_urls", JSONType, nullable=False),
        sa.Column("offer", sa.String(500), nullable=False, server_default=""),
        sa.Column("brand_voice", sa.Text(), nullable=False, server_default=""),
        sa.Column("forbidden_claims", sa.Text(), nullable=False, server_default=""),
        sa.Column("cta", sa.String(500), nullable=False, server_default=""),
        sa.Column("language", sa.String(32), nullable=False, server_default="vi"),
        sa.Column("target_duration_seconds", sa.Integer(), nullable=True),
        sa.Column("research_summary", JSONType, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_briefs_project_id", "briefs", ["project_id"], unique=True)
    op.create_index("ix_briefs_workspace_id", "briefs", ["workspace_id"])

    op.create_table(
        "ideas",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Uuid(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("hook", sa.String(500), nullable=False, server_default=""),
        sa.Column("angle", sa.String(500), nullable=False, server_default=""),
        sa.Column("content_pillar", sa.String(150), nullable=False, server_default=""),
        sa.Column("reason", sa.Text(), nullable=False, server_default=""),
        sa.Column("assumptions", JSONType, nullable=False),
        sa.Column("is_selected", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("is_mock", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_ideas_project_id", "ideas", ["project_id"])
    op.create_index("ix_ideas_workspace_id", "ideas", ["workspace_id"])

    op.create_table(
        "post_variants",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Uuid(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("idea_id", sa.Uuid(as_uuid=True), sa.ForeignKey("ideas.id", ondelete="SET NULL"), nullable=True),
        sa.Column("platform", sa.String(32), nullable=False),
        sa.Column("format", sa.String(32), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="draft"),
        sa.Column("hook", sa.Text(), nullable=False, server_default=""),
        sa.Column("context", sa.Text(), nullable=False, server_default=""),
        sa.Column("body", sa.Text(), nullable=False, server_default=""),
        sa.Column("cta", sa.Text(), nullable=False, server_default=""),
        sa.Column("hashtags", JSONType, nullable=False),
        sa.Column("keywords", JSONType, nullable=False),
        sa.Column("cover_text", sa.String(300), nullable=False, server_default=""),
        sa.Column("image_plan", JSONType, nullable=True),
        sa.Column("video_plan", JSONType, nullable=True),
        sa.Column("assumptions", JSONType, nullable=False),
        sa.Column("warnings", JSONType, nullable=False),
        sa.Column("is_mock", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("checklist_state", JSONType, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_post_variants_project_id", "post_variants", ["project_id"])
    op.create_index("ix_post_variants_workspace_id", "post_variants", ["workspace_id"])
    op.create_index("ix_post_variants_platform", "post_variants", ["platform"])
    op.create_index("ix_post_variants_status", "post_variants", ["status"])

    op.create_table(
        "revisions",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("variant_id", sa.Uuid(as_uuid=True), sa.ForeignKey("post_variants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("source", sa.String(32), nullable=False, server_default="manual"),
        sa.Column("note", sa.String(300), nullable=False, server_default=""),
        sa.Column("snapshot_json", JSONType, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_revisions_variant_id", "revisions", ["variant_id"])

    op.create_table(
        "assets",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Uuid(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("variant_id", sa.Uuid(as_uuid=True), sa.ForeignKey("post_variants.id", ondelete="SET NULL"), nullable=True),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("mime_type", sa.String(120), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("storage_url", sa.String(500), nullable=False),
        sa.Column("kind", sa.String(32), nullable=False, server_default="image"),
        sa.Column("is_compressed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_assets_project_id", "assets", ["project_id"])
    op.create_index("ix_assets_variant_id", "assets", ["variant_id"])

    op.create_table(
        "reviews",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("variant_id", sa.Uuid(as_uuid=True), sa.ForeignKey("post_variants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("total_score", sa.Integer(), nullable=True),
        sa.Column("criteria_scores", JSONType, nullable=False),
        sa.Column("warnings", JSONType, nullable=False),
        sa.Column("is_mock", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_reviews_variant_id", "reviews", ["variant_id"])

    op.create_table(
        "metric_snapshots",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("workspace_id", sa.Uuid(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("variant_id", sa.Uuid(as_uuid=True), sa.ForeignKey("post_variants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("platform", sa.String(32), nullable=False),
        sa.Column("measured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reach", sa.Integer(), nullable=True),
        sa.Column("impressions", sa.Integer(), nullable=True),
        sa.Column("views", sa.Integer(), nullable=True),
        sa.Column("likes", sa.Integer(), nullable=True),
        sa.Column("comments", sa.Integer(), nullable=True),
        sa.Column("shares", sa.Integer(), nullable=True),
        sa.Column("saves", sa.Integer(), nullable=True),
        sa.Column("completed_views", sa.Integer(), nullable=True),
        sa.Column("clicks", sa.Integer(), nullable=True),
        sa.Column("conversions", sa.Integer(), nullable=True),
        sa.Column("average_watch_seconds", sa.Float(), nullable=True),
        sa.Column("duration_seconds", sa.Float(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_metric_snapshots_variant_id", "metric_snapshots", ["variant_id"])

    op.create_table(
        "ai_daily_usage",
        sa.Column("usage_date", sa.Date(), primary_key=True),
        sa.Column("request_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("ai_daily_usage")
    op.drop_table("metric_snapshots")
    op.drop_table("reviews")
    op.drop_table("assets")
    op.drop_table("revisions")
    op.drop_table("post_variants")
    op.drop_table("ideas")
    op.drop_table("briefs")
    op.drop_table("projects")
    op.drop_table("social_accounts")
    op.drop_table("brand_kits")
    op.drop_table("workspaces")
    op.drop_table("users")
