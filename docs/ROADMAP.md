# ROADMAP.md — Phased Implementation Roadmap

Each phase defines concrete **Dependencies**, **Deliverables**, **Acceptance Criteria**, and **Completion Conditions** so another AI agent or engineer can build and verify the public AutoContent product incrementally in a brand-new directory.

---

## Phase 1: Project Foundation & Architecture
- **Dependencies:** None (fresh repository).
- **Deliverables:**
  - Clean monorepo layout (`backend/`, `frontend/`, `.gitignore`, `.dockerignore`, `.env.example`).
  - FastAPI core (`config.py`, `database.py` with `JSONType`, `errors.py`, `security.py`), SQLAlchemy 2.0 models (`users`, `workspaces`, `brand_kits`, `social_accounts`, `projects`, `briefs`, `ideas`, `post_variants`, `revisions`, `assets`, `reviews`, `metric_snapshots` — excluding unused legacy `workers/`).
  - Clean Alembic initial migration `0001_autocontent_schema.py` creating all 12 active tables + indexes.
  - Next.js 15 + Tailwind CSS + `next/font/google` (`Be Vietnam Pro`, `JetBrains Mono`) + `AppShell` rail + Light/Dark design tokens + `/api/v1/health`.
- **Acceptance Criteria:** `alembic upgrade head` builds clean schema on SQLite and PostgreSQL; `/api/v1/health` returns `200`; `npm run build` compiles with zero TypeScript errors.
- **Completion Condition:** Skeleton FE + BE boot cleanly via Docker and local dev scripts.

## Phase 2: Core Product Functionality
- **Dependencies:** Phase 1.
- **Deliverables:**
  - CRUD endpoints & UI for `/brand-kit` (Hex validation, default kit single-active invariant, live 60/30/10 Brand Card).
  - CRUD & filters for `/projects` (Marketing Workspace pipeline counts, quick-create bar).
  - 6-step backend endpoints & pure domain logic (`analytics.py`, `rubric.py`, `timeline.py`, `revisions.py`, `exporter.py`).
  - Media Studio `/image-tools` (HTML5 Canvas draggable overlay + Pillow batch resize/watermark/ZIP).
- **Acceptance Criteria:** All core business rules pass unit tests (`timeline.py` continuity, `rubric.py` 7-criterion server calculation, 6-item checklist gate, UTF-8 `.md`/`.json` export, null-preserving `analytics.py`, Pillow batch output).
- **Completion Condition:** Full 6-step product runs end-to-end deterministically using `MockTemplateProvider`.

## Phase 3: AI Integration
- **Dependencies:** Phase 2.
- **Deliverables:**
  - `BaseAIProvider` abstraction + `GeminiAIProvider` (`google-genai` SDK, 10s HTTP timeout, 24s call budget, JSON schema enforcement + fence-strip fallback, model cascade) + `MockTemplateProvider`.
  - Sanitized system instructions + `BRAND_GUIDELINES_CONTEXT` injection across all 8 operations (`research`, `ideas`, `generate_variant`, `rewrite_section`, `image_plan`, `video_plan`, `review`, `analyze_metrics`).
- **Acceptance Criteria:** Valid `GEMINI_API_KEY` generates schema-valid JSON responses; invalid key, timeout (`>24s`), or `429`/`503` seamlessly triggers `MockTemplateProvider` with `is_mock=True` badge and zero UI crash.
- **Completion Condition:** All 8 AI endpoints pass both mocked unit tests and manual live Gemini smoke tests.

## Phase 4: Public Demo & Guest Workspace
- **Dependencies:** Phase 2, Phase 3.
- **Deliverables:**
  - Signed `HttpOnly` cookie / `X-Demo-Session` guest workspace isolation in `deps.py` (`plan_tier="recruiter_demo"`).
  - Fictional sample Brand Kits (*Luna Botanical*, *Aura Roastery*) + 2 complete 6-step showcase projects seeded automatically on new session (`demo_seed.py`).
  - `POST /api/v1/demo/reset` + stale (`>24h`) guest workspace cleanup job.
  - Per-IP/session hourly (`15/hr`) and global daily (`200/day`) Gemini quota guard + `DEMO_FORCE_MOCK` kill-switch.
  - Safe Simulated Facebook Publishing (`DEMO_MODE=true` disables `/facebook/auth-url`, `/test-env`, `/connect-token` with `403` and returns simulated publish result on `/publish-facebook`).
- **Acceptance Criteria:** Two concurrent incognito browsers stay 100% isolated; `Reset Demo` restores clean seed state; hitting quota cap degrades cleanly to `MockTemplateProvider`; zero outbound calls to `graph.facebook.com`.
- **Completion Condition:** Public demo safety suite (`test_demo_mode.py`) passes 100%.

## Phase 5: UI/UX Improvements
- **Dependencies:** Phase 3, Phase 4.
- **Deliverables:**
  - Vercel × Linear × Notion **Three-Panel Creator Studio** (`/projects/[id]`) with persistent collapsible Left & Right panels (`localStorage`) and header stepper fallback when Left is collapsed.
  - Global `Cơ bản` / `Nâng cao` progressive disclosure toggle across all 6 steps.
  - Keystroke-level live streaming from `VariantWorkspace` & `MediaPlanPanel` to Right Panel `PlatformPreview` (Facebook feed card & TikTok 9:16 frame with toggleable safe-zone overlays).
  - Public Demo top bar (`Recruiter Demo Mode`, `Tạo bài mẫu 6 bước`, `Reset Demo`, AI status pill) + cold-start backend wake-up toast.
- **Acceptance Criteria:** Responsive audit passes cleanly across `1440px`, `1024px`, and `390px` (3-pane mobile switcher); `Escape` closes Diff Modal; all loading/empty/success/error states match `UI_UX_SPEC.md`.
- **Completion Condition:** Zero horizontal overflow and verified keyboard accessibility.

## Phase 6: Security & Testing
- **Dependencies:** Phase 4, Phase 5.
- **Deliverables:**
  - Cloudflare R2 storage integration inside `POST /variants/{id}/assets` (with MIME/size/Pillow checks and traversal rejection).
  - Free-tier RAM caps on `/image-tools/process-batch` (`<= 10–15` files, explicit buffer cleanup) + per-IP rate limiting.
  - Strict CORS origin locking, zero-secret verification on `/health` and `/facebook/status`, `.dockerignore` verification.
  - Full automated suite (`pytest`, `tsc --noEmit`, `eslint`, `next build`, Playwright E2E).
- **Acceptance Criteria:** All `SEC-01..SEC-06` and `E2E-01..E2E-04` checks pass with zero secret leakage across repo history, Docker images, and API responses.
- **Completion Condition:** Release Gate checklist in `TEST_PLAN.md` passes 100%.

## Phase 7: Production Deployment
- **Dependencies:** Phase 6.
- **Deliverables:**
  - Provisioned **Neon PostgreSQL**, **Cloudflare R2**, **Render Web Service** (FastAPI Docker + `alembic upgrade head`), and **Vercel** (Next.js 15).
  - Configured environment variables and budget alerts (`$5/mo` Gemini alert).
- **Acceptance Criteria:** Post-deploy cloud smoke checklist succeeds (`/health` `200`, R2 uploads persist across Render restart, isolated incognito sessions, simulated publish, batch ZIP export).
- **Completion Condition:** Stable public HTTPS URL verified along with tested rollback procedures.

## Phase 8: Portfolio Documentation
- **Dependencies:** Phase 7.
- **Deliverables:**
  - Polished repository `README.md` with architecture diagram, live demo link, screenshots/walkthrough GIFs, quick-start guide, and verified metrics from the live build.
  - Finalized `CASE_STUDY.md` and `DECISIONS.md` incorporating owner-confirmed motivations & live benchmarks.
- **Acceptance Criteria:** Zero broken links, zero secrets/private business references, clear instructions for technical evaluators.
- **Completion Condition:** Portfolio link ready for resumes and applications.

## Phase 9: Future Product Improvements *(Post-Launch Backlog)*
- **Dependencies:** Owner approval & Phase 7 stability.
- **Candidate Deliverables:**
  - **Content Calendar:** Weekly/monthly scheduling grid across variants (`target_publish_at` field + calendar view).
  - **Multi-Post Campaign Grouping:** `Campaign` parent entity grouping related projects with shared launch goals.
  - **Central Media Asset Library:** Cross-project reusable asset gallery backed by Cloudflare R2.
  - **Multi-Language UI Toggle (`VI` / `EN`)** for international hiring teams.
  - **Authenticated Personal Workspace Mode:** Optional private Admin login alongside Public Demo Mode.
- **Completion Condition:** Each expansion enters Spec-Driven review (`PRD` + schema migration) prior to implementation.
