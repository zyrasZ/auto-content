# API_SPEC.md — REST API Specification

**Base Prefix:** `/api/v1`  
**Content-Type:** `application/json` (except `POST /variants/{id}/assets`, `POST /image-tools/process-batch`, `GET /variants/{id}/export`)  
**Standard Error Envelope:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable message",
    "fieldErrors": { "topic": "Chủ đề cần ít nhất 3 ký tự." }
  }
}
```

---

## 1. Health & Demo Session Endpoints

### `GET /api/v1/health` `[Existing — Implemented]`
- **Response `200`:** `{ "status": "ok", "database": "connected", "gemini_configured": true, "gemini_model": "gemini-2.5-flash-lite", "demo_mode": true }`

### `POST /api/v1/demo/reset` `[Proposed — Public Version]`
- **Purpose:** Wipes and re-seeds only the current guest `X-Demo-Session` workspace with clean fictional Brand Kits and showcase projects.
- **Response `200`:** `{ "ok": true, "projects_seeded": 2, "brand_kits_seeded": 2 }`

---

## 2. Brand Kits (`/api/v1/brand-kits`) `[Existing — Implemented]`

| Method | Path | Request / Query | Response | Rules |
|---|---|---|---|---|
| `GET` | `/brand-kits` | — | `BrandKitRead[]` | Ordered by `is_default DESC, updated_at DESC` |
| `POST` | `/brand-kits` | `BrandKitUpsertRequest` | `201 BrandKitRead` | Validates `shop_name >= 2`, `#RGB`/`#RRGGBB` hex colors; swaps existing default if `is_default=true` |
| `PUT` | `/brand-kits/{kit_id}` | `BrandKitUpsertRequest` | `200 BrandKitRead` | `404 BRAND_KIT_NOT_FOUND` if missing or wrong workspace |
| `DELETE` | `/brand-kits/{kit_id}` | — | `204 No Content` | Promotes newest remaining kit to `is_default=true` if deleted kit was default |

---

## 3. Projects, Briefs, Research & Ideas (`/api/v1/projects`) `[Existing — Implemented]`

| Method | Path | Payload / Query | Response | Key Errors |
|---|---|---|---|---|
| `GET` | `/projects` | `?q=&platform=&status=` | `ProjectListItemRead[]` | — |
| `POST` | `/projects` | `{ title, platforms[], brief? }` | `201 ProjectDetailRead` | `422` if `title < 2` chars |
| `POST` | `/projects/demo` | — | `201 ProjectDetailRead` | Seeds `[Demo] Cloud Computing là gì?` (and Luna Botanical showcase in Public Demo) |
| `GET` | `/projects/{id}` | — | `200 ProjectDetailRead` | `404 PROJECT_NOT_FOUND` |
| `PATCH` | `/projects/{id}` | `{ title?, status?, platforms?, published_notes? }` | `200 ProjectDetailRead` | `404 PROJECT_NOT_FOUND` |
| `DELETE` | `/projects/{id}` | — | `204 No Content` | `404 PROJECT_NOT_FOUND` |
| `PUT` | `/projects/{id}/brief` | `BriefUpsertRequest` | `200 BriefRead` | `422 VALIDATION_ERROR` (`topic >= 3`, `audience >= 3`, `http(s)` URLs, `5..180s` duration); normalizes TikTok `image_post -> carousel` |
| `POST` | `/projects/{id}/research` | — | `200 BriefRead` | `400 BRIEF_REQUIRED`, `429 RATE_LIMIT_EXCEEDED` |
| `POST` | `/projects/{id}/ideas` | — | `200 IdeaRead[]` | `400 BRIEF_REQUIRED`, `429` |
| `POST` | `/projects/{id}/ideas/{idea_id}/select` | — | `200 IdeaRead[]` | `404 IDEA_NOT_FOUND` |
| `POST` | `/projects/{id}/variants` | `{ idea_id?, formula, overwrite_existing }` | `200 VariantRead[]` | `400 BRIEF_REQUIRED`; skips existing variants when `overwrite_existing=false` |

---

## 4. Post Variants, Media, Review & Analytics (`/api/v1/variants`)

### Content & Revisions `[Existing — Implemented]`
- `GET /variants/{variant_id}` → `VariantRead`
- `PATCH /variants/{variant_id}`: Accepts partial `{ hook, context, body, cta, hashtags, keywords, cover_text, image_plan, video_plan, note }`. Validates `video_plan` timeline (`422 INVALID_TIMELINE`), auto-prepends `#` to hashtags, and records a `manual` `Revision`.
- `POST /variants/{variant_id}/rewrite`: `{ target: "hook|context|body|cta|hashtags", action: "3_hooks|shorten|expand|change_tone|custom", tone?, instruction? }` → `{ target, original_text, proposals[], is_mock, warning }`.
- `GET /variants/{variant_id}/revisions` → `RevisionRead[]`
- `POST /variants/{variant_id}/revisions/{revision_id}/restore` → `VariantRead` (`404 REVISION_NOT_FOUND`)

### Media & Assets
- `POST /variants/{variant_id}/media-plan` `[Existing — Implemented]`: `{ image_type, slide_count, duration_seconds }` → `VariantRead` (auto-upgrades TikTok `carousel` `image_type`, validates generated `video_plan` timeline).
- `POST /variants/{variant_id}/assets` `[Existing — R2 Storage Upgrade Proposed]`: `multipart/form-data` (`file`) → `201 AssetRead`. Rejects non-allowlisted MIME (`400 UNSUPPORTED_MEDIA_TYPE`), empty (`400 EMPTY_FILE`), >15MB image / >100MB video (`413 FILE_TOO_LARGE`), corrupt image (`400 INVALID_IMAGE`).
- `DELETE /variants/{variant_id}/assets/{asset_id}` → `204 No Content`.

### Review, Checklist, Export & Publish
- `GET /variants/{variant_id}/reviews` → `ReviewRead[]`
- `POST /variants/{variant_id}/review` → `ReviewRead` (7 server-weighted criteria totaling `100`, or `total_score: null` if missing `hook`/`body`).
- `PUT /variants/{variant_id}/checklist`: `{ checklist_state: Record<string, boolean> }` → `VariantRead`.
- `POST /variants/{variant_id}/status`: `{ status: "draft|ready|published_manual", published_notes? }` → `VariantRead` (`422 CHECKLIST_INCOMPLETE` if transitioning to `ready`/`published_manual` with incomplete checklist).
- `POST /variants/{variant_id}/publish-facebook`: `{ social_account_id?, page_id?, use_env_fallback }` → `FacebookPublishResponse` (`{ success, simulated?, page_id, page_name, post_id, permalink_url, published_mode, media_count, variant }`).
  - Rejects TikTok (`422 UNSUPPORTED_PUBLISH_PLATFORM`) and incomplete checklist (`422 CHECKLIST_INCOMPLETE`).
  - In `DEMO_MODE=true`, executes validation gates and returns a simulated success payload without external network calls.
- `GET /variants/{variant_id}/export?format=md|json`: Downloads UTF-8 file (`Content-Disposition: attachment`).

### Analytics `[Existing — Implemented]`
- `GET /variants/{variant_id}/metrics` → `MetricSnapshotWithAnalysisRead[]`
- `POST /variants/{variant_id}/metrics`: `MetricSnapshotCreateRequest` (all counts/floats nullable `>= 0`) → `201 MetricSnapshotWithAnalysisRead` (`computed` ratios + AI/rule hypotheses).
- `DELETE /variants/{variant_id}/metrics/{snapshot_id}` → `204 No Content`.

---

## 5. Facebook Integration (`/api/v1/facebook`)

| Method | Path | Private / Local Behavior `[Implemented]` | Public `DEMO_MODE=true` Behavior `[Proposed]` |
|---|---|---|---|
| `GET` | `/facebook/status` | Returns boolean env readiness + `graph_version` + DB pages (zero secrets) | Returns `has_app_credentials: false`, `has_env_token: false`, 1 simulated demo page |
| `GET` | `/facebook/pages` | Lists active `SocialAccount` rows for workspace | Returns simulated demo page list |
| `POST` | `/facebook/test-env` | Validates `.env` `FACEBOOK_ACCESS_TOKEN` against Graph API & syncs page(s) | `403 DEMO_FEATURE_RESTRICTED` |
| `POST` | `/facebook/pages/connect-token` | Validates & encrypts user-supplied `page_id` + `access_token` | `403 DEMO_FEATURE_RESTRICTED` |
| `DELETE` | `/facebook/pages/{id}` | Deletes saved `SocialAccount` | `403 DEMO_FEATURE_RESTRICTED` |
| `GET` | `/facebook/auth-url` & `/callback` | Meta OAuth flow exchanging code for long-lived tokens | `403 DEMO_FEATURE_RESTRICTED` |

---

## 6. Batch Media Studio (`/api/v1/image-tools`) `[Existing — Implemented]`

### `POST /api/v1/image-tools/process-batch`
- **Content-Type:** `multipart/form-data`
- **Form Fields:**
  - `files[]` (required, capped at `30` local / `10–15` recommended free-tier cloud)
  - `logo` (optional image)
  - `watermark_text`, `watermark_mode` (`corner|tiled`), `watermark_position`, `watermark_opacity` (`0.05..1.0`), `watermark_font_size_pct`, `watermark_color` (`#RRGGBB`), `watermark_angle`, `watermark_x_pct`, `watermark_y_pct`
  - `logo_position`, `logo_x_pct`, `logo_y_pct`, `logo_scale_pct` (`3..60`), `logo_opacity` (`0.05..1.0`)
  - `padding_pct`, `max_width` (`px`), `output_format` (`jpeg|webp|png|keep`), `quality` (`1..100`), `target_kb` (`0` = disabled), `return_zip` (`bool`)
- **Responses:**
  - `return_zip=true`: `application/zip` stream (`edited-images.zip`).
  - `return_zip=false`: `{ items: [{ original_filename, output_filename, original_bytes, output_bytes, original_width, original_height, output_width, output_height, mime_type, data_url }], count }`.
