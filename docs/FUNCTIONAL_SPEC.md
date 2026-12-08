# FUNCTIONAL_SPEC.md — Functional Specification

## 1. End-to-End Content Creation Workflow

The Studio (`/projects/[id]`) structures social media creation into six interconnected stages. Users move linearly (`Next →`) or jump directly between stages via the Left Navigation Panel or Header Stepper.

```mermaid
flowchart LR
    S1["1. Content Brief"] -->|Requires Saved Brief| S2["2. Research & Ideas"]
    S2 -->|Select Idea + Formula| S3["3. Content Editor"]
    S3 -->|Copy + Live Preview| S4["4. Media & Prompt"]
    S4 -->|Media + Safe Zones| S5["5. Review, Checklist & Publish"]
    S5 -->|Ready / Published| S6["6. Post-Publish Analytics"]
```

---

### Stage 1: Content Brief (`brief`)
- **Feature Dependencies:** Optional default `BrandKit` auto-fill (`REQ-02`).
- **Inputs:**
  - **Required (4 core fields):** `topic` (`>= 3 chars`), `audience` (`>= 3 chars`), `objective` (`awareness | education | engagement | trust | traffic | leads | sales | retention`), `platforms` (`>= 1` of `facebook | tiktok`) + per-platform `format_by_platform` (`image_post | carousel | short_video`).
  - **Optional (Progressive Disclosure):** `facts[]` (verified user facts, newline-delimited), `pain_point`, `insight`, `key_message`, `cta`, `keywords[]` (comma-delimited), `tone`, `target_duration_seconds` (`5..180`, default `30`), `source_urls[]`, `brand_voice`, `forbidden_claims`, `product`, `content_pillar`, `angle`, `offer`, `language` (default `"vi"`).
- **Business Logic & Validation Rules:**
  1. When creating a new Brief (not yet persisted), UI queries `GET /api/v1/brand-kits` and pre-populates `tone`, `brand_voice`, `forbidden_claims`, and `cta` from the default Brand Kit (`is_default=true`).
  2. Changing `objective` dynamically displays `OBJECTIVE_META[objective].kpiHint`.
  3. Server validator `ensure_platform_formats` deduplicates `platforms`, defaults Facebook → `image_post` and TikTok → `short_video`, and **normalizes TikTok `image_post` → `carousel`**.
  4. All non-empty `source_urls` must begin with `http://` or `https://`.
  5. Saving upserts the `1:1` `Brief` row and updates `Project.platforms`.
- **Outputs:** Saved `BriefRead`, autosave clock badge, optional advance to Stage 2.

---

### Stage 2: Audience Research & Content Ideas (`research_ideas`)
- **Preconditions & Dependency:** Saved `Brief` required (`_require_brief` raises `400 BRIEF_REQUIRED`).
- **Research Generation (`POST /projects/{id}/research`):**
  - Injects active `BrandKit` into AI provider and calls `generate_research(brief)`.
  - Stores JSON inside `Brief.research_summary`: `audienceSummary`, `painPoints[]`, `assumedInsights[]`, `contentOpportunities[]`, `isMock`, `fallbackReason`.
- **Idea Generation (`POST /projects/{id}/ideas`):**
  - Generates `3–5` distinct `Idea` records (`title`, `hook`, `angle`, `content_pillar`, `reason`, `assumptions[]`, `is_mock`).
  - **Preservation Invariant:** Re-generating ideas deletes only `is_selected=False` ideas. Any previously selected idea remains intact; if no idea is selected, the first new idea becomes `is_selected=True`.
- **Idea Selection (`POST /projects/{id}/ideas/{idea_id}/select`):**
  - Clears `is_selected` across project ideas and sets `is_selected=True` on the clicked `idea_id`.
- **Variant Initialization (`POST /projects/{id}/variants`):**
  - User picks formula (`aida`, `pas`, `bab`, `storytelling`, `free`).
  - Creates one `PostVariant` per platform in `Brief.platforms` with initial `Revision` v1. Existing variants are skipped unless `overwrite_existing=True` (in which case pre- and post-overwrite revisions are saved).

---

### Stage 3: Multi-Platform Content Editor & Revisions (`writing`)
- **Preconditions:** At least one generated `PostVariant`.
- **Inputs & Real-Time Behavior:**
  - *Primary fields:* `hook`, `body`, `cta`, `hashtags` (space-delimited; backend ensures `#` prefix).
  - *Advanced fields (Progressive Disclosure):* `context`, `cover_text`, `keywords` (comma-delimited).
  - Keystroke changes construct an in-memory draft `VariantRead` passed via `onDraftChange` to `<StudioRightPanel>` so Facebook/TikTok `<PlatformPreview>` updates instantaneously.
- **Section AI Rewrite & Diff Confirmation (`POST /variants/{id}/rewrite`):**
  - Targets: `hook | context | body | cta | hashtags`.
  - Actions: `3_hooks` (returns 3 distinct hooks), `shorten`, `expand`, `change_tone` (supplied `tone`), `custom`.
  - Opens blocking Diff Modal (`original_text` vs selectable `proposals[]`). Cancel/`Escape` leaves editor and DB unchanged; Apply updates state and calls `PATCH /variants/{id}` creating a new `Revision`.
- **Revision History (`GET /variants/{id}/revisions`, `POST .../restore`):**
  - Lists descending snapshots (`version_number`, `source`, `note`, `created_at`).
  - Restoring copies snapshot fields (`hook`, `context`, `body`, `cta`, `hashtags`, `keywords`, `cover_text`, `image_plan`, `video_plan`) back onto `PostVariant` and appends a new `source="restore"` revision.

---

### Stage 4: Media Plan, Prompt Builder & Asset Upload (`media`)
- **Format Branching:**
  1. **Image / Carousel (`format` in `"image_post" | "carousel"`):**
     - `image_type`: `single | carousel | infographic | meme | quote | before_after` + `slide_count` (`1..10`). If `variant.format == "carousel"` and `image_type == "single"`, server upgrades `image_type` to `"carousel"`.
     - Editable `ImagePlan`: `headline`, `supportingText` (2–3 product intro bullets), `cta`, plus advanced `keyVisual`, `layout`, `colors`, `typography`, `altText`, `slides[]`.
     - **Client Image Prompt Builder:** Combines active `BrandKit` (or fallback design preset), `ImagePlan`/`VideoPlan` fields, and user toggle (`Có chữ giới thiệu SP trên ảnh` vs `Ảnh nền sạch — tự chèn chữ sau`) into a formatted Vietnamese prompt ready for external image models alongside real product photos.
  2. **Short Video (`format == "short_video"`):**
     - Target `duration_seconds` (`10..180`).
     - Editable `VideoPlan`: `title`, `duration`, `scenes[]` (`start`, `end`, `purpose`, `narration`, `visual`, `overlay`, `audio`).
     - **Timeline Validation Rules (`timeline.py` & client validator):**
       - `duration > 0`, `len(scenes) >= 1`
       - `scene.end > scene.start`
       - `scenes[0].start == 0`
       - `abs(scenes[i].start - scenes[i-1].end) <= 1e-6` (no overlaps, no gaps)
       - `abs(scenes[-1].end - duration) <= 1e-6`
       - Failure blocks save with `422 INVALID_TIMELINE`.
- **Real Asset Upload (`POST /variants/{id}/assets`):**
  - Accepts `JPEG/PNG/WebP` (`<= 15MB`) or `MP4/WebM/MOV` (`<= 100MB`). Images decoded with Pillow (`EXIF transpose`) to capture `width` & `height` and reject malformed files (`400 INVALID_IMAGE`).
  - Uploaded assets immediately render inside `<PlatformPreview>` (replacing simulated placeholders).

---

### Stage 5: Quality Review, Checklist Gate, Export & Publish (`review`)
1. **Quality Rubric (`POST /variants/{id}/review`):**
   - 7 weighted criteria totaling `100`: `audience_objective` (20), `hook_honesty` (20), `value_clarity` (20), `platform_format` (15), `cta` (10), `keywords_hashtags` (5), `readability_media` (10).
   - Server clamps each criterion score to `[0, max_score]` and calculates `total_score`. If `hook` or `body` is empty, `total_score` is `None`.
   - Missing hashtags do **not** incur score penalties. Automatic warnings surface when `Brief.facts` is empty or no media plan exists.
2. **Pre-Publish Verification Checklist (`PUT /variants/{id}/checklist`):**
   - 6 independent booleans: `facts_verified`, `copyright_cleared`, `sensitive_checked`, `links_cta_checked`, `subtitles_safezone`, `preview_checked`.
   - Blocks `ready`, `published_manual`, and `publish-facebook` with `422 CHECKLIST_INCOMPLETE` until all 6 are `true`.
3. **Export (`GET /variants/{id}/export?format=md|json`):**
   - Streams UTF-8 `.md` (structured Markdown with tables for video storyboards) or `.json` (`exportedAt`, `project`, `brief`, `variant`).
4. **Publishing (`POST /variants/{id}/status` & `POST /variants/{id}/publish-facebook`):**
   - **Manual Confirmation:** Marks `ready` or `published_manual` (`Project.published_manual_at`, `published_notes`).
   - **Facebook Auto-Publish (Private Mode) / Simulated Publish (Public Demo Mode):**
     - Requires `variant.platform == "facebook"` and 6/6 checklist.
     - In Private Mode: sends binary multipart upload to Graph API (`videos`, `photos`, `attached_media` feed, or text `feed`) and stores Page Name + Post ID in `published_notes`.
     - In Public `DEMO_MODE=true`: validates checklist & platform identically, skips Graph API network call, transitions status cleanly, and returns `{ simulated: true, post_id: "demo_...", page_name: "Luna Botanical (Demo Fanpage)" }`.

---

### Stage 6: Post-Publish Analytics (`analytics`)
- **Inputs:** `reach`, `impressions`, `views`, `likes`, `comments`, `shares`, `saves`, `completed_views`, `clicks`, `conversions`, `average_watch_seconds`, `duration_seconds`, `notes`.
- **Business Rules (`analytics.py`):**
  - Empty strings submit `null` (never coerced to `0`). Negative numbers invalid (`>= 0`).
  - `engagement = sum(non-null {likes, comments, shares, saves})` or `None` if all 4 are `None`. Tracks `missing_engagement_components`.
  - `_pct(num, den)`: returns `None` (`N/A`) when `num is None or den is None or den <= 0`; else `round((num / den) * 100, 2)`.
  - `average_watch_pct = _pct(average_watch_seconds, duration_seconds)` (allows `> 100%` for looped replays).
  - `completion_rate_pct = _pct(completed_views, views)` (distinct denominator and meaning from `average_watch_pct`).
  - Deterministic rules + AI provider emit `[Giả thuyết]` improvement hypotheses.

---

## 2. State Transitions

```mermaid
stateDiagram-v2
    [*] --> draft: Create Project / Generate Variants
    draft --> ready: Checklist 6/6 + Mark Ready
    draft --> published_manual: Checklist 6/6 + Manual Confirm OR FB Publish
    ready --> published_manual: Checklist 6/6 + Manual Confirm OR FB Publish
```

---

## 3. Standalone Tools

- **Brand Guidelines (`/brand-kit`):** Create/edit/delete Brand Kits with 60/30/10 hex validator, single-default invariant, starter templates, and live Brand Card preview.
- **Media Studio (`/image-tools`):** Client HTML5 Canvas drag-and-drop preview + `POST /api/v1/image-tools/process-batch` Pillow pipeline (corner/tiled watermark, custom `%` coordinates, logo overlay, resize `max_width`, `quality` or iterative `target_kb` compression, JSON preview or `edited-images.zip`).

---

## 4. Domain Error Codes & Handling Matrix

| Code | HTTP | Handling Strategy |
|---|---|---|
| `BRIEF_REQUIRED` | `400` | Prompt user to save Step 1 Content Brief first. |
| `UNSUPPORTED_MEDIA_TYPE` / `INVALID_IMAGE` / `EMPTY_FILE` | `400` | Show inline alert listing valid MIME types (`JPEG/PNG/WebP`, `MP4/WebM/MOV`). |
| `FILE_TOO_LARGE` | `413` | Display exact MB ceiling (`15MB` images / `100MB` video). |
| `INVALID_TIMELINE` | `422` | Show exact failing scene index & timestamp gap/overlap inline. |
| `CHECKLIST_INCOMPLETE` | `422` | Highlight remaining unchecked items (`Còn thiếu N mục`). |
| `UNSUPPORTED_PUBLISH_PLATFORM` | `422` | Explain TikTok variants must be exported manually; FB publish applies to Facebook variants only. |
| `VALIDATION_ERROR` | `422` | Render `fieldErrors` inline beneath respective inputs. |
| `RATE_LIMIT_EXCEEDED` | `429` | In Demo Mode, notify quota limit and degrade smoothly to `MockTemplateProvider` where supported. |
| `DEMO_FEATURE_RESTRICTED` | `403` | Explain live Meta OAuth/Token endpoints are disabled in Public Demo Mode. |
