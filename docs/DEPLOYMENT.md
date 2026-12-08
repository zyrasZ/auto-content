# DEPLOYMENT.md — Cloud Deployment & Operations Runbook

## 1. Free-Tier Production Topology

| Service | Provider | Tier | Purpose |
|---|---|---|---|
| **Frontend** | Vercel | Hobby (`$0/mo`) | Hosts Next.js 15 App Router, static assets, and API proxy rewrites |
| **Backend API** | Render | Web Service Free (`$0/mo`, 512MB RAM) | Runs FastAPI Docker image (`backend/Dockerfile`) |
| **Database** | Neon | Free (`$0/mo`, 0.5GB) | Serverless PostgreSQL 16 with TLS (`?sslmode=require`) |
| **Object Storage** | Cloudflare R2 | Free (`$0/mo`, 10GB, $0 egress) | Persistent media storage for Step 4 asset uploads |

*(Paid upgrade trigger: Render Starter `$7/mo` removes 15-minute idle sleep/cold starts and improves stability.)*

---

## 2. Pre-Deployment Preparation

1. **Ensure Clean Public Repository:** Copy/build **only** sanitized public code into the new repository (zero `.env`, zero `.db`, zero private Brand Kits, zero legacy `workers/`).
2. **Add `.dockerignore` (Root & `backend/`):** Ignore `.env*`, `.venv/`, `__pycache__/`, `*.db`, `storage/`, `node_modules/`, `.next/`, `.git/`.
3. **Database Migrations Ready:** Verify `alembic upgrade head` creates all 12 active tables cleanly from an empty PostgreSQL database.
4. **Cloudflare R2 Bucket Setup:**
   - Create bucket `autocontent-public-media`.
   - Enable public bucket domain → configure `R2_PUBLIC_BASE_URL`.
   - Set Bucket CORS allowing `GET`, `HEAD` from `https://<your-vercel-domain>`.
   - Issue scoped Object Read/Write R2 API key.

---

## 3. Environment Configuration

### Backend (Render Environment Variables)
| Variable | Value / Format | Notes |
|---|---|---|
| `APP_ENV` | `production` | Enables prod behavior |
| `DEMO_MODE` | `true` | Enables isolated guest workspaces + simulated FB publish |
| `MVP_AUTO_WORKSPACE` | `false` | Disables legacy shared single-tenant bypass |
| `AUTO_CREATE_TABLES` | `false` | Delegates schema solely to Alembic |
| `API_BASE_URL` | `https://<render-app>.onrender.com` | Backend HTTPS URL |
| `FRONTEND_URL` | `https://<vercel-app>.vercel.app` | Exact Vercel origin for CORS (no trailing `/`) |
| `DATABASE_URL` | `postgresql+psycopg2://...sslmode=require` | Neon connection string |
| `TOKEN_ENCRYPTION_KEY` | `<new-44-char-fernet-key>` | Fresh prod Fernet key |
| `JWT_SECRET_KEY` | `<new-64-char-random-secret>` | Fresh prod signing secret |
| `GEMINI_API_KEY` | `<dedicated-demo-gemini-key>` | Scoped key with Google Cloud `$5/mo` billing alert |
| `GEMINI_MODEL` | `gemini-2.5-flash-lite` | Verified active public Gemini Flash model |
| `DEMO_SESSION_HOURLY_AI_LIMIT` | `15` | Per-session/IP hourly real AI cap |
| `DEMO_GLOBAL_DAILY_AI_LIMIT` | `200` | Global daily real AI cap |
| `DEMO_FORCE_MOCK` | `false` | Emergency toggle (`true` skips external AI calls) |
| `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`, `R2_PUBLIC_BASE_URL` | Cloudflare R2 values | Persistent asset storage |

*(Omit all `FACEBOOK_APP_ID`, `FACEBOOK_APP_SECRET`, `FACEBOOK_ACCESS_TOKEN`, `FACEBOOK_PAGE_ID` from public deployment.)*

### Frontend (Vercel Environment Variables)
- `BACKEND_INTERNAL_URL=https://<render-app>.onrender.com`
- `NEXT_PUBLIC_API_URL=https://<render-app>.onrender.com`

---

## 4. Deployment Execution Steps

1. **Neon:** Provision Postgres 16 database and test `alembic upgrade head` against `DATABASE_URL`.
2. **Render:** Create Docker Web Service (`Root Directory: backend`, `Health Check Path: /api/v1/health`, Start Command: `sh -c "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"`). Wait for `200 OK` on `/api/v1/health`.
3. **Vercel:** Import repo (`Root Directory: frontend`, Install Command: `npm install --legacy-peer-deps`, Build Command: `npm run build`). Deploy Production.
4. **CORS Sync:** Confirm `FRONTEND_URL` on Render exactly matches final Vercel domain.

---

## 5. Post-Deploy Verification & Rollback

### Verification Checklist
1. `GET https://<render-app>.onrender.com/api/v1/health` returns `200` with `database: "connected"` and `gemini_configured: true`.
2. Open Vercel domain in two separate incognito sessions → verify independent isolated guest workspaces and pre-seeded fictional Brand Kits (*Luna Botanical*, *Aura Roastery*).
3. Complete 6-step flow including real AI generation (or Mock fallback), R2 image upload, checklist gate, `.md` export, and Simulated FB Publish.
4. Restart Render service → verify Postgres projects & R2 images persist cleanly.
5. Run `/image-tools` batch resize & ZIP download with 3 sample images → verify zero OOM/502 errors.

### Rollback Procedures
- **Frontend Regression:** Vercel Dashboard → **Deployments** → **Instant Rollback** to previous production build (`~5s`).
- **Backend Regression:** Render Dashboard → **Events / Deploys** → **Rollback / Redeploy previous commit**.
- **Migration Failure:** Run `alembic downgrade -1` against Neon before rolling back Backend code.
- **AI Abuse / Key Compromise:** Set `DEMO_FORCE_MOCK=true` on Render immediately, then revoke/rotate `GEMINI_API_KEY` and `R2_*` / `JWT_SECRET_KEY`.
