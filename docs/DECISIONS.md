# DECISIONS.md — Architecture & Product Decision Records

All decisions below document **verified choices observed in the original codebase** alongside **proposed decisions for the public portfolio version** (clearly marked `[Proposed]`).

---

## ADR-001: Three-Panel Collapsible Studio Over Multi-Page Forms
- **Status:** Accepted (`[Existing — Implemented]`)
- **Context:** Social content creation spans configuration (Brief, Brand Kit), focused writing, and visual validation (Facebook/TikTok previews). Linear multi-page forms hid context and preview while forcing constant tab-switching.
- **Decision:** Implement a collapsible 3-panel Studio (`/projects/[id]`): Left Configuration Rail, Center Notion-style Canvas, Right Live Preview & AI Inspector, syncing live unsaved keystrokes to `PlatformPreview`.
- **Trade-offs:** More complex client state synchronization (`activeVariantId`, `draftVariant`, `mobilePane`) in `projects/[id]/page.tsx`, balanced by keeping sub-components modular and responsive via 3 mobile tabs.

## ADR-002: Progressive Disclosure (`Cơ bản` vs `Nâng cao`)
- **Status:** Accepted (`[Existing — Implemented]`)
- **Context:** Both marketing beginners and experienced creators use the same workflow; exposing all Brief, Media technical, and Analytics fields upfront overwhelmed beginners.
- **Decision:** Add a workspace-level `Cơ bản` / `Nâng cao` switch in `StudioLeftPanel` controlling collapsible drawers across Steps 1, 3, 4, and 6 while keeping required inputs minimal (4 fields in Brief).
- **Trade-offs:** Minor extra state prop plumbing across step components; preserves one unified codebase instead of maintaining separate "simple" and "pro" apps.

## ADR-003: Independent Human Checklist Gate Separate from Rubric Score
- **Status:** Accepted (`[Existing — Implemented]`)
- **Context:** AI structural rubrics can return conservative scores, `None` when incomplete, or Mock estimates—yet cannot verify real-world copyright clearance or price/claim accuracy.
- **Decision:** Gate `ready`, `published_manual`, and `publish-facebook` strictly on 6 independent manual checkboxes (`DEFAULT_CHECKLIST_ITEMS` in `rubric.py`), never on AI `total_score`.
- **Trade-offs:** Adds 6 quick clicks before publishing, preventing silent false confidence in AI scores.

## ADR-004: Null-Preserving, Denominator-Explicit Analytics Engine
- **Status:** Accepted (`[Existing — Implemented]`)
- **Context:** Different platforms expose different metrics (e.g., `reach` vs `views` vs `impressions`), and missing fields are often wrongly stored as `0`.
- **Decision:** Preserve SQL `NULL` for omitted inputs (`analytics.py`), return `None` (`N/A`) on zero/missing denominators, forbid cross-platform averaging, allow `average_watch_pct > 100%` for replays, and separate it strictly from `completion_rate_pct`.
- **Trade-offs:** UI displays `N/A` tiles when inputs are sparse rather than flattering full charts, prioritizing analytical honesty.

## ADR-005: Lean Synchronous FastAPI Over Legacy Celery/Redis Workers
- **Status:** Accepted (`[Existing — Active Routes]`) / Extended (`[Proposed — Public Cleanup]`)
- **Context:** Earlier scaffolding included Celery, Redis, Fal.ai, and TTS workers (`workers/`), none of which are invoked by the active 6-step Creator Studio routes.
- **Decision:** Run all Creator APIs synchronously inside FastAPI with tight timeouts (`10s` HTTP / `24s` total AI budget) and exclude unused Celery/Redis/TTS/Fal modules from the clean public rebuild.
- **Trade-offs:** Eliminates Redis and worker hosting costs (`$0` free tier compatibility) and shrinks container build time; if scheduled background posting (`Phase 9`) is added later, an async queue or cron trigger will be introduced deliberately.

## ADR-006: `BaseAIProvider` Abstraction + Automatic `MockTemplateProvider` Fallback
- **Status:** Accepted (`[Existing — Implemented]`)
- **Context:** External LLM APIs face cold timeouts, rate limits (`429`), key expiration, or demo quota caps.
- **Decision:** Decouple all 8 AI operations behind `BaseAIProvider` returning `(Schema, is_mock)` and fail fast on `401`/`403` or budget >24s into deterministic template synthesis (`MockTemplateProvider`), labeled visibly in UI.
- **Trade-offs:** Requires maintaining fallback template generators alongside Gemini prompts, guaranteeing zero broken user flows or crashes in demos/offline tests.

## ADR-007: Binary Multipart Uploads for Local Meta Publishing Compatibility
- **Status:** Accepted (`[Existing — Implemented]`)
- **Context:** Meta Graph API cannot fetch media from `http://localhost:8000/media/...` URLs during local usage.
- **Decision:** `publisher.py` reads local/downloaded asset bytes and uploads via `multipart/form-data` (`files={"source": ...}`) directly to `/{page_id}/photos` or `/{page_id}/videos`, plus supports both User and Page Access Tokens cleanly.
- **Trade-offs:** Holds uploaded bytes transiently during request execution; requires fetching/streaming from R2 when deployed on stateless cloud instances.

## ADR-008: Session-Isolated Guest Workspaces & Simulated Publish in Public Mode
- **Status:** Proposed (`[Proposed — Public Version]`)
- **Context:** Original `MVP_AUTO_WORKSPACE=true` maps every visitor to one shared workspace and allows fallback publishing using `.env` Meta credentials.
- **Decision:** In public `DEMO_MODE=true`, assign each browser an isolated `recruiter_demo` workspace via `X-Demo-Session` / `HttpOnly` cookie, seed fictional brands/projects, cap Gemini usage per IP/session + day, and run `/publish-facebook` strictly in simulated mode without Meta credentials.
- **Trade-offs:** Requires ephemeral workspace cleanup (`>24h`) and quota counters, eliminating cross-visitor interference and security exposure.

## ADR-009: Cloudflare R2 + Neon PostgreSQL for `$0` Cloud Persistence
- **Status:** Proposed (`[Proposed — Public Version]`)
- **Context:** Original `variants.py` writes assets to local disk and dev `.env` uses SQLite—both wiped on Render Free restarts.
- **Decision:** Wire `R2StorageService` into `upload_variant_asset` and migrate persistence to Neon PostgreSQL with clean Alembic migrations (`AUTO_CREATE_TABLES=false`).
- **Trade-offs:** Adds external R2 credentials to configure once; avoids Render `$7+/mo` persistent disk charges.

## ADR-010: Defer Content Calendar, Campaigns, and Central Media Library to Phase 9
- **Status:** Accepted (`[Verified Scope Boundary]`)
- **Context:** Original application implements individual projects, Brand Kits, and project-scoped assets; calendar grids, multi-post campaigns, and global asset libraries do not yet exist in backend models.
- **Decision:** Document these as explicit Phase 9 roadmap expansions rather than inventing unverified backend behavior during reverse-engineering.
- **Trade-offs:** Keeps Phase 1–7 public reconstruction faithful, focused, and achievable without scope creep.

## ADR-011: Direct CORS API Calls + Signed `X-Demo-Session` + 25 MB Public Video Cap
- **Status:** Accepted (`[Public Build Hardening]`)
- **Context:** Proxying large uploads (`>4.5 MB`) through Vercel Hobby rewrites fails with `413`, and buffering `100 MB` video uploads in FastAPI risks OOM on Render's 512 MB RAM container.
- **Decision:** Route browser requests directly to `NEXT_PUBLIC_API_URL` (strictly CORS-locked to `FRONTEND_URL`) using a server-signed `X-Demo-Session` token (stored in `localStorage` + `HttpOnly` cookie), and cap `MAX_VIDEO_UPLOAD_MB=25` + `DEMO_IMAGE_BATCH_MAX_FILES=10` in public mode.
- **Trade-offs:** Avoids Vercel proxy limits and Render OOM crashes while remaining zero-login and session-isolated.

## ADR-012: PostgreSQL-Backed Global Daily AI Quota Counter (`ai_daily_usage`)
- **Status:** Accepted (`[Public Build Hardening]`)
- **Context:** Render Free sleeps after 15 minutes of inactivity, wiping in-memory daily counters.
- **Decision:** Persist UTC-day Gemini usage in `ai_daily_usage` alongside the per-IP hourly sliding window (`15/hr`), falling back seamlessly to `MockTemplateProvider` once `DEMO_GLOBAL_DAILY_AI_LIMIT` (`200/day`) is reached.
- **Trade-offs:** Adds one lightweight table in `0001_autocontent_schema.py` while guaranteeing hard daily cost control across container restarts.

## ADR-013: Throttled Opportunistic Guest TTL & R2 Prefix Cleanup
- **Status:** Accepted (`[Public Build Hardening]`)
- **Context:** Render Free Tier does not provide native scheduled cron jobs to delete expired `>24h` `recruiter_demo` workspaces.
- **Decision:** Trigger throttled cleanup (max once/hour via FastAPI `BackgroundTasks`) on guest session creation, and delete corresponding R2 object prefixes (`creator/{project_id}/`) on TTL expiry, `DELETE /projects/{id}`, `DELETE /variants/{id}/assets/{asset_id}`, and `POST /demo/reset`.
- **Trade-offs:** Avoids paid background worker processes while keeping Neon (0.5 GB) and R2 (10 GB) free tiers clean.

## ADR-014: Light-Mode Dual-Rail Cobalt & Soft-Card Visual Redesign
- **Status:** Accepted (`[Product Owner UI Direction]`)
- **Context:** Product Owner requested updating the visual design language to match a Light-Mode dual-rail indigo/cobalt sidebar (`#3B4C9E` + `#5D70E3`), soft slate canvas (`#EEF2F8`), pure white rounded (`16–20px`) cards, and data-driven dashboard widgets.
- **Decision:** Default `autocontent_theme` to `light` (preserving Dark Mode toggle), redesign `AppShell` with the dual-rail Cobalt sidebar + flush rounded active pill tab, restructure `/projects` with a Welcome Hero + Pipeline Bar Chart + Radial Channel/Readiness Rings + 6-Step Workflow Timeline driven strictly by live backend API data, and apply adaptive Light/Dark contrast across all 6 Studio steps, Brand Kit, and Media Studio.
- **Trade-offs:** Shifts away from the monochrome dark-first palette in `UI_UX_SPEC.md` §3 while preserving 100% of AutoContent's domain workflows, responsive 3-panel Studio, and accessibility.
