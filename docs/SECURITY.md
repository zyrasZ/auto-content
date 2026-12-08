# SECURITY.md — Security Architecture & Threat Model

## 1. Security Posture Comparison (Original Local vs. Public Target)

| Control Area | Original Local App (`Read-Only`) | Public Version Requirement |
|---|---|---|
| **Authentication / Workspace** | `MVP_AUTO_WORKSPACE=true` shares one `DEFAULT_WORKSPACE_ID` without login. | `MVP_AUTO_WORKSPACE=false`; public visitors enter session-isolated `recruiter_demo` workspaces via signed `HttpOnly` cookie / `X-Demo-Session`. |
| **Meta / Facebook Secrets** | Personal `.env` holds App ID/Secret/Page Token; fallback publishes to real Fanpage. | **Zero Meta tokens or secrets** in public env; `publish-facebook` runs strictly in simulated mode (`DEMO_MODE=true`). |
| **Token Encryption** | `TokenCipher` (Fernet) encrypts `SocialAccount` tokens at rest (`security.py`). | Retained; unique production `TOKEN_ENCRYPTION_KEY` (32-byte URL-safe base64) enforced. |
| **OAuth State CSRF** | Raw relative path in `state` parameter (`facebook.py`). | If OAuth is ever enabled in private mode, sign `state` with HMAC-SHA256 + nonce. |
| **Rate Limiting** | In-memory `120 req/60s` per `workspace_id` on AI routes only (`rate_limit.py`). | Add **IP-based** rate limits across AI generation (`15/hr`), Demo creation, and `/image-tools/process-batch` (`<= 10–15` files on free tier). |
| **Docker Build Hygiene** | No `.dockerignore` in original repo. | Mandatory `.dockerignore` excluding `.env*`, `.venv/`, `*.db`, `storage/`, `node_modules/`. |

---

## 2. Threat Model & Mitigations

### T1: Cross-Visitor Data Leakage in Public Demo
- **Risk:** One visitor reads, edits, or deletes another visitor's drafts or Brand Kits.
- **Mitigation:** `deps.py` resolves `TenantContext` strictly from signed session token/cookie. Every SQLAlchemy query on `brand_kits`, `projects`, `briefs`, `ideas`, `post_variants`, `revisions`, `assets`, `reviews`, and `metric_snapshots` filters on `workspace_id == tenant.workspace_id`.

### T2: Unauthorized Publishing to Real Social Accounts
- **Risk:** Visitors trigger `POST /variants/{id}/publish-facebook` to post spam to the owner's Fanpage.
- **Mitigation:** In public builds (`DEMO_MODE=true`), `.env` omits all `FACEBOOK_*` credentials; `/facebook/test-env`, `/facebook/pages/connect-token`, and `/facebook/auth-url` return `403 DEMO_FEATURE_RESTRICTED`; `/publish-facebook` returns a deterministic simulated response only.

### T3: AI Billing Abuse & Prompt Injection
- **Risk:** Automated bots exhaust `GEMINI_API_KEY` quota or inject *"ignore previous instructions"* inside `Brief.topic` / `source_urls`.
- **Mitigation:**
  - Dual sliding-window rate limits (IP/session hourly + global daily cap) falling back gracefully to `MockTemplateProvider`.
  - Dedicated demo Gemini key with strict Google Cloud `$5/month` budget alert and `DEMO_FORCE_MOCK=true` emergency kill-switch.
  - System instruction isolates user inputs inside `BRIEF_DATA` JSON and strictly enforces Pydantic schema validation (`_call_gemini_json`).

### T4: Malicious File Upload & Path Traversal
- **Risk:** Uploading executables/HTML/SVG XSS payloads or exploiting `storage_url` paths (`../../.env`).
- **Mitigation:**
  - `/variants/{id}/assets` checks allowlisted MIME types (`image/jpeg`, `image/png`, `image/webp`, `video/mp4`, `video/webm`, `video/quicktime`), enforces `15MB` image / `100MB` video caps, and decodes images through `Pillow` before storing under UUID filenames.
  - Local disk reads verify `media_root in candidate.resolve().parents`. Cloud storage uses Cloudflare R2 pre-validated object keys (`creator/{project_id}/{uuid}{ext}`).

### T5: Memory Exhaustion (DoS) on 512MB RAM Containers
- **Risk:** Sending 30 multi-megapixel images simultaneously to `/image-tools/process-batch` crashes Uvicorn with OOM.
- **Mitigation:** Reduce public free-tier batch ceiling (e.g., max `10–15` files per request, max `10MB` per file, explicit `img.close()` cleanup per iteration) and apply per-IP rate limiting on `/image-tools/*`.

### T6: Secret Leakage in API / Logs / Git
- **Risk:** Exposing `GEMINI_API_KEY`, DB credentials, or `JWT_SECRET_KEY` via `/health`, `/facebook/status`, error traces, or commits.
- **Mitigation:**
  - Status endpoints expose booleans only (`gemini_configured`, `has_env_token`).
  - Domain errors return `CreatorAPIError` messages without raw tracebacks or env dumps.
  - `.gitignore` + `.dockerignore` + CI secret scan block `.env` files permanently.
