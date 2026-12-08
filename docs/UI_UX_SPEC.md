# UI_UX_SPEC.md — UI/UX Design Specification

## 1. Visual Design Philosophy

AutoContent combines:
- **Vercel Visual Clarity:** High-contrast monochrome surfaces (`#FAFAFA` light / `#09090B` dark), crisp `1px` hairline borders (`#E4E4E7` / `#27272A`), generous whitespace, and a single restrained blue accent (`#2563EB` / `#3B82F6`).
- **Linear Workflow Efficiency:** Compact `56px` toolbars, tiny colored status dots (`amber-500`, `blue-500`, `emerald-500`), `tabular-nums` alignment on counts/timestamps/KPIs, and collapsible navigation rails.
- **Notion Content Editing:** Centered `max-w-3xl` editorial canvas with collapsible side panels and clean progressive disclosure so both beginners and experienced creators work comfortably.

---

## 2. Page Structure & Navigation

```mermaid
flowchart TD
    Home["/ (Server Redirect)"] --> Projects["/projects (Marketing Workspace)"]
    Rail["AppShell Collapsible Rail"] --> Projects
    Rail --> BrandKit["/brand-kit (Brand Guidelines)"]
    Rail --> ImageTools["/image-tools (Media Studio)"]
    Projects --> Studio["/projects/[id] (3-Panel Creator Studio)"]
    Studio -.->|Edit Brand| BrandKit
    Studio -.->|Watermark & Compress| ImageTools
```

### App Shell (`AppShell.tsx`)
- **Desktop Sidebar Rail:** `232px` expanded, `64px` collapsed (persisted in `localStorage`: `autocontent_rail_collapsed`).
- **Navigation Links:**
  1. `Marketing Workspace` (`/projects`) — active for `/projects` and `/projects/*`.
  2. `Brand Guidelines` (`/brand-kit`).
  3. `Media Studio` (`/image-tools`).
- **Theme Switcher:** Light / Dark toggle (`document.documentElement.classList.toggle("dark")`, persisted in `localStorage`: `autocontent_theme`, default `dark`).
- **Responsive Viewport Mode:**
  - `/projects`, `/brand-kit`, `/image-tools`: scrollable centered layout (`max-w-6xl mx-auto p-4 md:p-8`).
  - `/projects/[id]`: edge-to-edge studio viewport (`p-0 flex flex-col h-screen md:overflow-hidden`) allowing independent scrolling per panel.
- **Public Mode Top Strip (`Proposed`):** Slim `Recruiter / Public Demo Mode` banner with 1-click **`Tạo bài mẫu 6 bước`** and **`Reset Demo`** buttons + subtle AI quota status pill (`AI Gemini Live` / `Template/Mock`).

---

## 3. Design System Tokens

### 3.1 Color Palette
| Semantic Role | Light Mode | Dark Mode |
|---|---|---|
| Canvas Background (`--studio-bg`) | `#FAFAFA` | `#09090B` |
| Elevated Surface (`--studio-surface`) | `#FFFFFF` | `#111114` |
| Muted Control Track (`--studio-surface-muted`) | `#F4F4F5` | `#18181B` |
| Primary Border (`--studio-border`) | `#E4E4E7` | `#27272A` |
| Subtle Divider (`--studio-border-subtle`) | `#F4F4F5` | `#1F1F23` |
| Primary Ink (`--studio-ink`) | `#09090B` | `#FAFAFA` |
| Muted Ink (`--studio-ink-muted`) | `#71717A` | `#A1A1AA` |
| Interactive Accent (`--studio-accent`) | `#2563EB` | `#3B82F6` |

### 3.2 Typography
- **Primary UI & Content Font:** `Be Vietnam Pro` loaded via `next/font/google` (fallback: `Inter`, `-apple-system`, `Segoe UI`, sans-serif) for crisp Vietnamese stacked diacritics.
- **Monospace Font:** `JetBrains Mono` (`font-mono`, `tabular-nums`) for Hex colors, timestamps, version badges, and analytics numbers.
- **Type Scale:**
  - Page H1: `text-2xl font-semibold tracking-[-0.025em]`
  - Card / Panel Title: `text-sm font-semibold tracking-[-0.015em]`
  - Uppercase Micro Section Header: `text-[10px] font-semibold uppercase tracking-wider text-zinc-400`
  - Body / Inputs: `text-sm` (`14px`) with `leading-relaxed` (`1.625`) inside editors.

---

## 4. Core Component & Screen Specifications

### 4.1 Marketing Workspace (`/projects`)
- **Command Header:** Page title + subtitle + `Brand Guidelines` & `Mở bài mẫu` quick actions.
- **4-Metric Pipeline Bar:** Unified `1px`-bordered grid showing real-time counts (`Tổng dự án`, `Đang soạn thảo`, `Sẵn sàng đăng`, `Đã đăng thủ công`).
- **Quick-Create Bar:** Borderless topic input + segmented `Facebook` / `TikTok` toggles + `Tạo & mở Studio` primary CTA.
- **Project List:** Channel tabs (`Tất cả`, `Facebook`, `TikTok`), keyword search, status filter, and interactive rows with status dot, `[Mẫu]` pill (`is_demo`), channels, timestamp, `Mở Studio →`, and Delete button with confirmation prompt.

### 4.2 Three-Panel Creator Studio (`/projects/[id]`)

```text
+-------------------------------------------------------------------------------+
| Top Bar (56px): [◧] <- Workspace / Project Title [Status] | [FB|TT] | [◨ AI]  |
+------------------+-------------------------------------+----------------------+
| LEFT PANEL       | CENTER PANEL                        | RIGHT PANEL          |
| (264–276px)      | (flex-1, max-w-3xl centered)        | (340–376px)          |
|                  |                                     |                      |
| 1. Content Brief | Step-specific Workspace:            | Tabs:                |
| 2. Ý tưởng       | - BriefForm (4 req + collapsible)   | [Live Preview]       |
| 3. Soạn nội dung | - ResearchIdeasStep (cards + CTA)   | [AI & Tối ưu]        |
| 4. Media & Prompt| - VariantWorkspace (Notion canvas)  |                      |
| 5. Kiểm tra/Xuất | - MediaPlanPanel (overlay/scenes)   | Renders:             |
| 6. Analytics     | - ReviewChecklistPanel (6 checks)   | - PlatformPreview    |
|                  | - AnalyticsPanel (null-safe form)   | - AI Strategy        |
| [Cơ bản|Nâng cao]|                                     | - Brand Guardrails   |
| Brief Snapshot   |                                     | - Rubric Score       |
| Active Brand Kit |                                     | - AI Hypotheses      |
+------------------+-------------------------------------+----------------------+
```

- **Panel Collapse Persistence:** `studio_left_panel_open` & `studio_right_panel_open` in `localStorage`. Collapsing Left Panel displays horizontal `WizardStepper` in header center.
- **Progressive Disclosure (`Cơ bản` vs `Nâng cao`):** Synced across `BriefForm`, `VariantWorkspace`, `MediaPlanPanel`, and `AnalyticsPanel` so beginners aren't overwhelmed while experienced creators can reveal all fields globally with 1 click.

### 4.3 Live Platform Preview (`PlatformPreview.tsx`)
- Always preceded by an explicit simulation disclaimer banner (`Preview mô phỏng — Chỉ mang tính tham khảo bố cục`).
- **Facebook Card:** Avatar badge, page name, multi-paragraph caption + blue hashtags, `4:5` Image Plan preview card (`headline`, `supportingText`, slide prompt/keyVisual) OR uploaded image carousel with Prev/Next arrows.
- **TikTok / 9:16 Reels Frame:** Dark `aspect-[9/16]` mockup (`max-w-[300px]`), renders real `<video controls>` or uploaded image slider or cover text + Scene 1 visual, bottom overlay (`@channel`, hook + hashtags, audio track), `--` right icon counters (no fabricated metrics), and toggleable **UI Safe Zone overlays** highlighting right-hand action icons and bottom caption overlap regions.

### 4.4 Brand Guidelines Studio (`/brand-kit`)
- Top starter preset strip (fictional industry presets in Public version).
- Left 7-column form grouped into: *1. Định vị & Giọng văn*, *2. Hệ thống Màu sắc (60/30/10) & Typography*, and collapsible *3. Quy tắc hình ảnh, Logo & Guardrails*.
- Right 5-column sticky **Brand Identity Card (Live)** visualizing `bg_color` / `text_color` / `accent_color` 60-30-10 proportion bar + live typography preview + Saved Kits switcher.

### 4.5 Media Studio (`/image-tools`)
- Interactive HTML5 Canvas preview supporting **pointer drag-and-drop** (`setPointerCapture`) on both Logo and Text Watermark overlays with dashed hover bounds.
- Preset controls saved to `localStorage` (`autocontent_image_tools_preset_v1`).
- Batch output panel displays original vs compressed byte size, % reduction, dimensions, individual downloads, and `Tải tất cả (.zip)`.

---

## 5. Responsive Behavior & UI States

| Breakpoint | Layout |
|---|---|
| `>= 1280px` (`xl`) | Expanded/collapsible App Rail + simultaneous 3-Panel Studio |
| `1024px–1279px` (`lg`) | 3-Panel Studio visible; rail can collapse to 64px for extra room |
| `< 1024px` (`md`/`sm`) | Top horizontal navigation + 3-pane Studio tab bar (`1. Quy trình` \| `2. Soạn thảo` \| `3. Preview & AI`) |

### Loading, Empty, Success & Error Patterns
- **Loading:** Non-blocking button verbs (`Đang phân tích...`, `Đang viết bài...`, `Đang lưu...`) + centered load labels (`Đang khởi tạo Creator Studio...`) + cold-start backend wake-up indicator when `/health` is warming up.
- **Empty:** Dashed-border instructional cards containing 1 direct action CTA (`Mở bài mẫu tham khảo`, `Gợi ý 3–5 ý tưởng`).
- **Success:** Soft emerald confirmation banners + temporary button icon swap (`Check` icon `"Đã copy"` for 1.8s) + clickable external/demo link card after publish.
- **Error:** Accessible `role="alert"` soft rose banners showing backend `error.message`, paired with inline per-field validation text beneath invalid inputs.
- **Modals:** AI Rewrite Diff Modal (`role="dialog"`, `aria-modal="true"`) supports `Escape` dismissal without altering saved state.
