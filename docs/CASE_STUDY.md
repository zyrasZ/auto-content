# CASE_STUDY.md — AutoContent Engineering & Product Case Study

> **Note on Accuracy:** Facts, architecture, business rules, and engineering solutions below are directly verified from the existing AutoContent codebase. Unverified personal motivations, career targets, and production outcomes are explicitly marked `[Needs Owner Confirmation]` and never fabricated.

---

## 1. Executive Snapshot
- **Product:** AutoContent — AI-Powered Social Media Studio (Facebook & TikTok)
- **Role Scope Demonstrated:** Product Engineering · Product Management · Business Analysis · Software Architecture · AI Engineering · UI/UX Design · Security & DevOps
- **Stack:** Next.js 15, React 19, TypeScript, Tailwind CSS · FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL/SQLite · Google Gemini (`google-genai`), Pillow, Cloudflare R2, Meta Graph API

---

## 2. Problem & Motivation

### Problem
Small business owners, beginner marketers, and solo creators struggle to produce consistent, accurate Facebook and TikTok campaigns using generic chat interfaces:
- Prompts lack brand voice, palette, and prohibited-claim guardrails.
- Generic LLMs fabricate product pricing, customer testimonials, or efficacy statistics when factual context is absent.
- One-size-fits-all captions ignore platform constraints (Facebook multi-image feeds vs. TikTok 9:16 vertical safe-zone obstructions).
- Copywriting, art-direction prompting, image watermarking/compression, quality checks, and analytics live across disconnected tools.

### Motivation
- **Observed Technical Context:** The existing application was built and actively evolved locally for real day-to-day social content operations, inspiring a clean, publicly accessible, maintainable flagship portfolio edition isolated from private business assets.
- `[Needs Owner Confirmation]` *Personal story/catalyst that initially sparked building AutoContent and target engineering/product role focus for this portfolio piece.*

---

## 3. Target Users
- **Marketing Beginners & Small Business Owners:** Require plain-language guidance, tooltips, brand defaults, and safety checklists without marketing jargon overload.
- **Experienced Content Creators & Social Managers:** Require collapsible workspace density, multi-formula generation, section-level AI diffs, version rollback, strict storyboard timelines, and ratio analytics.
- **Public Portfolio Evaluators (`Public Version`):** Require immediate hands-on exploration in an isolated guest sandbox with zero credential risk.

---

## 4. Solution Overview (10 Perspectives)

| Competency | Demonstrated Engineering & Product Execution |
|---|---|
| **Product Thinking** | Structured a messy creative problem into an explicit 6-stage pipeline (`Brief → Research & Ideas → Editor → Media & Preview → Review & Publish → Analytics`) rather than a generic chat box. |
| **Problem Solving** | Resolved local-vs-cloud Facebook image upload incompatibility via binary multipart Graph API uploads; bridged copywriting to external AI image tools via brand-aware Art-Direction Prompt generation + overlay fields. |
| **Product Ownership** | Enforced strict scope discipline (deferring Content Calendar/Campaigns cleanly, trimming unused legacy Celery workers from public scope) and designed a safe Public Guest Mode architecture. |
| **Business Analysis** | Codified domain invariants: TikTok `image_post -> carousel` normalization, server-validated 7-criterion `0–100` Rubrics (without viral prediction), independent 6-item checklist gates, and null-preserving analytics formulas. |
| **Full-Stack Engineering** | End-to-end Next.js 15 + FastAPI typed contract (`creator-types.ts` ↔ Pydantic v2 `creator.py`), SQLAlchemy 2.0 `JSONB`/`JSON` portability, Pillow batch image engine + HTML5 Canvas pointer drag-and-drop preview. |
| **AI Integration** | Vendor-agnostic `BaseAIProvider` with strict Pydantic JSON schemas, `ThinkingConfig`, model cascade within a 24s latency budget, Brand Kit context injection, anti-injection data framing, and deterministic `MockTemplateProvider` fallback. |
| **Spec-Driven Development** | Reverse-engineered the entire system into 15 modular specs with 12-attribute requirements (`REQ-01..REQ-11`), ERDs, API contracts, security threat models, and a 9-phase roadmap. |
| **UI/UX Design** | Designed a Vercel × Linear × Notion **three-panel collapsible studio** with keystroke-live platform previews, TikTok 9:16 safe-zone overlays, Basic/Advanced progressive disclosure, and mobile 3-tab adaptation. |
| **Security** | Identified and addressed local MVP auth bypass (`MVP_AUTO_WORKSPACE`), token encryption at rest (`Fernet`), `.dockerignore` hygiene, MIME/Pillow upload validation, path traversal checks, IP quota caps, and simulated public publishing. |
| **Deployment** | Architected a `$0/mo` free-tier production stack (**Vercel + Render + Neon PostgreSQL + Cloudflare R2**) with explicit 512MB RAM safeguards, Alembic migration fixes, verification steps, and instant rollback plans. |

---

## 5. Key Product & Technical Decisions + Trade-Offs

1. **Checklist Gate Independent of AI Score (`ADR-003`):** AI scores guide revisions; only human confirmation of facts, copyright, and safe zones unlocks publishing—preventing false confidence in probabilistic scores.
2. **Null Preservation Over Pretty Charts (`ADR-004`):** Analytics preserves `NULL` (`N/A`) for missing inputs and keeps `average_watch_pct` (`>100%` replay allowed) strictly distinct from `completion_rate_pct`, trading chart density for statistical truthfulness.
3. **Synchronous Pipeline Over Unused Celery/Redis (`ADR-005`):** Eliminating idle Redis/worker processes enables `$0/mo` cloud hosting with simpler debugging, trading asynchronous scheduled posting to Phase 9.
4. **Session-Isolated Guest Workspaces Over Public Login Wall (`ADR-008`):** Removes signup friction for recruiters while preventing cross-visitor data leakage and safeguarding real Meta tokens via simulated publishing.

---

## 6. Technical Challenges & Mitigations

- **Handling Incomplete User/AI Data:** Solved by `MockTemplateProvider` contextual fallbacks, explicit `[Giả định]` & `warnings[]` surfacing, and strict server validation on video timelines (`timeline.py`) and rubric scoring (`rubric.py`).
- **Ephemeral Free-Tier Container Storage:** Identified during readiness audit that container local `/media` uploads and SQLite reset on Render sleep/redeploy—solved in the public spec via Cloudflare R2 wiring and Neon PostgreSQL + Alembic migration completion.
- **Unbounded AI & Image RAM Risks on Public Traffic:** Mitigated via dual hourly/daily Gemini caps with graceful Mock fallback and batch count ceilings (`<= 10–15` files) for Pillow processing inside 512MB RAM limits.

---

## 7. Outcomes & Evidence

- **Verified Codebase Artifacts:** Complete working 6-step creator application, Brand Kit engine, 3-panel Studio UX, Facebook Graph API multipart publisher, HTML5 Canvas + Pillow Media Studio, and unit/integration test modules (`test_review_export_status.py`, `test_analytics.py`, `test_brand_kit.py`, `test_facebook_publish.py`, `test_e2e_and_image_tools.py`, etc.).
- `[Needs Owner Confirmation]` *Live local test pass metrics (command execution was unavailable in the documentation environment due to local shell PATH issue), real-world content production time saved, and post-deployment live metrics once Phase 7 completes.*

---

## 8. Future Improvements

- **Phase 9 Priorities:** Content Calendar scheduling grid, Multi-Post Campaign grouping, Shared R2 Media Asset Library, English/Vietnamese UI toggle for global recruiters, and optional Admin workspace authentication.
