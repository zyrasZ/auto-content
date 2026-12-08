# PRD.md — Product Requirements Document

## 1. Document Conventions & Status Taxonomy

Every requirement below specifies all **12 Spec-Driven Development attributes**:
`Requirement ID` · `Description` · `Business value` · `User story` · `Preconditions` · `Expected behavior` · `Business rules` · `Acceptance criteria` · `Error scenarios` · `Dependencies` · `Priority` · `Implementation status`.

Status values:
- **`[Existing — Implemented]`**: Live in active reference codebase.
- **`[Existing — Partially Implemented]`**: Scaffold exists in codebase; requires completion/wiring for production.
- **`[Proposed — Public Version]`**: New capability required for safe, public portfolio deployment.

---

## 2. User Personas (Summary)

1. **Beginner Business Owner:** Needs guided defaults, tooltips, simple copy/prompt export, and watermarked product photos.
2. **Experienced Content Creator:** Needs fast keyboard/panel efficiency, multi-formula drafting, section rewrites with diffing, timeline storyboards, and ratio analytics.
3. **Public Guest / Recruiter:** Needs instant access to realistic sample data, capped real AI + mock fallback, isolated workspace state, and zero risk to real business assets.

---

## 3. Functional Requirements

### REQ-01: Marketing Workspace & Project Lifecycle
- **Requirement ID:** `REQ-01`
- **Description:** Manage social content projects (`create`, `list`, `filter`, `update`, `delete`, `demo seed`) and display real-time pipeline counts (`draft`, `ready`, `published_manual`).
- **Business value:** Gives users one operational command center to track all content pieces from draft through publication.
- **User story:** As a content creator, I want to quickly create a project for Facebook and/or TikTok and filter existing projects by channel, keyword, or status so I can resume work efficiently.
- **Preconditions:** Valid workspace context (`TenantContext`).
- **Expected behavior:** Quick-create bar accepts project title (`>= 2 chars`) and platform toggles (`facebook`, `tiktok`), creates project, and opens `/projects/[id]`. Filter toolbar updates list via query params (`q`, `platform`, `status`). Pipeline strip aggregates status counts directly from returned project rows.
- **Business rules:** Project `title` trimmed length must be `>= 2`; at least one platform required; `platforms` deduplicated preserving order; delete cascades child Brief, Ideas, Variants, Revisions, Reviews, Metrics, and Assets.
- **Acceptance criteria:** Creating a valid project navigates to Studio; filtering by `tiktok` excludes Facebook-only projects; deleting removes project from DB and list.
- **Error scenarios:** Title `< 2 chars` shows inline validation error; empty platform list blocks submission; invalid project UUID returns `404 PROJECT_NOT_FOUND`.
- **Dependencies:** PostgreSQL/SQLite persistence, `TenantContext`.
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]`

### REQ-02: Brand Guidelines Management (`BrandKit`)
- **Requirement ID:** `REQ-02`
- **Description:** Full CRUD for Brand Kits storing identity (`shop_name`, `tagline`), voice (`tone`, `brand_voice`, `forbidden_claims`, `default_cta`), visual identity (`heading_font`, `body_font`, `bg_color`, `text_color`, `accent_color`, `visual_style`, `logo_position_note`), and live Brand Card preview.
- **Business value:** Eliminates repetitive brand prompting and prevents off-brand visuals or prohibited claims across posts.
- **User story:** As a small business owner, I want to save my brand colors, fonts, tone, and forbidden claims once so all AI drafts and image prompts follow them automatically.
- **Preconditions:** Active workspace; valid Hex color values (`#RGB` or `#RRGGBB`).
- **Expected behavior:** Users select starter presets or fill custom fields, view live 60/30/10 Brand Card preview, save kits, and switch default kit.
- **Business rules:** `shop_name >= 2 chars`; hex colors uppercase-normalized; setting `is_default=true` clears `is_default` on sibling kits in the same workspace; deleting the default kit promotes the latest remaining kit automatically. Public version must seed fictional kits only (*Luna Botanical*, *Aura Roastery*).
- **Acceptance criteria:** Invalid hex returns `422 VALIDATION_ERROR`; setting kit B as default updates kit A to `is_default=false`; active default kit auto-populates new Content Briefs.
- **Error scenarios:** Missing `shop_name`, invalid hex string, non-existent `kit_id` (`404 BRAND_KIT_NOT_FOUND`).
- **Dependencies:** `BrandKit` table; consumed by `BriefForm`, `MediaPlanPanel`, `GeminiAIProvider`.
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]` (Public fictional seeding `[Proposed — Public Version]`)

### REQ-03: Three-Panel Collapsible Creator Studio & Progressive Disclosure
- **Requirement ID:** `REQ-03`
- **Description:** Workspace layout inside `/projects/[id]` featuring collapsible Left Rail (Navigation & Configuration), scrollable Center Editor Canvas, collapsible Right Inspector (Live Preview & AI/Optimization), synchronized platform switcher, and `Cơ bản` / `Nâng cao` disclosure mode.
- **Business value:** Maximizes editing focus like Notion while keeping real-time visual preview and brand guardrails immediately accessible like Linear/Vercel.
- **User story:** As a creator, I want to toggle side panels and switch between Basic and Advanced controls so the interface adapts whether I want speed or granular tuning.
- **Preconditions:** Loaded `ProjectDetail`.
- **Expected behavior:** Collapse toggles persist in `localStorage`; collapsing Left panel reveals horizontal stepper in header; switching `Facebook` ↔ `TikTok` syncs across steps 3–6 and Right Panel preview; typing in Center editor streams unsaved draft changes to Right Panel `PlatformPreview`. Mobile `< 1024px` switches cleanly via 3-pane tabs (`1. Quy trình`, `2. Soạn thảo`, `3. Preview & AI`).
- **Business rules:** Core save/export/checklist controls must remain usable even when Left/Right panels are collapsed.
- **Acceptance criteria:** Live Preview reflects Hook/Body/Image Headline edits immediately before clicking Save; panel states persist across browser reload.
- **Error scenarios:** Project fails to load displays error banner and `Quay lại Workspace` CTA.
- **Dependencies:** `REQ-01`, `PlatformPreview`, step components.
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]`

### REQ-04: Content Brief Authoring & Normalization
- **Requirement ID:** `REQ-04`
- **Description:** Structured Content Brief upsert (`topic`, `audience`, `objective`, `platforms`, `format_by_platform`, plus optional `facts`, `pain_point`, `insight`, `key_message`, `tone`, `brand_voice`, `forbidden_claims`, `cta`, `keywords`, `source_urls`, `target_duration_seconds`).
- **Business value:** Captures grounded product/topic context before AI generation, preventing generic or fabricated copy.
- **User story:** As a marketing beginner, I want clear required fields with plain-language tooltips while keeping advanced fields optional so I can finish a Brief quickly.
- **Preconditions:** Existing Project.
- **Expected behavior:** New briefs pre-fill `tone`, `brand_voice`, `forbidden_claims`, `cta` from default Brand Kit. Objective dropdown updates KPI hints live. Saving persists `Brief`, syncs `Project.platforms`, and optionally advances to Step 2.
- **Business rules:** `topic >= 3 chars`; `audience >= 3 chars`; `platforms >= 1`; `source_urls` non-empty entries must start with `http://` or `https://`; `target_duration_seconds` in `[5, 180]`; TikTok format `"image_post"` auto-normalizes to `"carousel"`.
- **Acceptance criteria:** TikTok with `image_post` persists as `carousel`; invalid URL returns `422` field error without saving.
- **Error scenarios:** Validation failures mapped per field (`mergedErrors`).
- **Dependencies:** `REQ-01`, `REQ-02`.
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]`

### REQ-05: Audience Research & Angle Ideation
- **Requirement ID:** `REQ-05`
- **Description:** AI-assisted audience research summary and generation/selection of 3–5 content ideas grounded in the saved Brief.
- **Business value:** Helps users pick a focused narrative angle instead of settling for the first generic AI output.
- **User story:** As a creator, I want to analyze audience pain points and compare 3–5 angle ideas with hooks before generating full platform posts.
- **Preconditions:** Saved `Brief` (`_require_brief` guard).
- **Expected behavior:** Research populates `Brief.research_summary` (`audienceSummary`, `painPoints`, `assumedInsights`, `contentOpportunities`, `isMock`). Ideas endpoint generates 3–5 selectable cards and marks one active (`is_selected=true`).
- **Business rules:** Calling Research/Ideas without a Brief returns `400 BRIEF_REQUIRED`. Regenerating ideas deletes only unselected ideas (`is_selected=False`), preserving user's chosen idea; if none selected, first new idea auto-selects.
- **Acceptance criteria:** Selected idea persists across idea regeneration; switching selected idea updates exclusive `is_selected` flag.
- **Error scenarios:** Missing Brief (`400 BRIEF_REQUIRED`), rate limit (`429 RATE_LIMIT_EXCEEDED`), missing Idea ID (`404 IDEA_NOT_FOUND`), AI timeout falls back to labeled Mock.
- **Dependencies:** `REQ-04`, `BaseAIProvider`.
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]`

### REQ-06: Multi-Platform Variant Generation, Diff Rewrite & Revision History
- **Requirement ID:** `REQ-06`
- **Description:** Generate platform-specific `PostVariant` drafts (`facebook`, `tiktok`) using selectable copywriting formulas (`aida`, `pas`, `bab`, `storytelling`, `free`), edit sections in a Notion-style canvas, run targeted AI rewrites with Diff Modal confirmation, and maintain immutable revision history with 1-click restore.
- **Business value:** Adapts messaging per platform and lets creators iterate safely without losing prior work.
- **User story:** As a content creator, I want to rewrite just my Hook into 3 alternatives and compare differences before applying, while keeping version history to restore earlier drafts.
- **Preconditions:** Saved `Brief` (selected `Idea` optional).
- **Expected behavior:** `POST /projects/{id}/variants` generates missing platform variants (or overwrites when `overwrite_existing=true`, snapshotting before and after). `POST /variants/{id}/rewrite` returns proposals for Diff Modal. Applying or saving creates incremented `Revision.version_number`.
- **Business rules:** Existing variants are NOT overwritten when `overwrite_existing=false`. Hashtag items automatically receive `#` prefix. Escape/Cancel in Diff Modal discards proposals cleanly. Restoring a revision copies snapshot fields (including `image_plan`/`video_plan`) and logs a new `restore` revision.
- **Acceptance criteria:** Variant rewrite returns 3 proposals for `3_hooks`; Cancel leaves DB untouched; Restore increments version number rather than deleting newer revisions.
- **Error scenarios:** Non-existent revision (`404 REVISION_NOT_FOUND`), rate limit (`429`).
- **Dependencies:** `REQ-04`, `REQ-05`, `BaseAIProvider`.
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]`

### REQ-07: Media Plan, Art-Direction Prompt Builder, Timeline Validation & Asset Upload
- **Requirement ID:** `REQ-07`
- **Description:** Generate and edit structured `ImagePlan` (with product-intro text overlay copy + copyable Brand-styled Art Direction Prompt) or contiguous `VideoPlan` 9:16 storyboards, upload real image/video assets, and render live Facebook/TikTok UI mockups with safe-zone guides.
- **Business value:** Bridges copywriting and visual production cleanly while guaranteeing video timelines are mathematically valid.
- **User story:** As a creator, I want an editable image text overlay + brand-styled AI image prompt, or a validated 9:16 storyboard, plus real media upload into live platform previews.
- **Preconditions:** Existing `PostVariant`.
- **Expected behavior:** `short_video` generates/edits `VideoPlan` (`duration`, `scenes[]`); `image_post`/`carousel` generates/edits `ImagePlan` (`headline`, `supportingText`, `cta`, technical fields). Upload endpoint validates MIME + bytes, extracts image dimensions via Pillow, and stores asset URL.
- **Business rules:** Timeline validation enforces `duration > 0`, `scenes[0].start == 0`, `scenes[i].start == scenes[i-1].end`, `end > start`, `scenes[-1].end == duration`. TikTok `carousel` upgrades `image_type="single"` to `"carousel"`. Uploads accept only `JPEG/PNG/WebP` (`<= 15MB`) and `MP4/WebM/MOV` (`<= 100MB`). Cloud deployment must store assets on Cloudflare R2 (`R2StorageService`).
- **Acceptance criteria:** Overlapping or gapped storyboard returns `422 INVALID_TIMELINE`; uploading `.txt` returns `400 UNSUPPORTED_MEDIA_TYPE`; uploading valid image updates Right Panel Live Preview.
- **Error scenarios:** `INVALID_TIMELINE` (`422`), `UNSUPPORTED_MEDIA_TYPE` (`400`), `EMPTY_FILE` (`400`), `INVALID_IMAGE` (`400`), `FILE_TOO_LARGE` (`413`).
- **Dependencies:** `REQ-06`, Pillow, Cloudflare R2 (cloud prod).
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]` (Cloudflare R2 wiring `[Existing — Partially Implemented]`)

### REQ-08: Quality Rubric (0–100), Independent Checklist Gate, Export & Publishing
- **Requirement ID:** `REQ-08`
- **Description:** Server-validated 7-criterion `0–100` structural review, independent 6-item pre-publish checklist, clipboard copy, UTF-8 `.md`/`.json` export, manual publish confirmation, and direct Facebook Fanpage publishing (simulated in Public Mode).
- **Business value:** Prevents accidental publication of unverified, non-compliant, or incomplete posts.
- **User story:** As a social media manager, I want an objective structural score, a mandatory verification checklist, downloadable exports, and one-click Fanpage publishing (or safe simulation in Demo).
- **Preconditions:** Existing `PostVariant`.
- **Expected behavior:** `POST /review` computes `total_score` server-side from 7 criteria (20+20+20+15+10+5+10). `PUT /checklist` updates 6 booleans. `GET /export` streams UTF-8 Markdown or JSON. `POST /status` or `POST /publish-facebook` transitions variant & project status after verifying checklist.
- **Business rules:** Missing `hook` or `body` yields `total_score = null` ("Chưa đánh giá"). Missing hashtags do not incur penalty if omitted. Checklist all-6 `true` strictly gates `ready`, `published_manual`, and `publish-facebook`. `publish-facebook` rejects non-Facebook variants. In Public `DEMO_MODE=true`, publishing runs strictly in simulated mode without touching Meta API.
- **Acceptance criteria:** Incomplete checklist returns `422 CHECKLIST_INCOMPLETE` on `ready`/`published_manual`/`publish-facebook`; TikTok variant returns `422 UNSUPPORTED_PUBLISH_PLATFORM`; `.md` export preserves Vietnamese UTF-8 characters.
- **Error scenarios:** `CHECKLIST_INCOMPLETE` (`422`), `UNSUPPORTED_PUBLISH_PLATFORM` (`422`), `EMPTY_POST_CONTENT` (`422`), `FACEBOOK_TOKEN_EXPIRED` (`400`), `FACEBOOK_PERMISSION_DENIED` (`400`).
- **Dependencies:** `REQ-06`, `rubric.py`, `exporter.py`, `publisher.py`.
- **Priority:** `P0 (Must Have)`
- **Implementation status:** `[Existing — Implemented]` (Simulated Demo mode `[Proposed — Public Version]`)

### REQ-09: Null-Safe Post-Publish Analytics & Improvement Hypotheses
- **Requirement ID:** `REQ-09`
- **Description:** Per-variant manual metric snapshot CRUD (`reach`, `impressions`, `views`, `likes`, `comments`, `shares`, `saves`, `average_watch_seconds`, `duration_seconds`, `completed_views`, `clicks`, `conversions`, `notes`), denominator-aware KPI calculations, and AI/rule-based testable hypotheses.
- **Business value:** Replaces misleading vanity numbers with mathematically honest diagnostic feedback separated by platform.
- **User story:** As a creator, I want to log platform metrics over time—leaving unavailable fields blank—and see accurate engagement, watch %, completion rate, CTR, conversion rate, and improvement hypotheses.
- **Preconditions:** Existing `PostVariant`.
- **Expected behavior:** Form sends `null` for empty inputs, persists `MetricSnapshot`, returns computed ratios and `[Giả thuyết]` improvement suggestions.
- **Business rules:** Empty inputs remain `None` (never `0`). Negative numbers rejected (`ge=0`). Division by `None` or `<= 0` yields `None` (`N/A`). `average_watch_pct` may exceed `100%` on video loops/replays and stays strictly separate from `completion_rate_pct` (`completed_views / views`). Facebook and TikTok metrics never average together.
- **Acceptance criteria:** `avgWatch=45`, `duration=30`, `completedViews=200`, `views=1000`, `reach=null` computes `average_watch_pct=150.0`, `completion_rate_pct=20.0`, `er_by_reach_pct=null`.
- **Error scenarios:** Negative input blocked client-side & `422`; missing snapshot delete returns `404 METRIC_SNAPSHOT_NOT_FOUND`.
- **Dependencies:** `REQ-06`, `analytics.py`.
- **Priority:** `P1 (High Value)`
- **Implementation status:** `[Existing — Implemented]`

### REQ-10: Batch Media Studio (`/image-tools`)
- **Requirement ID:** `REQ-10`
- **Description:** Live HTML5 Canvas logo + text watermark previewer paired with synchronous Pillow batch processor (resize, format conversion, target-KB optimization, individual preview or ZIP download).
- **Business value:** Prepares crisp, lightweight, brand-watermarked product photos directly inside the workspace before upload.
- **User story:** As a shop owner, I want to drag my logo and watermark text on a live preview and batch-compress up to multiple product photos under a target KB size as a ZIP.
- **Preconditions:** 1+ valid image file(s).
- **Expected behavior:** Client drags logo/text updating `logo_x_pct`/`logo_y_pct`/`watermark_x_pct`/`watermark_y_pct`, submits `multipart/form-data` to `POST /image-tools/process-batch`, receives base64 previews with size reduction metrics or `edited-images.zip`.
- **Business rules:** Enforces EXIF orientation transpose; clamps scale (`3–60%`) and opacity (`0.05–1.0`); supports corner or rotated tiled watermark; public free-tier cloud deployment should cap batch count (e.g., 10–15 images) to stay within 512MB container RAM.
- **Acceptance criteria:** Output JPEG/WebP/PNG dimensions respect `max_width` aspect ratio; `target_kb` attempts compression under threshold; ZIP archive opens cleanly with deduplicated filenames.
- **Error scenarios:** Empty file list (`400`), corrupted image decode error, RAM limit if oversized batch on free tier.
- **Dependencies:** Pillow, system Noto/DejaVu fonts (`Dockerfile`).
- **Priority:** `P1 (High Value)`
- **Implementation status:** `[Existing — Implemented]`

### REQ-11: Session-Isolated Public Guest Workspaces & Quota Guard
- **Requirement ID:** `REQ-11`
- **Description:** Zero-login public guest session system isolating data per browser session, seeding fictional Brand Kits + complete 6-step showcase projects, exposing 1-click Demo Reset, and enforcing hourly/daily real Gemini usage caps with transparent Mock fallback.
- **Business value:** Enables public recruiters and prospective users to evaluate the full application immediately with zero data leakage or runaway AI costs.
- **User story:** As a public visitor or recruiter, I want to test creating, editing, generating AI drafts, and resetting sample content in my own private sandbox without logging in or affecting other visitors.
- **Preconditions:** Public deployment with `DEMO_MODE=true`.
- **Expected behavior:** First request assigns signed `HttpOnly` cookie / `X-Demo-Session` UUID linked to an isolated `Workspace` (`plan_tier="recruiter_demo"`), seeded with fictional Brand Kits and showcase projects. `POST /demo/reset` restores clean seed state for that session only. Stale workspaces (`> 24h` inactive) auto-purge.
- **Business rules:** Zero real business data or Meta tokens present; per-IP/session hourly AI limit (e.g., 15 calls/hr) and global daily cap (e.g., 200 calls/day) transition smoothly to `MockTemplateProvider`.
- **Acceptance criteria:** Two incognito browsers never see each other's created projects; exceeding AI cap returns graceful mock notice instead of 500 error; `Reset Demo` restores clean fixtures.
- **Error scenarios:** Tampered session cookie regenerates fresh session; exceeded rate limit triggers `429` or clearly labeled Mock fallback.
- **Dependencies:** `deps.py`, `rate_limit.py`, `demo_seed.py`, PostgreSQL.
- **Priority:** `P0 (Must Have for Public Version)`
- **Implementation status:** `[Proposed — Public Version]`

---

## 4. Non-Functional Requirements Summary

| ID | Category | Requirement | Target |
|---|---|---|---|
| **NFR-01** | Availability & Timeout | AI calls must enforce hard HTTP timeout (`10s`) and budget (`24s`) with automatic fallback. | Zero hung UI spinners |
| **NFR-02** | Security | Secret tokens encrypted at rest (`Fernet`); zero secrets in API responses, Git, or Docker images. | 100% pass on `SEC-*` checks |
| **NFR-03** | Persistence | All user projects, Brand Kits, and uploaded assets persist across cloud container restarts. | Neon Postgres + Cloudflare R2 |
| **NFR-04** | Memory Efficiency | Backend runs cleanly within 512MB RAM free-tier container (single Uvicorn worker, bounded batch images). | Peak RSS < 420MB |
| **NFR-05** | Responsive UX | Full functionality on `>= 1280px` 3-panel desktop, collapsible panels on `1024px`, and 3-pane mobile tabs. | Zero horizontal overflow |
