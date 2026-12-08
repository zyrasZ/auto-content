# PRODUCT_VISION.md — AutoContent Product Vision

## 1. Product Positioning

- **Product Name:** AutoContent
- **Product Category:** AI-Powered Social Media Studio
- **Positioning Statement:** For content creators, social media managers, marketing beginners, and small business owners who struggle to turn raw product knowledge into consistent, platform-native Facebook and TikTok campaigns, **AutoContent** is a guided AI Social Media Studio that enforces brand voice, factual grounding, visual preparation, pre-publish verification, and honest performance feedback inside a unified three-panel workspace.

---

## 2. Core Problem Statement

### Observed Market & Operational Pain Points
1. **Unstructured "Blank-Page" Prompting:** Beginners treat LLMs as one-shot caption writers, producing generic marketing fluff misaligned with channel norms (Facebook feed posts vs. 9:16 TikTok scripts).
2. **Brand Drift Across Channels:** Tone, pronouns, visual palette, typography, and disallowed claims ("100% effective", invented discounts) slip whenever guidelines live in static PDFs outside the writing workflow.
3. **Fabrication Risk ("AI Hallucinations"):** Without explicit separation of verified user facts and AI assumptions, generated social copy invents product metrics, reviews, pricing, or unverified claims—creating legal and platform-policy risk for real shops.
4. **Disconnected Media & Quality Workflows:** Creators switch between separate tools for caption writing, art-direction image prompting, logo/watermark image compression, mobile safe-zone checking, and post-publish metric tracking.
5. **Misleading Vanity Analytics:** Naive tools replace missing platform metrics with `0`, average Facebook and TikTok metrics together, or conflate average watch percentage (`>100%` on replays) with video completion rate.

---

## 3. Product Principles (Verified in Existing Codebase)

1. **Workflow Over Magic Prompts:** Replace single-box generation with 6 structured, inspectable stages (`Brief → Research & Ideas → Multi-Platform Draft → Media & Preview → Quality Review & Publish → Analytics`).
2. **Truthfulness & Explicit Uncertainty:** Separate user-supplied `facts` from AI `[Giả định]` assumptions; expose `warnings[]` visibly; keep internal quality rubrics distinct from viral prediction.
3. **Human-in-the-Loop Quality Gate:** AI review scores (`0–100`) inform quality, while a 6-item human verification checklist independently gates publishing readiness.
4. **Progressive Disclosure for Two Skill Tiers:** Keep core workflows simple for beginners (`Cơ bản` mode hides optional metadata and technical fields) while unlocking deep controls (`Nâng cao` mode, section diff rewrites, revision history, storyboards, full KPI breakdown) for experienced creators.
5. **Graceful Degradation:** Network timeouts, missing keys, or quota limits never break the user journey—deterministic template fallback (`MockTemplateProvider`) keeps every step operational while labeling mock outputs honestly.

---

## 4. Target Audience & Value Proposition

| User Group | Key Need | AutoContent Value |
|---|---|---|
| **Marketing Beginners & Small Business Owners** | Turn basic product info into ready-to-post content without memorizing marketing frameworks. | Plain-language forms, built-in term tooltips, automatic Brand Kit voice/color application, batch logo watermarking, checklist safety net. |
| **Content Creators & Social Media Managers** | Produce Facebook + TikTok adaptations rapidly while preserving editorial control. | Collapsible 3-panel studio, live platform mockups updating per keystroke, section-level AI Diff rewrites, version rollback, contiguous video storyboard editor. |
| **Public Portfolio Evaluators** *(Public Version)* | Evaluate full-stack product thinking, AI architecture, UI polish, and security rigor firsthand. | Instant guest workspace isolation, real AI under safe quotas, simulated social publishing, complete Media Studio. |

---

## 5. Existing vs. Public Portfolio Evolution

- **Preserved Core:** 100% of the active local application's workflow, validation invariants, Brand Kit engine, 3-panel Studio UX, Live Platform Previews, Pillow Media Studio, Rubric/Checklist logic, and Null-Safe Analytics engine.
- **Public-Readiness Upgrades (`Proposed`):**
  - Replace single-tenant auto-workspace bypass with **Session-Isolated Guest Workspaces** + fictional onboarding brands (*Luna Botanical*, *Aura Roastery*).
  - Introduce **`DEMO_MODE` Safe Publishing Simulator** so Meta Graph API code paths remain testable architecturally without exposing real tokens or posting to live Pages.
  - Wire **Cloudflare R2** + **Neon PostgreSQL** + **Alembic `0002` migration** for stateless cloud persistence.
  - Retire unused legacy Celery/Redis/Fal/TTS scaffolds from the public codebase to minimize operational surface area.

---

## 6. Unverified Motivations Requiring Owner Confirmation

- `[Needs Owner Confirmation]` Primary career goal for the flagship portfolio version (e.g., targeting Senior Full-Stack Engineer, AI Product Engineer, or Product Manager roles) to tailor emphasis in `CASE_STUDY.md`.
- `[Needs Owner Confirmation]` Preferred onboarding language for the public portfolio version: keep Vietnamese UI (with optional bilingual English toggle) or provide English UI localization for international recruiters.
- `[Needs Owner Confirmation]` Whether a private Admin login gate should coexist on the public deployment for personal use, or keep the public deployment 100% dedicated to portfolio showcase.
