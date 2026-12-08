# AutoContent — Public Portfolio Edition (Spec-Driven Development Package)

> **Product Name:** AutoContent  
> **Category:** AI-Powered Social Media Studio  
> **Target Audience:** Content creators, social media managers, marketing beginners, small business owners  
> **Purpose of Package:** Self-contained reverse-engineered engineering specification for building a clean, maintainable, publicly deployable flagship portfolio version of AutoContent in a new repository—strictly isolated from private business operations, credentials, and data.

---

## 1. Executive Summary

**AutoContent** is a full-stack AI-powered marketing workspace that transforms ad-hoc social media prompting into a **structured, six-step production workflow** for **Facebook** and **TikTok**.

Built around a **three-panel collapsible SaaS studio** (Configuration Rail · Distraction-Free Editor · Live Platform Preview & AI Inspector), the platform combines persistent **Brand Guidelines**, schema-enforced **Gemini AI generation** with automatic deterministic **Mock fallback**, **server-validated quality rubrics**, **continuous short-video timeline validation**, **HTML5 Canvas + Pillow batch image watermarking**, **null-preserving analytics**, and **Meta Graph API Fanpage publishing** (safely simulated in Public Guest Mode).

---

## 2. How the Original Application Maps to the Public Version

| Dimension | Original Local Application (`Read-Only Reference`) | Public Portfolio Specification (`Target Build`) |
|---|---|---|
| **Tenancy & Access** | Single-user local mode (`MVP_AUTO_WORKSPACE=true` shared default workspace) | Session-isolated Guest Workspaces (`X-Demo-Session` / `HttpOnly` cookie) + optional private Admin authentication |
| **Seeded Data** | Real business Brand Kit & local SQLite projects | Fictional sample Brand Kits (*Luna Botanical*, *Aura Roastery*) + complete 6-step sample projects |
| **AI Generation** | Uncapped personal Gemini key with `MockTemplateProvider` fallback | Real Gemini API with strict per-session/IP & daily global caps + clearly badged `Template/Mock` fallback |
| **Social Publishing** | Live Meta Graph API upload (`text`, `single_photo`, `multi_photo`, `video`) | Same validation & payload pipeline running in **Simulated Publish Mode** (zero Meta secrets) |
| **Persistence & Media** | Local SQLite + container `/media` disk | PostgreSQL (Neon) with complete Alembic migrations + Cloudflare R2 object storage |
| **Legacy Scaffold** | Unused Celery/Redis/Fal.ai/TTS worker tables (`workers/`) | Removed in public rebuild for lean, maintainable SaaS architecture |

---

## 3. Technology Stack Overview

- **Frontend:** Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS 3, `lucide-react`, `next/font/google` (`Be Vietnam Pro` + `JetBrains Mono`)
- **Backend:** FastAPI, Uvicorn, Pydantic v2 (`pydantic-settings`), SQLAlchemy 2.0, Alembic
- **Database:** PostgreSQL 16 (production / Neon) & SQLite (local test/dev)
- **AI Engine:** `google-genai` SDK behind vendor-agnostic `BaseAIProvider` (`GeminiAIProvider` + `MockTemplateProvider`)
- **Media Engine:** HTML5 Canvas (client interactive drag-and-drop preview) + Pillow (server EXIF orient, resize, watermark, target-KB compression, ZIP stream) + Cloudflare R2 (`boto3`)
- **External Publishing (Architecture Ready / Simulated in Public Mode):** Meta Graph API via `httpx` + Fernet (`cryptography`) token encryption at rest

---

## 4. Package Contents

| File | Focus Area |
|---|---|
| [README.md](./README.md) | Package index, positioning, original-to-public mapping, and navigation |
| [docs/PRODUCT_VISION.md](./docs/PRODUCT_VISION.md) | Problem domain, positioning, core principles, success criteria, and open product confirmations |
| [docs/PRD.md](./docs/PRD.md) | Personas, product scope, non-functional requirements, and all 12-attribute Functional Requirements (`REQ-*`) |
| [docs/FUNCTIONAL_SPEC.md](./docs/FUNCTIONAL_SPEC.md) | End-to-end 6-step workflow, Brand Kit rules, Media Studio logic, state transitions, and error handling |
| [docs/UI_UX_SPEC.md](./docs/UI_UX_SPEC.md) | Page inventory, Vercel × Linear × Notion design system, 3-panel layout, progressive disclosure, responsive rules |
| [docs/SYSTEM_ARCHITECTURE.md](./docs/SYSTEM_ARCHITECTURE.md) | High-level system architecture, module layout, guest isolation flow, and legacy debt cleanup plan |
| [docs/DATABASE_DESIGN.md](./docs/DATABASE_DESIGN.md) | Complete ERD, table/column definitions, indexing, migration strategy (`0001` + `0002`), and TTL cleanup |
| [docs/API_SPEC.md](./docs/API_SPEC.md) | Full REST API specification, payloads, error codes, and Demo/Admin mode behavior |
| [docs/AI_INTEGRATION.md](./docs/AI_INTEGRATION.md) | `BaseAIProvider` pattern, Gemini config, sanitized prompt architecture, strict JSON schemas, quota & fallback |
| [docs/SECURITY.md](./docs/SECURITY.md) | Threat model, secret hygiene, guest workspace isolation, upload/traversal hardening, rate limiting |
| [docs/TEST_PLAN.md](./docs/TEST_PLAN.md) | Unit, integration, E2E, security, and UI test matrices mapped to requirements |
| [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) | Vercel + Render + Neon + Cloudflare R2 production runbook, verification, and rollback |
| [docs/ROADMAP.md](./docs/ROADMAP.md) | 9-phase implementation plan with dependencies, deliverables, acceptance criteria, and exit gates |
| [docs/DECISIONS.md](./docs/DECISIONS.md) | Architecture Decision Records (`ADR-001` to `ADR-013`) verified from codebase + public build hardenings |
| [docs/CASE_STUDY.md](./docs/CASE_STUDY.md) | Engineering & Product portfolio case study structured across 10 core competencies |

---

## 5. Local Quick Start & Verification

### 5.1 Initialize Git & Environment
```bash
git init
cp .env.example backend/.env
```

### 5.2 Backend (FastAPI + Alembic + Pytest)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
pytest -v
uvicorn app.main:app --reload --port 8000
```

### 5.3 Frontend (Next.js 15 + TypeScript + Tailwind)
```bash
cd frontend
npm install
npm run typecheck
npm run lint
npm run build
npm run dev
```

Open `http://localhost:3000` — the app automatically initializes an isolated guest workspace seeded with fictional Brand Kits (*Luna Botanical*, *Aura Roastery*) and complete 6-step showcase projects, operating cleanly with `MockTemplateProvider` even when `GEMINI_API_KEY` is blank.
