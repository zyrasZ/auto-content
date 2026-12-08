# DATABASE_DESIGN.md — Database Schema & Migration Design

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ WORKSPACES : owns
    WORKSPACES ||--o{ BRAND_KITS : configures
    WORKSPACES ||--o{ SOCIAL_ACCOUNTS : connects
    WORKSPACES ||--o{ PROJECTS : contains
    PROJECTS ||--o| BRIEFS : defines
    PROJECTS ||--o{ IDEAS : generates
    PROJECTS ||--o{ POST_VARIANTS : produces
    PROJECTS ||--o{ ASSETS : owns
    IDEAS ||--o{ POST_VARIANTS : inspires
    POST_VARIANTS ||--o{ REVISIONS : snapshots
    POST_VARIANTS ||--o{ REVIEWS : evaluates
    POST_VARIANTS ||--o{ METRIC_SNAPSHOTS : tracks
    POST_VARIANTS ||--o{ ASSETS : attaches
```

---

## 2. Shared ORM Conventions (`models/base.py`)

- **Cross-Database JSON Column:** `JSONType = JSON().with_variant(JSONB(), "postgresql")` — renders native `JSONB` on PostgreSQL and standard `JSON` on SQLite for fast local/CI testing.
- **`TimestampMixin`:** `created_at` (`DateTime(timezone=True)`, UTC default) & `updated_at` (`DateTime(timezone=True)`, UTC default + `onupdate`).
- **`TenantMixin`:** `user_id` (UUID FK → `users.id ON DELETE CASCADE`, indexed) + `workspace_id` (UUID FK → `workspaces.id ON DELETE CASCADE`, indexed). Every domain query filters strictly by `workspace_id`.

---

## 3. Table Specifications

### 3.1 Tenancy Tables
| Table | Columns | Notes / Indexes |
|---|---|---|
| `users` | `id` (UUID PK), `email` (String 255, unique, indexed), `full_name` (String 255), `is_active` (Bool), `default_workspace_id` (UUID nullable), timestamps | Represents guest session owners (`demo_<id>@guest.local`) or admin user. |
| `workspaces` | `id` (UUID PK), `name` (String 255), `slug` (String 120, unique, indexed), `plan_tier` (String 50), `owner_id` (UUID FK `users.id` CASCADE, indexed), timestamps | `plan_tier` values: `"personal_mvp"`, `"recruiter_demo"`. Guest cleanup queries `plan_tier` + `updated_at`. |

### 3.2 Brand & Social Connection Tables
| Table | Columns | Constraints / Notes |
|---|---|---|
| `brand_kits` | `id` (UUID PK), `TenantMixin`, `shop_name` (String 200 NOT NULL), `tagline` (String 300), `tone` (String 120), `brand_voice` (Text), `forbidden_claims` (Text), `default_cta` (String 500), `heading_font` (String 120), `body_font` (String 120), `bg_color` (String 20), `text_color` (String 20), `accent_color` (String 20), `visual_style` (Text), `logo_position_note` (String 255), `is_default` (Bool), timestamps | Application guarantees max 1 `is_default=True` per `workspace_id`. Public Demo seeds fictional kits (*Luna Botanical*, *Aura Roastery*). |
| `social_accounts` | `id` (UUID PK), `TenantMixin`, `platform` (String 32, indexed), `account_id` (String 128, indexed), `account_name` (String 255), `category` (String 120 nullable), `avatar_url` (String 500 nullable), `encrypted_access_token` (Text NOT NULL), `token_type` (String 64), `token_expires_at` (DateTime nullable), `is_active` (Bool), `metadata_json` (JSONType), timestamps | Token encrypted with Fernet `TokenCipher`. Unused or simulated-only in Public `DEMO_MODE=true`. |

### 3.3 Creator Studio Tables
| Table | Columns | Constraints / Notes |
|---|---|---|
| `projects` | `id` (UUID PK), `TenantMixin`, `title` (String 255 NOT NULL), `status` (String 32, indexed: `draft \| ready \| published_manual`), `platforms` (JSONType list), `is_demo` (Bool), `published_manual_at` (DateTime nullable), `published_notes` (Text), timestamps | Cascades delete to Brief, Ideas, Variants, Assets. |
| `briefs` | `id` (UUID PK), `TenantMixin`, `project_id` (UUID FK `projects.id` CASCADE, unique, indexed), `topic` (String 500), `audience` (String 500), `objective` (String 64), `platforms` (JSONType), `format_by_platform` (JSONType), `product` (String 500), `pain_point` (Text), `insight` (Text), `key_message` (Text), `tone` (String 120), `content_pillar` (String 150), `angle` (String 300), `keywords` (JSONType), `facts` (JSONType), `source_urls` (JSONType), `offer` (String 500), `brand_voice` (Text), `forbidden_claims` (Text), `cta` (String 500), `language` (String 32), `target_duration_seconds` (Int nullable), `research_summary` (JSONType nullable), timestamps | `1:1` with `projects`. |
| `ideas` | `id` (UUID PK), `TenantMixin`, `project_id` (UUID FK `projects.id` CASCADE, indexed), `title` (String 300), `hook` (String 500), `angle` (String 500), `content_pillar` (String 150), `reason` (Text), `assumptions` (JSONType), `is_selected` (Bool), `is_mock` (Bool), timestamps | Regeneration preserves `is_selected=True` row. |
| `post_variants` | `id` (UUID PK), `TenantMixin`, `project_id` (UUID FK `projects.id` CASCADE, indexed), `idea_id` (UUID FK `ideas.id` SET NULL, nullable), `platform` (String 32, indexed), `format` (String 32), `status` (String 32, indexed), `hook` (Text), `context` (Text), `body` (Text), `cta` (Text), `hashtags` (JSONType), `keywords` (JSONType), `cover_text` (String 300), `image_plan` (JSONType nullable), `video_plan` (JSONType nullable), `assumptions` (JSONType), `warnings` (JSONType), `is_mock` (Bool), `checklist_state` (JSONType), timestamps | Separate row per platform (`facebook`, `tiktok`). |
| `revisions` | `id` (UUID PK), `TenantMixin`, `variant_id` (UUID FK `post_variants.id` CASCADE, indexed), `version_number` (Int), `source` (String 32: `manual \| ai_generate \| ai_rewrite \| restore`), `note` (String 300), `snapshot_json` (JSONType), timestamps | Append-only version log ordered by `version_number DESC`. |
| `assets` | `id` (UUID PK), `TenantMixin`, `project_id` (UUID FK `projects.id` CASCADE, indexed), `variant_id` (UUID FK `post_variants.id` SET NULL, nullable, indexed), `file_name` (String 255), `mime_type` (String 120), `file_size` (Int), `width` (Int nullable), `height` (Int nullable), `storage_url` (String 500), `kind` (String 32: `image \| video \| logo`), `is_compressed` (Bool), timestamps | Stores R2 HTTPS URL in cloud prod or `/media/...` in local dev. |
| `reviews` | `id` (UUID PK), `TenantMixin`, `variant_id` (UUID FK `post_variants.id` CASCADE, indexed), `total_score` (Int nullable), `criteria_scores` (JSONType list), `warnings` (JSONType), `is_mock` (Bool), timestamps | `total_score` is `NULL` if `hook` or `body` is blank. |
| `metric_snapshots` | `id` (UUID PK), `TenantMixin`, `variant_id` (UUID FK `post_variants.id` CASCADE, indexed), `platform` (String 32), `measured_at` (DateTime), nullable counts (`reach`, `impressions`, `views`, `likes`, `comments`, `shares`, `saves`, `completed_views`, `clicks`, `conversions`), nullable floats (`average_watch_seconds`, `duration_seconds`), `notes` (Text), timestamps | Null-preserving! Empty metrics remain SQL `NULL`, never `0`. |

---

## 4. Migration Strategy & Technical Debt Remediation

- **Observed Debt in Original Repo:** `alembic/versions/0001_initial_schema.py` defines only 6 legacy tables (`users`, `workspaces`, `brand_voices`, `social_accounts`, `content_posts`, `publish_logs`), omitting all 9 Creator Studio tables (`brand_kits`, `projects`, `briefs`, `ideas`, `post_variants`, `revisions`, `assets`, `reviews`, `metric_snapshots`).
- **Required Fix in Public Rebuild:**
  1. Do **not** include unused legacy tables (`brand_voices`, `content_posts`, `publish_logs`) in the new repository.
  2. Author clean initial Alembic migration `0001_autocontent_schema.py` (or `0001` + `0002` if preserving upgrade path) creating all **12 active tables** (`users`, `workspaces`, `brand_kits`, `social_accounts`, `projects`, `briefs`, `ideas`, `post_variants`, `revisions`, `assets`, `reviews`, `metric_snapshots`) with all FK cascades and indexes.
  3. Set `AUTO_CREATE_TABLES=false` in production so schema evolution goes exclusively through `alembic upgrade head`.

---

## 5. Guest Session Cleanup Policy (`Proposed`)

- Guest workspaces carry `workspaces.plan_tier = "recruiter_demo"`.
- A lightweight scheduled cleanup function deletes `workspaces` where `plan_tier == "recruiter_demo"` and `updated_at < NOW() - INTERVAL '24 hours'` (cascade-cleaning all child DB rows and triggering R2 prefix cleanup for `creator/{project_id}/`).
