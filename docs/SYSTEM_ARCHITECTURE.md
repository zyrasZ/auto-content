# SYSTEM_ARCHITECTURE.md — System Architecture

## 1. High-Level Architecture

The Public Portfolio version adopts a **lean, stateless cloud-native monolith API + Edge-proxied Next.js frontend**, removing unused legacy Celery/Redis/Fal/TTS services to maximize reliability and maintain `$0/month` free-tier compatibility.

```mermaid
flowchart TB
    subgraph Client ["Client Layer (Browser)"]
        UI["Next.js App Router UI + HTML5 Canvas"]
    end

    subgraph Edge ["Frontend Hosting (Vercel Hobby)"]
        Next["Next.js 15 Server & Static Assets"]
    end

    subgraph Compute ["Backend Hosting (Render Docker Web Service)"]
        API["FastAPI + Uvicorn (Single Process)"]
        AI["AI Orchestrator (Gemini + Mock Fallback)"]
        Media["Pillow Batch Image Processor"]
        Pub["Publish Adapter (Simulated in Demo / Meta Graph in Private)"]
    end

    subgraph Data ["Managed Persistence (Free Tier)"]
        PG[("Neon PostgreSQL 16")]
        R2[("Cloudflare R2 Object Storage")]
    end

    subgraph External ["External APIs"]
        Gemini["Google Gemini API"]
        Meta["Meta Graph API (Optional Private Mode)"]
    end

    UI -->|HTTPS| Next
    Next -->|Proxy /api/v1/*| API
    API --> AI
    API --> Media
    API --> Pub
    API -->|SQLAlchemy + SSL| PG
    API -->|boto3 S3| R2
    Media -->|Save/Read Assets| R2
    AI -->|google-genai| Gemini
    Pub -.->|Disabled in DEMO_MODE| Meta
```

---

## 2. Frontend Architecture (`frontend/src`)

- **Routing & Shell:**
  - `app/layout.tsx`: Root document with `Be Vietnam Pro` + `JetBrains Mono` (`next/font/google`), dark/light hydration guard, and `<AppShell>`.
  - `components/layout/AppShell.tsx`: Persistent collapsible navigation rail (`/projects`, `/brand-kit`, `/image-tools`) + theme toggle; switches main container between centered `max-w-6xl` (dashboard/settings) and edge-to-edge viewport (`h-screen overflow-hidden`) for `/projects/[id]`.
- **State Management Pattern:** Local React component state + typed fetch client (`lib/creator-api.ts`) + `localStorage` UI preferences (`autocontent_theme`, `autocontent_rail_collapsed`, `studio_left_panel_open`, `studio_right_panel_open`, `autocontent_image_tools_preset_v1`, `creator_shop_design_preset_v1`). No Redux/Zustand overhead required.
- **Three-Panel Studio Coordination (`app/projects/[id]/page.tsx`):**
  - Acts as the coordinator holding `project`, `brandKit`, `activeStep`, `activeVariantId`, `draftVariant` (live unsaved keystroke state), `latestReview`, `latestSnapshot`, `leftOpen`, `rightOpen`, and `isAdvancedMode`.
  - Streams `draftVariant` into `<StudioRightPanel>` so `<PlatformPreview>` renders keystroke-level updates in real time without network chatter.

---

## 3. Backend Architecture (`backend/app`)

- **Layered FastAPI Design:**
  1. **Transport / API (`api/v1/`):** Thin HTTP routers enforcing `TenantContext` (`deps.py`), Pydantic v2 DTO validation (`schemas/creator.py`), and domain error serialization (`CreatorAPIError` → `{ error: { code, message, fieldErrors } }`).
  2. **Domain Services (`services/`):**
     - `ai/provider.py`: Vendor-agnostic `BaseAIProvider`, `GeminiAIProvider`, `MockTemplateProvider`.
     - `creator/`: Pure domain modules — `analytics.py` (null-safe KPI engine), `rubric.py` (server-side 7-criterion normalizer & 6-item checklist constants), `timeline.py` (strict continuous video scene validator), `revisions.py` (snapshot builder), `exporter.py` (UTF-8 Markdown/JSON formatters), `brand_context.py` (default Brand Kit context loader), `demo_seed.py` (fictional showcase generator).
     - `media/image_processor.py` + `api/v1/image_tools.py`: Pillow image transforms & ZIP streaming.
     - `storage/r2_storage.py`: S3-compatible R2 uploader (`boto3`) with local disk fallback for dev.
     - `facebook/publisher.py`: Meta Graph API client + Demo simulation bypass when `DEMO_MODE=true`.
  3. **Persistence (`models/`, `core/database.py`):** SQLAlchemy 2.0 declarative models with `JSONType` (`JSONB` on Postgres, `JSON` on SQLite) and `TenantMixin`.

---

## 4. Guest Workspace Isolation & Request Lifecycle (`Public Mode`)

```mermaid
sequenceDiagram
    participant U as Visitor Browser
    participant FE as Next.js Frontend
    participant Dep as FastAPI deps.py
    participant RL as Quota & Rate Limiter
    participant DB as Neon Postgres

    U->>FE: Open /projects
    FE->>Dep: GET /api/v1/projects (with X-Demo-Session or Cookie)
    alt First Visit (No Valid Session)
        Dep->>DB: Create ephemeral User + Workspace (plan_tier="recruiter_demo")
        Dep->>DB: Seed Fictional Brand Kits + Showcase Projects
    end
    Dep-->>FE: TenantContext(workspace_id)
    FE-->>U: Render Isolated Workspace

    U->>FE: Click "Generate Ideas"
    FE->>RL: POST /api/v1/projects/{id}/ideas
    RL->>RL: Check IP/Session hourly cap & global daily cap
    alt Within Quota & Key Present
        RL->>GeminiAIProvider: Call Gemini with JSON schema
    else Quota Exceeded or Key Unavailable
        RL->>MockTemplateProvider: Return clearly labeled Mock output
    end
    RL-->>FE: Return Ideas JSON
```

---

## 5. Existing Technical Limitations & Refactoring Plan for Public Rebuild

| Observed Limitation in Original Codebase | Impact if Left Unchanged | Required Fix in Public Spec |
|---|---|---|
| `MVP_AUTO_WORKSPACE=true` maps all callers to one shared `DEFAULT_WORKSPACE_ID`. | All public visitors see, edit, and delete each other's drafts + share real business data. | Implement session-isolated `recruiter_demo` workspaces in `deps.py` (`REQ-11`). |
| `0001_initial_schema.py` omits the 9 Social Post Creator tables; relies on `create_all` in `main.py`. | Alembic migrations fail or drift on production PostgreSQL. | Add `0002_creator_tables.py` migration and disable `AUTO_CREATE_TABLES` in prod. |
| `upload_variant_asset` saves files only to container `/media` disk; `R2StorageService` only wired to legacy workers. | Uploaded media disappears on every Render restart/sleep. | Wire `R2StorageService` into `variants.py` and read from R2/URL when needed. |
| Unused legacy `workers/`, `content_posts`, `brand_voices`, `publish_logs`, `fal_service`, `tts_service`, `telegram_bot`. | Bloats Docker build, confuses reviewers, adds unused dependency surface (`celery`, `redis`, `mutagen`). | Exclude unused legacy worker/TTS/Fal modules from the clean public build (`ADR-005`). |
| Missing `.dockerignore` in root and `backend/`. | `COPY . .` risks copying `.env`, `.venv`, or `.db` files into container images. | Enforce strict `.dockerignore` in both `backend/` and `frontend/`. |
| In-memory `SlidingWindowRateLimiter` only protects AI routes by `workspace_id`, not IP or batch image processing. | Attackers can spawn unlimited guest sessions or OOM the 512MB container via `/image-tools`. | Key demo AI quota by client IP + global counter; cap batch image uploads (`<= 10–15` files / memory budget). |
| `facebook.py` OAuth `state` uses unsigned path string. | Vulnerable to OAuth login CSRF if OAuth is enabled in private mode. | Sign/verify HMAC `state` token using `JWT_SECRET_KEY`; disable real OAuth routes completely in `DEMO_MODE=true`. |
