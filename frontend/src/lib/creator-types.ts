export type Platform = "facebook" | "tiktok";
export type ContentFormat = "image_post" | "carousel" | "short_video";
export type ProjectStatus = "draft" | "ready" | "published_manual";
export type Objective =
  | "awareness"
  | "education"
  | "engagement"
  | "trust"
  | "traffic"
  | "leads"
  | "sales"
  | "retention";
export type Formula = "aida" | "pas" | "bab" | "storytelling" | "free";
export type StudioStep = "brief" | "research_ideas" | "writing" | "media" | "review" | "analytics";

export interface HealthStatus {
  status: string;
  database: string;
  gemini_configured: boolean;
  gemini_model: string;
  demo_mode: boolean;
  daily_ai_used: number;
  daily_ai_limit: number;
}

export interface BrandKit {
  id: string;
  shop_name: string;
  tagline: string;
  tone: string;
  brand_voice: string;
  forbidden_claims: string;
  default_cta: string;
  heading_font: string;
  body_font: string;
  bg_color: string;
  text_color: string;
  accent_color: string;
  visual_style: string;
  logo_position_note: string;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

export interface BrandKitPayload {
  shop_name: string;
  tagline: string;
  tone: string;
  brand_voice: string;
  forbidden_claims: string;
  default_cta: string;
  heading_font: string;
  body_font: string;
  bg_color: string;
  text_color: string;
  accent_color: string;
  visual_style: string;
  logo_position_note: string;
  is_default: boolean;
}

export interface ResearchSummary {
  audienceSummary: string;
  painPoints: string[];
  assumedInsights: string[];
  contentOpportunities: string[];
  isMock?: boolean;
  fallbackReason?: string;
}

export interface BriefRead {
  id: string;
  project_id: string;
  topic: string;
  audience: string;
  objective: Objective;
  platforms: Platform[];
  format_by_platform: Record<string, ContentFormat>;
  product: string;
  pain_point: string;
  insight: string;
  key_message: string;
  tone: string;
  content_pillar: string;
  angle: string;
  keywords: string[];
  facts: string[];
  source_urls: string[];
  offer: string;
  brand_voice: string;
  forbidden_claims: string;
  cta: string;
  language: string;
  target_duration_seconds: number | null;
  research_summary: ResearchSummary | null;
  created_at: string;
  updated_at: string;
}

export interface IdeaRead {
  id: string;
  project_id: string;
  title: string;
  hook: string;
  angle: string;
  content_pillar: string;
  reason: string;
  assumptions: string[];
  is_selected: boolean;
  is_mock: boolean;
  created_at: string;
}

export interface AssetRead {
  id: string;
  project_id: string;
  variant_id: string | null;
  file_name: string;
  mime_type: string;
  file_size: number;
  width: number | null;
  height: number | null;
  storage_url: string;
  kind: "image" | "video" | "logo";
  is_compressed: boolean;
  created_at: string;
}

export interface ImagePlan {
  image_type?: string;
  slide_count?: number;
  headline?: string;
  supportingText?: string;
  cta?: string;
  keyVisual?: string;
  layout?: string;
  colors?: { bg?: string; text?: string; accent?: string };
  typography?: string;
  altText?: string;
  imagePrompts?: string[];
  slides?: Array<Record<string, string>>;
}

export interface VideoScene {
  start: number;
  end: number;
  purpose: string;
  narration: string;
  visual: string;
  overlay: string;
  audio: string;
}

export interface VideoPlan {
  title: string;
  duration: number;
  scenes: VideoScene[];
}

export interface ReviewCriterion {
  key: string;
  label: string;
  score: number | null;
  max_score: number;
  feedback: string;
}

export interface ReviewRead {
  id: string;
  variant_id: string;
  total_score: number | null;
  criteria_scores: ReviewCriterion[];
  warnings: string[];
  is_mock: boolean;
  created_at: string;
}

export interface RevisionRead {
  id: string;
  variant_id: string;
  version_number: number;
  source: string;
  note: string;
  snapshot_json: Record<string, unknown>;
  created_at: string;
}

export interface VariantRead {
  id: string;
  project_id: string;
  idea_id: string | null;
  platform: Platform;
  format: ContentFormat;
  status: ProjectStatus;
  hook: string;
  context: string;
  body: string;
  cta: string;
  hashtags: string[];
  keywords: string[];
  cover_text: string;
  image_plan: ImagePlan | null;
  video_plan: VideoPlan | null;
  assumptions: string[];
  warnings: string[];
  is_mock: boolean;
  checklist_state: Record<string, boolean>;
  assets: AssetRead[];
  reviews: ReviewRead[];
  created_at: string;
  updated_at: string;
}

export interface ProjectListItem {
  id: string;
  title: string;
  status: ProjectStatus;
  platforms: Platform[];
  is_demo: boolean;
  published_manual_at: string | null;
  published_notes: string;
  variants_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectDetail {
  id: string;
  title: string;
  status: ProjectStatus;
  platforms: Platform[];
  is_demo: boolean;
  published_manual_at: string | null;
  published_notes: string;
  brief: BriefRead | null;
  ideas: IdeaRead[];
  variants: VariantRead[];
  assets: AssetRead[];
  created_at: string;
  updated_at: string;
}

export interface RewriteResponse {
  target: string;
  original_text: string;
  proposals: string[];
  is_mock: boolean;
  warning: string;
}

export interface FacebookPublishResponse {
  success: boolean;
  simulated?: boolean;
  page_id: string;
  page_name: string;
  post_id: string;
  permalink_url: string | null;
  published_mode: string;
  media_count: number;
  variant: VariantRead;
}

export interface MetricSnapshotRead {
  id: string;
  variant_id: string;
  platform: Platform;
  measured_at: string;
  reach: number | null;
  impressions: number | null;
  views: number | null;
  likes: number | null;
  comments: number | null;
  shares: number | null;
  saves: number | null;
  completed_views: number | null;
  clicks: number | null;
  conversions: number | null;
  average_watch_seconds: number | null;
  duration_seconds: number | null;
  notes: string;
  computed: {
    engagement: number | null;
    missing_engagement_components: string[];
    er_by_reach_pct: number | null;
    er_by_impressions_pct: number | null;
    er_by_views_pct: number | null;
    ctr_pct: number | null;
    conversion_rate_pct: number | null;
    average_watch_pct: number | null;
    completion_rate_pct: number | null;
  };
  analysis: {
    summary: string;
    hypotheses: string[];
    warnings: string[];
    is_mock: boolean;
  };
  created_at: string;
}

export interface BatchImageItem {
  original_filename: string;
  output_filename: string;
  original_bytes: number;
  output_bytes: number;
  original_width: number;
  original_height: number;
  output_width: number;
  output_height: number;
  mime_type: string;
  data_url: string;
}

export const OBJECTIVE_META: Record<Objective, { label: string; kpiHint: string }> = {
  awareness: {
    label: "Nhận diện thương hiệu",
    kpiHint: "Ưu tiên Reach, Impressions và độ rõ thông điệp ngay câu đầu.",
  },
  education: {
    label: "Giáo dục & Chia sẻ kiến thức",
    kpiHint: "Ưu tiên lượt Lưu (Saves), Chia sẻ và tỷ lệ đọc/xem hết nội dung.",
  },
  engagement: {
    label: "Tăng tương tác & Thảo luận",
    kpiHint: "Ưu tiên Comments, Shares và câu hỏi mở tự nhiên ở cuối bài.",
  },
  trust: {
    label: "Xây dựng niềm tin",
    kpiHint: "Cần dữ kiện kiểm chứng (facts), giọng văn trung thực và tránh cam kết quá đà.",
  },
  traffic: {
    label: "Kéo lượt truy cập (Traffic)",
    kpiHint: "Ưu tiên CTR và CTA rõ lợi ích khi bấm vào liên kết.",
  },
  leads: {
    label: "Thu thập khách hàng tiềm năng",
    kpiHint: "Ưu tiên lượt nhắn tin / điền form và thông tin tư vấn minh bạch.",
  },
  sales: {
    label: "Chuyển đổi bán hàng",
    kpiHint: "Nhấn mạnh giá trị thực tế, ưu đãi rõ điều kiện và CTA hành động.",
  },
  retention: {
    label: "Giữ chân người xem / Khách cũ",
    kpiHint: "Ưu tiên Average Watch % & Completion Rate cho chuỗi nội dung định kỳ.",
  },
};

export const CHECKLIST_ITEMS: Array<{ key: string; label: string }> = [
  { key: "facts_verified", label: "Đã đối chiếu số liệu, giá bán & thông tin sản phẩm có thật" },
  { key: "copyright_cleared", label: "Hình ảnh/âm thanh/nội dung đảm bảo bản quyền sử dụng" },
  { key: "sensitive_checked", label: "Không chứa cam kết cấm, từ ngữ nhạy cảm hoặc vi phạm chính sách" },
  { key: "links_cta_checked", label: "Đã kiểm tra link đích, CTA và thông tin liên hệ chính xác" },
  { key: "subtitles_safezone", label: "Chữ/phụ đề nằm gọn trong vùng hiển thị an toàn trên mobile" },
  { key: "preview_checked", label: "Đã xem kỹ Live Preview trên định dạng Facebook/TikTok" },
];

export const FORMULA_OPTIONS: Array<{ value: Formula; label: string; desc: string }> = [
  { value: "pas", label: "PAS", desc: "Vấn đề → Hệ quả → Giải pháp" },
  { value: "aida", label: "AIDA", desc: "Thu hút → Quan tâm → Mong muốn → Hành động" },
  { value: "bab", label: "BAB", desc: "Trước → Sau → Cầu nối" },
  { value: "storytelling", label: "Storytelling", desc: "Kể chuyện trải nghiệm thực tế" },
  { value: "free", label: "Tự do", desc: "Linh hoạt theo giọng văn Brand Kit" },
];

export const BRAND_STARTER_PRESETS: BrandKitPayload[] = [
  {
    shop_name: "Luna Botanical — Skincare Studio",
    tagline: "Dịu lành từ thiên nhiên • Chăm da khoa học",
    tone: "tinh tế, chân thực, am hiểu thành phần",
    brand_voice: "Xưng 'Luna', gọi người đọc là 'bạn'. Giải thích cơ chế hoạt chất rõ ràng, không giật tít.",
    forbidden_claims: "Không cam kết trị khỏi dứt điểm 100%, không dùng từ 'trắng bật tông sau 1 đêm'.",
    default_cta: "Nhắn tin cho Luna để được chuyên viên soi bảng thành phần phù hợp.",
    heading_font: "Be Vietnam Pro",
    body_font: "Lora",
    bg_color: "#F8F6F1",
    text_color: "#1F2421",
    accent_color: "#5E7461",
    visual_style: "Minimalist botanical studio photography, soft natural daylight, 40% negative space.",
    logo_position_note: "Góc trên bên phải, kích thước nhỏ tinh tế.",
    is_default: true,
  },
  {
    shop_name: "Aura Roastery — Specialty Coffee",
    tagline: "Rang mộc thủ công • Đậm hương bản địa",
    tone: "ấm áp, am hiểu, gần gũi",
    brand_voice: "Xưng 'Aura', gọi người đọc là 'bạn'. Chia sẻ hương vị và kỹ thuật pha chế thực tế.",
    forbidden_claims: "Không khẳng định cà phê chữa bệnh; không tự nhận 'ngon nhất Việt Nam'.",
    default_cta: "Lưu lại công thức và ghé Aura chọn hạt rang mới mỗi tuần nhé.",
    heading_font: "Be Vietnam Pro",
    body_font: "Inter",
    bg_color: "#FAF7F2",
    text_color: "#1C1917",
    accent_color: "#B45309",
    visual_style: "Warm editorial specialty coffee aesthetic, amber glass carafe, linen texture.",
    logo_position_note: "Góc dưới bên trái hoặc watermark mờ chính giữa dưới.",
    is_default: false,
  },
  {
    shop_name: "Studio Tối Giản — Tech & Edu",
    tagline: "Kiến thức rõ ràng • Thực hành ngay",
    tone: "sắc nét, súc tích, logic",
    brand_voice: "Giải thích khái niệm phức tạp bằng ví dụ đời sống, ưu tiên câu ngắn.",
    forbidden_claims: "Không hứa hẹn thu nhập thụ động hay thành thạo sau 24 giờ.",
    default_cta: "Lưu bài viết để ôn nhanh hoặc tải checklist ở cuối trang.",
    heading_font: "Be Vietnam Pro",
    body_font: "JetBrains Mono",
    bg_color: "#FAFAFA",
    text_color: "#09090B",
    accent_color: "#2563EB",
    visual_style: "High-contrast Swiss SaaS editorial cards, hairline grids, cobalt accent.",
    logo_position_note: "Góc trên bên trái, thẳng hàng lưới 16px.",
    is_default: false,
  },
];
