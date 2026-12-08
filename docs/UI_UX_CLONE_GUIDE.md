# AutoContent — UI/UX Clone & Migration README

Tài liệu này tổng hợp đầy đủ **Design System, Layout, Components, GSAP Animations, Real-Time State Sync** và danh sách file cần copy/chỉnh sửa để áp dụng giao diện **Light-Mode Dual-Rail Cobalt + GSAP** hiện tại sang bản **AutoContent local** của bạn (giữ nguyên backend sẵn có của bản local).

---

## 1. Tổng quan kiến trúc UI/UX mới

1. **Chủ đề mặc định:** **Light Mode** nền xám xanh dịu (`#EEF2F8`), thẻ trắng `#FFFFFF` bo góc `rounded-2xl` với bóng đổ nhẹ `shadow-[0_6px_24px_rgba(30,41,85,0.05)]`, màu nhấn Cobalt `#4F63D8` (vẫn giữ nút chuyển **Dark Mode**).
2. **Dual-Rail Cobalt Sidebar (`AppShell.tsx`):**
   - **Thanh trái (`w-14`, `#5D70E3`):** Thanh tiện ích nhanh (Logo, Tạo bài mẫu / shortcut, Sáng/Tối, Thu gọn `mb-10` để tránh đè icon dev góc dưới trái). Khi thu gọn mới hiển thị 3 icon điều hướng kèm tooltip (không lặp icon khi đang mở).
   - **Thanh chính (`w-[214px]`, `#3B4C9E`):** Menu chính với tab active dạng pill trắng bo tròn liền nền (`rounded-l-full`), badge đếm số dự án, phím tắt bàn phím (`Alt+1/2/3`, `Alt+[`), danh sách **Gần đây** (4 dự án gần nhất + nút Xóa trực tiếp khi hover), và nút Utility ở đáy.
3. **Marketing Workspace tối giản (`/projects`):**
   - Thanh Search dạng pill + nút `Brand Guidelines` / `Mở bài mẫu`.
   - Grid 12 cột (`xl:grid-cols-12`):
     - **8 cột trái:** Hero Banner chào mừng + Quick-Create Bar + minh họa SVG desk; hàng widget gồm **Pipeline Bar Chart** + **SVG Radial Rings** (tính từ dữ liệu thật); danh sách chiến dịch có lọc kênh/trạng thái & nút xóa.
     - **4 cột phải:** Timeline **Quy trình 6 bước** gọn nhẹ + thẻ **Brand Kits đang hoạt động**.
4. **GSAP Animation Layer (`src/lib/gsap.ts`):**
   - Dùng `gsap` + `@gsap/react` (`useGSAP`), luôn truyền `scope` ref, chỉ animate GPU-composited properties (`x`, `y`, `scale`, `scaleY`, `autoAlpha`, `strokeDashoffset`), `clearProps` sau khi chạy xong và tự động bỏ qua khi bật `prefers-reduced-motion`.
5. **Tối giản câu chữ & đồng bộ tức thì:**
   - Gỡ bỏ toàn bộ đoạn chú thích dài dưới tiêu đề các bước (`Steps 1–6`, `Brand Kit`, `Media Studio`).
   - Đồng bộ tức thì Sidebar `Gần đây` ↔ Bảng chiến dịch `/projects` qua sự kiện `PROJECTS_CHANGED_EVENT` (`"autocontent:projects-changed"`) không gây nháy loading.

---

## 2. Thư viện & Cấu hình cần cài ở bản Local

### 2.1 `frontend/package.json`
Đảm bảo có các package sau:

```json
"dependencies": {
  "@gsap/react": "^2.1.1",
  "gsap": "^3.12.7",
  "lucide-react": "^0.468.0",
  "next": "^15.1.0",
  "react": "^19.0.0",
  "react-dom": "^19.0.0"
},
"devDependencies": {
  "@types/node": "^22.10.0",
  "@types/react": "^19.0.1",
  "@types/react-dom": "^19.0.1",
  "autoprefixer": "^10.4.20",
  "eslint": "^9.16.0",
  "eslint-config-next": "^15.1.0",
  "postcss": "^8.4.49",
  "tailwindcss": "^3.4.16",
  "typescript": "^5.7.2"
}
```

Chạy cài đặt:
```bash
cd frontend
npm install
```

### 2.2 `frontend/postcss.config.mjs` (Bắt buộc cho Tailwind v3)
```js
/** @type {import('postcss-load-config').Config} */
const config = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};

export default config;
```

### 2.3 `frontend/next.config.ts`
Tự động proxy `/api/v1/*` và `/media/*` về backend local `http://127.0.0.1:8000` khi chạy dev:
```ts
import type { NextConfig } from "next";

const backendInternal = (
  process.env.BACKEND_INTERNAL_URL ||
  (process.env.NODE_ENV !== "production" ? "http://127.0.0.1:8000" : "")
).replace(/\/$/, "");

const nextConfig: NextConfig = {
  images: { unoptimized: true },
  async rewrites() {
    if (!backendInternal) return [];
    return [
      { source: "/api/v1/:path*", destination: `${backendInternal}/api/v1/:path*` },
      { source: "/media/:path*", destination: `${backendInternal}/media/:path*` },
    ];
  },
};

export default nextConfig;
```

---

## 3. Design Tokens, Font & Theme Mặc Định

### 3.1 `frontend/src/app/globals.css`
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --studio-bg: #eef2f8;
  --studio-surface: #ffffff;
  --studio-surface-muted: #f4f6fb;
  --studio-border: #e2e8f2;
  --studio-border-subtle: #edf1f7;
  --studio-ink: #1e2433;
  --studio-ink-muted: #64748b;
  --studio-accent: #4f63d8;
}

.dark {
  --studio-bg: #0c101b;
  --studio-surface: #141928;
  --studio-surface-muted: #1b2236;
  --studio-border: #252e47;
  --studio-border-subtle: #1d2438;
  --studio-ink: #f8fafc;
  --studio-ink-muted: #94a3b8;
  --studio-accent: #6378f0;
}

html,
body {
  background-color: var(--studio-bg);
  color: var(--studio-ink);
  font-feature-settings: "cv02", "cv03", "cv04", "cv11";
}

.tabular-nums {
  font-variant-numeric: tabular-nums;
}
```

### 3.2 `frontend/tailwind.config.ts`
Map các biến CSS vào `colors.studio.*` và font `Be Vietnam Pro` + `JetBrains Mono`:
- `bg-studio-bg`, `bg-studio-surface`, `bg-studio-muted`, `border-studio-border`, `text-studio-ink`, `text-studio-ink-muted`, `text-studio-accent`, `bg-studio-accent`.

### 3.3 `frontend/src/app/layout.tsx`
- Load `Be_Vietnam_Pro` (`--font-sans`) và `JetBrains_Mono` (`--font-mono`) với subsets `["latin", "vietnamese"]`.
- Script khởi tạo theme mặc định **Light Mode** (chỉ thêm class `dark` khi `localStorage.getItem('autocontent_theme') === 'dark'`).

---

## 4. GSAP Helper & Quy ước Animation (`frontend/src/lib/gsap.ts`)

```ts
"use client";

import gsap from "gsap";
import { useGSAP } from "@gsap/react";

if (typeof window !== "undefined") {
  gsap.registerPlugin(useGSAP);
}

export { gsap, useGSAP };

export function prefersReducedMotion(): boolean {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
    return false;
  }
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}
```

### Bảng hiệu ứng theo màn hình
| File | Trigger | Hiệu ứng GSAP |
|---|---|---|
| `components/layout/AppShell.tsx` | Mount / `collapsed` / `pathname` | Trượt nhẹ panel (`x: -14`, `autoAlpha: 0`), stagger link (`0.04s`), trượt tab active (`x: -6`) |
| `app/projects/page.tsx` | Load xong (`!loading`) / `projects.length` | Timeline: Hero → Cards (`stagger: 0.06`) → Pipeline Bars (`scaleY: 0 -> 1`, `back.out(1.2)`) → SVG Rings (`strokeDashoffset`) → Project rows (`stagger: 0.04`) |
| `app/projects/[id]/page.tsx` | Đổi `activeStep` / `activePlatform` | Fade + slide nhẹ (`y: 12 -> 0`, `0.28s`) cho cột giữa |
| `components/studio/DiffModal.tsx` | `open === true` | Card pop-in (`scale: 0.96 -> 1`, `y: 12 -> 0`) + stagger các phương án (`0.05s`) |
| `app/brand-kit/page.tsx` | Load xong | Stagger 2 cột form & Live Card (`y: 14 -> 0`, `stagger: 0.07`) |
| `app/image-tools/page.tsx` | Mount & khi `results.length > 0` | Stagger 2 panel chính + pop-in các ảnh kết quả (`scale: 0.97 -> 1`, `stagger: 0.05`) |

---

## 5. Bản đồ File để Copy sang Bản Local

Nếu bạn muốn copy trực tiếp UI/UX từ thư mục `frontend/` hiện tại sang repo local:

### Nhóm file copy nguyên văn (Safe UI Layer)
1. `frontend/postcss.config.mjs`
2. `frontend/tailwind.config.ts`
3. `frontend/src/app/globals.css`
4. `frontend/src/app/layout.tsx`
5. `frontend/src/lib/gsap.ts`
6. `frontend/src/lib/timeline.ts`
7. `frontend/src/lib/prompt-builder.ts`
8. `frontend/src/components/studio/DiffModal.tsx`
9. `frontend/src/components/studio/StudioLeftPanel.tsx`
10. `frontend/src/components/studio/StudioRightPanel.tsx`
11. `frontend/src/components/studio/PlatformPreview.tsx`
12. `frontend/src/components/steps/*.tsx` (`BriefForm`, `ResearchIdeasStep`, `VariantWorkspace`, `MediaPlanPanel`, `ReviewChecklistPanel`, `AnalyticsPanel`)
13. `frontend/src/app/brand-kit/page.tsx`
14. `frontend/src/app/image-tools/page.tsx`
15. `frontend/src/app/projects/[id]/page.tsx`
16. `frontend/src/app/projects/page.tsx`

### Nhóm file cần đối chiếu nhẹ với Backend Local của bạn
- **`frontend/src/lib/creator-api.ts` & `frontend/src/components/layout/AppShell.tsx`:**
  - Bản Public Demo dùng `POST /api/v1/demo/session`, header `X-Demo-Session`, và nút `POST /api/v1/demo/reset` (`Reset Demo`).
  - Nếu **bản local gốc** của bạn chạy `MVP_AUTO_WORKSPACE=true` (không có `/demo/session` và `/demo/reset`), khi mang sang local bạn chỉ cần:
    1. Bỏ bước `ensureSessionToken()` trong `creator-api.ts` (không gửi `X-Demo-Session`).
    2. Ẩn/bỏ nút `Reset Demo` và badge `Guest Sandbox` trong `AppShell.tsx` (thay bằng nút kết nối Facebook Fanpage hoặc tên Workspace local của bạn).
    3. Giữ nguyên cơ chế `PROJECTS_CHANGED_EVENT` trong `createProject`, `createDemoProject`, `deleteProject` để Sidebar `Gần đây` và `/projects` tự động đồng bộ tức thì.
  - Nếu bản local của bạn có phần **cài đặt/kết nối Facebook Fanpage thật** (`POST /facebook/test-env`, `POST /facebook/pages/connect-token`, OAuth), giữ lại component chọn Fanpage ở Bước 5 (`ReviewChecklistPanel.tsx`) thay cho nút `Đăng Facebook (Demo Mô phỏng)`.

---

## 6. Kiểm tra sau khi Clone sang Local

```bash
cd frontend
npm install
npm run typecheck
npm run lint
npm run build
npm run dev
```

Mở `http://localhost:3000/projects` (nếu trình duyệt từng lưu Dark Mode trước đó, chạy `localStorage.removeItem('autocontent_theme')` trong DevTools Console hoặc bấm icon Mặt trời ở góc trái dưới sidebar để chuyển sang Light Mode).
