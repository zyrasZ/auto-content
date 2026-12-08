import {
  AssetRead,
  BatchImageItem,
  BrandKit,
  BrandKitPayload,
  BriefRead,
  FacebookPublishResponse,
  Formula,
  HealthStatus,
  IdeaRead,
  MetricSnapshotRead,
  ProjectDetail,
  ProjectListItem,
  ProjectStatus,
  ReviewRead,
  RevisionRead,
  RewriteResponse,
  VariantRead,
} from "./creator-types";

const SESSION_STORAGE_KEY = "autocontent_demo_session_token";
const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "").replace(/\/$/, "");
const API_V1 = API_BASE ? `${API_BASE}/api/v1` : "/api/v1";

export class ApiClientError extends Error {
  code: string;
  status: number;
  fieldErrors: Record<string, string>;

  constructor(
    status: number,
    code: string,
    message: string,
    fieldErrors: Record<string, string> = {}
  ) {
    super(message);
    this.status = status;
    this.code = code;
    this.fieldErrors = fieldErrors;
  }
}

let sessionBootstrapPromise: Promise<string | null> | null = null;

function readStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  try {
    return window.localStorage.getItem(SESSION_STORAGE_KEY);
  } catch {
    return null;
  }
}

function saveStoredToken(token: string | null): void {
  if (typeof window === "undefined" || !token) return;
  try {
    window.localStorage.setItem(SESSION_STORAGE_KEY, token);
  } catch {
    // Ignore storage errors in restricted contexts
  }
}

async function ensureSessionToken(): Promise<string | null> {
  const existing = readStoredToken();
  if (existing) return existing;
  if (typeof window === "undefined") return null;

  if (!sessionBootstrapPromise) {
    sessionBootstrapPromise = (async () => {
      try {
        const res = await fetch(`${API_V1}/demo/session`, {
          method: "POST",
          credentials: "include",
        });
        const headerToken = res.headers.get("X-Demo-Session");
        if (res.ok) {
          const data = (await res.json()) as { session_token?: string };
          const token = data.session_token || headerToken;
          saveStoredToken(token || null);
          return token || null;
        }
        return headerToken;
      } catch {
        return null;
      } finally {
        sessionBootstrapPromise = null;
      }
    })();
  }
  return sessionBootstrapPromise;
}

export function resolveMediaUrl(storageUrl: string): string {
  if (!storageUrl) return "";
  if (storageUrl.startsWith("http://") || storageUrl.startsWith("https://") || storageUrl.startsWith("data:")) {
    return storageUrl;
  }
  if (storageUrl.startsWith("/media/") && API_BASE) {
    return `${API_BASE}${storageUrl}`;
  }
  return storageUrl;
}

async function request<T>(path: string, init: RequestInit = {}, skipSession = false): Promise<T> {
  const headers = new Headers(init.headers);
  if (!(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  if (!skipSession) {
    const token = await ensureSessionToken();
    if (token) {
      headers.set("X-Demo-Session", token);
    }
  }

  const res = await fetch(`${API_V1}${path}`, {
    ...init,
    headers,
    credentials: "include",
  });

  const nextToken = res.headers.get("X-Demo-Session");
  if (nextToken) {
    saveStoredToken(nextToken);
  }

  if (res.status === 204) {
    return undefined as T;
  }

  const contentType = res.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) {
    if (!res.ok) {
      throw new ApiClientError(res.status, "HTTP_ERROR", `Máy chủ trả về mã lỗi ${res.status}.`);
    }
    return (await res.text()) as T;
  }

  const body = await res.json();
  if (!res.ok) {
    const err = body?.error || {};
    throw new ApiClientError(
      res.status,
      err.code || "API_ERROR",
      err.message || "Có lỗi xảy ra khi kết nối máy chủ.",
      err.fieldErrors || {}
    );
  }
  return body as T;
}

export const PROJECTS_CHANGED_EVENT = "autocontent:projects-changed";

function notifyProjectsChanged(): void {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new CustomEvent(PROJECTS_CHANGED_EVENT));
  }
}

export const creatorApi = {
  getHealth: () => request<HealthStatus>("/health", {}, true),

  resetDemo: async () => {
    const res = await request<{ ok: boolean; projects_seeded: number; brand_kits_seeded: number }>(
      "/demo/reset",
      { method: "POST" }
    );
    notifyProjectsChanged();
    return res;
  },

  listBrandKits: () => request<BrandKit[]>("/brand-kits"),
  createBrandKit: (payload: BrandKitPayload) =>
    request<BrandKit>("/brand-kits", { method: "POST", body: JSON.stringify(payload) }),
  updateBrandKit: (kitId: string, payload: BrandKitPayload) =>
    request<BrandKit>(`/brand-kits/${kitId}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteBrandKit: (kitId: string) =>
    request<void>(`/brand-kits/${kitId}`, { method: "DELETE" }),

  listProjects: (params?: { q?: string; platform?: string; status?: string }) => {
    const sp = new URLSearchParams();
    if (params?.q) sp.set("q", params.q);
    if (params?.platform) sp.set("platform", params.platform);
    if (params?.status) sp.set("status", params.status);
    const qs = sp.toString();
    return request<ProjectListItem[]>(`/projects${qs ? `?${qs}` : ""}`);
  },
  createProject: async (payload: { title: string; platforms: string[] }) => {
    const res = await request<ProjectDetail>("/projects", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    notifyProjectsChanged();
    return res;
  },
  createDemoProject: async () => {
    const res = await request<ProjectDetail>("/projects/demo", { method: "POST" });
    notifyProjectsChanged();
    return res;
  },
  getProject: (id: string) => request<ProjectDetail>(`/projects/${id}`),
  deleteProject: async (id: string) => {
    await request<void>(`/projects/${id}`, { method: "DELETE" });
    notifyProjectsChanged();
  },

  upsertBrief: (projectId: string, payload: Record<string, unknown>) =>
    request<BriefRead>(`/projects/${projectId}/brief`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  runResearch: (projectId: string) =>
    request<BriefRead>(`/projects/${projectId}/research`, { method: "POST" }),
  generateIdeas: (projectId: string) =>
    request<IdeaRead[]>(`/projects/${projectId}/ideas`, { method: "POST" }),
  selectIdea: (projectId: string, ideaId: string) =>
    request<IdeaRead[]>(`/projects/${projectId}/ideas/${ideaId}/select`, { method: "POST" }),
  generateVariants: (
    projectId: string,
    payload: { idea_id?: string | null; formula: Formula; overwrite_existing: boolean }
  ) =>
    request<VariantRead[]>(`/projects/${projectId}/variants`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  patchVariant: (variantId: string, payload: Record<string, unknown>) =>
    request<VariantRead>(`/variants/${variantId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  rewriteVariant: (
    variantId: string,
    payload: { target: string; action: string; tone?: string; instruction?: string }
  ) =>
    request<RewriteResponse>(`/variants/${variantId}/rewrite`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  listRevisions: (variantId: string) =>
    request<RevisionRead[]>(`/variants/${variantId}/revisions`),
  restoreRevision: (variantId: string, revisionId: string) =>
    request<VariantRead>(`/variants/${variantId}/revisions/${revisionId}/restore`, {
      method: "POST",
    }),
  generateMediaPlan: (
    variantId: string,
    payload: { image_type: string; slide_count: number; duration_seconds: number }
  ) =>
    request<VariantRead>(`/variants/${variantId}/media-plan`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  uploadVariantAsset: (variantId: string, file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return request<AssetRead>(`/variants/${variantId}/assets`, { method: "POST", body: fd });
  },
  deleteVariantAsset: (variantId: string, assetId: string) =>
    request<void>(`/variants/${variantId}/assets/${assetId}`, { method: "DELETE" }),

  listReviews: (variantId: string) => request<ReviewRead[]>(`/variants/${variantId}/reviews`),
  runReview: (variantId: string) =>
    request<ReviewRead>(`/variants/${variantId}/review`, { method: "POST" }),
  updateChecklist: (variantId: string, checklistState: Record<string, boolean>) =>
    request<VariantRead>(`/variants/${variantId}/checklist`, {
      method: "PUT",
      body: JSON.stringify({ checklist_state: checklistState }),
    }),
  updateVariantStatus: (variantId: string, status: ProjectStatus, publishedNotes = "") =>
    request<VariantRead>(`/variants/${variantId}/status`, {
      method: "POST",
      body: JSON.stringify({ status, published_notes: publishedNotes }),
    }),
  publishFacebook: (variantId: string, pageId?: string) =>
    request<FacebookPublishResponse>(`/variants/${variantId}/publish-facebook`, {
      method: "POST",
      body: JSON.stringify({ page_id: pageId, use_env_fallback: true }),
    }),

  downloadExport: async (variantId: string, format: "md" | "json") => {
    const token = await ensureSessionToken();
    const res = await fetch(`${API_V1}/variants/${variantId}/export?format=${format}`, {
      headers: token ? { "X-Demo-Session": token } : {},
      credentials: "include",
    });
    if (!res.ok) {
      throw new ApiClientError(res.status, "EXPORT_FAILED", "Không thể xuất tệp.");
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `autocontent-${variantId.slice(0, 8)}.${format}`;
    a.click();
    URL.revokeObjectURL(url);
  },

  listMetrics: (variantId: string) =>
    request<MetricSnapshotRead[]>(`/variants/${variantId}/metrics`),
  createMetricSnapshot: (variantId: string, payload: Record<string, unknown>) =>
    request<MetricSnapshotRead>(`/variants/${variantId}/metrics`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  deleteMetricSnapshot: (variantId: string, snapshotId: string) =>
    request<void>(`/variants/${variantId}/metrics/${snapshotId}`, { method: "DELETE" }),

  getFacebookStatus: () =>
    request<{
      demo_mode: boolean;
      has_app_credentials: boolean;
      has_env_token: boolean;
      graph_version: string;
      pages: Array<{ id: string; account_id: string; account_name: string; simulated?: boolean }>;
    }>("/facebook/status"),

  processImageBatchPreview: (fd: FormData) =>
    request<{ count: number; items: BatchImageItem[] }>("/image-tools/process-batch", {
      method: "POST",
      body: fd,
    }),

  processImageBatchZip: async (fd: FormData) => {
    const token = await ensureSessionToken();
    const res = await fetch(`${API_V1}/image-tools/process-batch`, {
      method: "POST",
      body: fd,
      headers: token ? { "X-Demo-Session": token } : {},
      credentials: "include",
    });
    if (!res.ok) {
      throw new ApiClientError(res.status, "IMAGE_BATCH_FAILED", "Xử lý nén ảnh thất bại.");
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "edited-images.zip";
    a.click();
    URL.revokeObjectURL(url);
  },
};
