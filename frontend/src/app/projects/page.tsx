"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  CheckCircle2,
  Loader2,
  Palette,
  Plus,
  Search,
  Sparkles,
  Trash2,
} from "lucide-react";
import { ApiClientError, PROJECTS_CHANGED_EVENT, creatorApi } from "@/lib/creator-api";
import { BrandKit, Platform, ProjectListItem, ProjectStatus } from "@/lib/creator-types";
import { gsap, prefersReducedMotion, useGSAP } from "@/lib/gsap";

const STATUS_META: Record<ProjectStatus, { label: string; dot: string; badge: string }> = {
  draft: {
    label: "Đang soạn thảo",
    dot: "bg-amber-500",
    badge: "bg-amber-50 text-amber-700 dark:bg-amber-500/15 dark:text-amber-300",
  },
  ready: {
    label: "Sẵn sàng đăng",
    dot: "bg-blue-500",
    badge: "bg-blue-50 text-blue-700 dark:bg-blue-500/15 dark:text-blue-300",
  },
  published_manual: {
    label: "Đã đăng",
    dot: "bg-emerald-500",
    badge: "bg-emerald-50 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300",
  },
};

const SIX_STAGES = [
  { step: "Bước 1", title: "Content Brief", sub: "4 trường cốt lõi & Facts" },
  { step: "Bước 2", title: "Nghiên cứu & Ý tưởng", sub: "Pain points & 3–5 góc bài" },
  { step: "Bước 3", title: "Soạn nội dung", sub: "Live Preview & AI Diff" },
  { step: "Bước 4", title: "Media & Prompt", sub: "Ảnh 4:5 · Kịch bản 9:16" },
  { step: "Bước 5", title: "Kiểm tra & Xuất", sub: "Rubric · 6/6 Checklist · Publish" },
  { step: "Bước 6", title: "Analytics", sub: "Tỷ lệ trung thực (NULL-safe)" },
];

function RadialRing({ pct, label }: { pct: number; label: string }) {
  const clamped = Math.max(0, Math.min(100, Math.round(pct)));
  const r = 26;
  const c = 2 * Math.PI * r;
  const offset = c - (clamped / 100) * c;
  return (
    <div className="flex flex-col items-center text-center gap-1.5">
      <div className="relative w-16 h-16 grid place-items-center">
        <svg className="w-16 h-16 -rotate-90" viewBox="0 0 64 64">
          <circle
            cx="32"
            cy="32"
            r={r}
            fill="none"
            stroke="currentColor"
            strokeWidth="6"
            className="text-studio-muted"
          />
          <circle
            cx="32"
            cy="32"
            r={r}
            fill="none"
            stroke="#5D70E3"
            strokeWidth="6"
            strokeLinecap="round"
            strokeDasharray={c}
            strokeDashoffset={offset}
            data-gsap="ring-arc"
            data-circumference={c}
          />
        </svg>
        <span className="absolute text-xs font-bold font-mono tabular-nums">{clamped}%</span>
      </div>
      <div className="text-[11px] font-medium leading-tight">{label}</div>
    </div>
  );
}

export default function ProjectsPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<ProjectListItem[]>([]);
  const [allProjectsCount, setAllProjectsCount] = useState<ProjectListItem[]>([]);
  const [brandKits, setBrandKits] = useState<BrandKit[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [newTitle, setNewTitle] = useState("");
  const [newPlatforms, setNewPlatforms] = useState<Platform[]>(["facebook", "tiktok"]);
  const [creating, setCreating] = useState(false);

  const [channelTab, setChannelTab] = useState<"" | Platform>("");
  const [statusFilter, setStatusFilter] = useState<"" | ProjectStatus>("");
  const [searchQuery, setSearchQuery] = useState("");

  const loadData = useCallback(async (silent = false) => {
    if (!silent) setLoading(true);
    setError(null);
    try {
      const [filtered, unfiltered, kits] = await Promise.all([
        creatorApi.listProjects({
          q: searchQuery.trim() || undefined,
          platform: channelTab || undefined,
          status: statusFilter || undefined,
        }),
        creatorApi.listProjects(),
        creatorApi.listBrandKits(),
      ]);
      setProjects(filtered);
      setAllProjectsCount(unfiltered);
      setBrandKits(kits);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể tải danh sách dự án.");
    } finally {
      if (!silent) setLoading(false);
    }
  }, [channelTab, searchQuery, statusFilter]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  useEffect(() => {
    const onSync = () => {
      loadData(true);
    };
    window.addEventListener(PROJECTS_CHANGED_EVENT, onSync);
    return () => window.removeEventListener(PROJECTS_CHANGED_EVENT, onSync);
  }, [loadData]);

  const metrics = useMemo(() => {
    const src = allProjectsCount;
    const total = src.length;
    const draft = src.filter((p) => p.status === "draft").length;
    const ready = src.filter((p) => p.status === "ready").length;
    const published = src.filter((p) => p.status === "published_manual").length;
    const fbCount = src.filter((p) => p.platforms.includes("facebook")).length;
    const ttCount = src.filter((p) => p.platforms.includes("tiktok")).length;
    const readyPct = total > 0 ? ((ready + published) / total) * 100 : 0;
    const fbPct = total > 0 ? (fbCount / total) * 100 : 0;
    const ttPct = total > 0 ? (ttCount / total) * 100 : 0;
    const demoPct = total > 0 ? (src.filter((p) => p.is_demo).length / total) * 100 : 0;
    return { total, draft, ready, published, fbCount, ttCount, readyPct, fbPct, ttPct, demoPct };
  }, [allProjectsCount]);

  const toggleNewPlatform = (p: Platform) => {
    setNewPlatforms((prev) => {
      if (prev.includes(p)) {
        return prev.length > 1 ? prev.filter((x) => x !== p) : prev;
      }
      return [...prev, p];
    });
  };

  const handleQuickCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (newTitle.trim().length < 2) {
      setError("Tên dự án cần ít nhất 2 ký tự.");
      return;
    }
    setCreating(true);
    setError(null);
    try {
      const created = await creatorApi.createProject({
        title: newTitle.trim(),
        platforms: newPlatforms,
      });
      router.push(`/projects/${created.id}`);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể tạo dự án.");
      setCreating(false);
    }
  };

  const handleCreateSample = async () => {
    setCreating(true);
    setError(null);
    try {
      const created = await creatorApi.createDemoProject();
      router.push(`/projects/${created.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể tạo bài mẫu.");
      setCreating(false);
    }
  };

  const handleDelete = async (id: string, title: string) => {
    if (!window.confirm(`Xóa vĩnh viễn dự án "${title}" và toàn bộ bản nháp liên quan?`)) {
      return;
    }
    try {
      await creatorApi.deleteProject(id);
      setProjects((prev) => prev.filter((p) => p.id !== id));
      setAllProjectsCount((prev) => prev.filter((p) => p.id !== id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể xóa dự án.");
    }
  };

  const latestProject = allProjectsCount[0] || null;
  const maxBar = Math.max(1, metrics.total, metrics.draft, metrics.ready, metrics.published);
  const pageRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (loading || prefersReducedMotion()) return;
      const tl = gsap.timeline({ defaults: { ease: "power3.out" } });
      tl.from("[data-gsap='hero-card']", {
        y: 16,
        autoAlpha: 0,
        duration: 0.42,
        clearProps: "transform,opacity,visibility",
      })
        .from(
          "[data-gsap='dash-card']",
          {
            y: 16,
            autoAlpha: 0,
            duration: 0.4,
            stagger: 0.06,
            clearProps: "transform,opacity,visibility",
          },
          "-=0.24"
        )
        .from(
          "[data-gsap='pipeline-bar']",
          {
            scaleY: 0,
            transformOrigin: "bottom center",
            duration: 0.55,
            stagger: 0.07,
            ease: "back.out(1.2)",
            clearProps: "transform",
          },
          "-=0.25"
        );

      pageRef.current?.querySelectorAll<SVGCircleElement>("[data-gsap='ring-arc']").forEach((arc) => {
        const circum = Number(arc.dataset.circumference || 163.36);
        gsap.from(arc, {
          strokeDashoffset: circum,
          duration: 0.75,
          ease: "power2.out",
        });
      });

      gsap.from("[data-gsap='project-row']", {
        y: 10,
        autoAlpha: 0,
        duration: 0.3,
        stagger: 0.04,
        ease: "power2.out",
        clearProps: "transform,opacity,visibility",
      });
    },
    { scope: pageRef, dependencies: [loading, projects.length], revertOnUpdate: true }
  );

  return (
    <div ref={pageRef} className="space-y-6">
      {/* Top Search & Quick Actions Row */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 text-studio-ink-muted absolute left-3.5 top-2.5" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Tìm chiến dịch theo tên..."
            className="w-full pl-9 pr-4 py-2 rounded-full bg-studio-surface border border-studio-border text-sm shadow-sm outline-none focus:border-studio-accent"
          />
        </div>
        <div className="flex items-center gap-2">
          <Link
            href="/brand-kit"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full bg-studio-surface border border-studio-border hover:bg-studio-muted text-xs font-medium shadow-sm transition-colors"
          >
            <Palette className="w-3.5 h-3.5 text-studio-accent" />
            Brand Guidelines
          </Link>
          <button
            type="button"
            onClick={handleCreateSample}
            disabled={creating}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full bg-studio-surface border border-studio-border hover:bg-studio-muted text-xs font-medium shadow-sm transition-colors disabled:opacity-50"
          >
            <Sparkles className="w-3.5 h-3.5 text-studio-accent" />
            Mở bài mẫu
          </button>
        </div>
      </div>

      {/* Main 12-Column Dashboard Grid */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        {/* Left 8-col: Hero + Analytics Widgets + Projects List */}
        <div className="xl:col-span-8 space-y-6">
          {/* Welcome Hero Banner Card */}
          <div
            data-gsap="hero-card"
            className="rounded-2xl bg-studio-surface border border-studio-border p-5 md:p-6 shadow-[0_6px_24px_rgba(30,41,85,0.05)] flex flex-col md:flex-row items-center justify-between gap-5"
          >
            <div className="space-y-3 flex-1 min-w-0">
              <div>
                <h1 className="text-xl md:text-2xl font-bold tracking-tight">
                  Xin chào, Creator!
                </h1>
                <p className="text-sm text-studio-ink-muted mt-1">
                  {metrics.total} chiến dịch · {metrics.draft} đang soạn · {metrics.ready + metrics.published}{" "}
                  sẵn sàng / đã đăng
                </p>
              </div>

              {/* Quick-Create Bar */}
              <form
                onSubmit={handleQuickCreate}
                className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 pt-1"
              >
                <input
                  type="text"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  placeholder="Tên chiến dịch mới..."
                  className="flex-1 px-3.5 py-2 rounded-xl border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
                />
                <div className="flex items-center gap-1">
                  {(["facebook", "tiktok"] as Platform[]).map((p) => {
                    const active = newPlatforms.includes(p);
                    return (
                      <button
                        key={p}
                        type="button"
                        onClick={() => toggleNewPlatform(p)}
                        className={`px-2.5 py-2 rounded-xl text-xs font-medium border transition-colors ${
                          active
                            ? "border-[#4F63D8] bg-[#EEF2FF] dark:bg-[#4F63D8]/20 text-[#3B4C9E] dark:text-blue-300"
                            : "border-studio-border bg-studio-bg text-studio-ink-muted"
                        }`}
                      >
                        {p === "facebook" ? "FB" : "TT"}
                      </button>
                    );
                  })}
                  <button
                    type="submit"
                    disabled={creating}
                    className="inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-xl bg-[#4F63D8] text-white text-xs font-semibold hover:opacity-95 transition-opacity disabled:opacity-50"
                  >
                    {creating ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Plus className="w-3.5 h-3.5" />}
                    Tạo mới
                  </button>
                </div>
              </form>
            </div>

            {/* Clean Studio Desk Illustration */}
            <div className="hidden md:block shrink-0 w-44">
              <svg viewBox="0 0 180 130" className="w-full h-auto" aria-hidden="true">
                <rect x="20" y="96" width="140" height="8" rx="4" fill="#5D70E3" opacity="0.2" />
                <rect x="46" y="34" width="88" height="54" rx="10" fill="#3B4C9E" />
                <rect x="52" y="40" width="76" height="40" rx="6" fill="#EEF2FF" />
                <rect x="58" y="47" width="38" height="6" rx="3" fill="#5D70E3" />
                <rect x="58" y="57" width="56" height="4" rx="2" fill="#94A3B8" opacity="0.55" />
                <rect x="58" y="65" width="46" height="4" rx="2" fill="#94A3B8" opacity="0.55" />
                <circle cx="116" cy="64" r="8" fill="#5D70E3" opacity="0.25" />
                <circle cx="116" cy="64" r="4" fill="#4F63D8" />
                <rect x="78" y="88" width="24" height="8" rx="2" fill="#3B4C9E" />
                <circle cx="30" cy="76" r="10" fill="#5D70E3" opacity="0.18" />
                <circle cx="152" cy="48" r="7" fill="#5D70E3" opacity="0.18" />
              </svg>
            </div>
          </div>

          {error && (
            <div
              role="alert"
              className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-xs"
            >
              {error}
            </div>
          )}

          {/* Middle Row: Pipeline Bar Widget + Channel Radial Rings */}
          <div className="grid grid-cols-1 md:grid-cols-12 gap-5">
            {/* Pipeline Overview Bar Chart Card */}
            <div
              data-gsap="dash-card"
              className="md:col-span-6 rounded-2xl bg-studio-surface border border-studio-border p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] flex flex-col justify-between space-y-4"
            >
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold">Pipeline</h2>
                <span className="text-2xl font-bold font-mono tabular-nums text-[#3B4C9E] dark:text-blue-300">
                  {metrics.total}
                </span>
              </div>

              <div className="grid grid-cols-4 gap-3 pt-2 items-end h-36">
                {[
                  { label: "Tổng", val: metrics.total, color: "bg-[#3B4C9E]" },
                  { label: "Soạn thảo", val: metrics.draft, color: "bg-amber-500" },
                  { label: "Sẵn sàng", val: metrics.ready, color: "bg-[#5D70E3]" },
                  { label: "Đã đăng", val: metrics.published, color: "bg-emerald-500" },
                ].map((bar) => {
                  const hPct = Math.max(12, Math.round((bar.val / maxBar) * 100));
                  return (
                    <div key={bar.label} className="flex flex-col items-center gap-1.5 h-full justify-end">
                      <span className="text-[11px] font-mono font-semibold tabular-nums">
                        {bar.val}
                      </span>
                      <div className="w-7 h-24 rounded-full bg-studio-muted flex items-end overflow-hidden p-0.5">
                        <div
                          data-gsap="pipeline-bar"
                          className={`w-full rounded-full transition-all ${bar.color}`}
                          style={{ height: `${hPct}%` }}
                        />
                      </div>
                      <span className="text-[10px] text-studio-ink-muted text-center">
                        {bar.label}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Channel & Readiness Rings Card */}
            <div
              data-gsap="dash-card"
              className="md:col-span-6 rounded-2xl bg-studio-surface border border-studio-border p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] space-y-4"
            >
              <h2 className="text-sm font-semibold">Phân bổ kênh</h2>

              <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-2 gap-4 pt-1">
                <RadialRing pct={metrics.fbPct} label="Facebook" />
                <RadialRing pct={metrics.ttPct} label="TikTok" />
                <RadialRing pct={metrics.readyPct} label="Sẵn sàng" />
                <RadialRing pct={metrics.demoPct} label="Bài mẫu" />
              </div>
            </div>
          </div>

          {/* Projects List Card */}
          <div className="rounded-2xl bg-studio-surface border border-studio-border shadow-[0_6px_24px_rgba(30,41,85,0.05)] overflow-hidden">
            <div className="px-5 py-4 border-b border-studio-border flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <h2 className="text-sm font-semibold">Chiến dịch nội dung</h2>
                <span className="px-2 py-0.5 rounded-full bg-studio-muted text-xs font-mono tabular-nums">
                  {projects.length}
                </span>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <div className="inline-flex rounded-full border border-studio-border bg-studio-bg p-0.5">
                  {[
                    { value: "", label: "Tất cả" },
                    { value: "facebook", label: "Facebook" },
                    { value: "tiktok", label: "TikTok" },
                  ].map((tab) => (
                    <button
                      key={tab.label}
                      type="button"
                      onClick={() => setChannelTab(tab.value as "" | Platform)}
                      className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
                        channelTab === tab.value
                          ? "bg-[#4F63D8] text-white"
                          : "text-studio-ink-muted hover:text-studio-ink"
                      }`}
                    >
                      {tab.label}
                    </button>
                  ))}
                </div>

                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value as "" | ProjectStatus)}
                  className="px-3 py-1.5 rounded-full border border-studio-border bg-studio-bg text-xs outline-none"
                >
                  <option value="">Mọi trạng thái</option>
                  <option value="draft">Đang soạn thảo</option>
                  <option value="ready">Sẵn sàng đăng</option>
                  <option value="published_manual">Đã đăng</option>
                </select>
              </div>
            </div>

            {loading ? (
              <div className="p-10 text-center text-sm text-studio-ink-muted flex items-center justify-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin" />
                Đang tải danh sách dự án...
              </div>
            ) : projects.length === 0 ? (
              <div className="p-10 text-center space-y-3">
                <p className="text-sm text-studio-ink-muted">
                  Chưa có dự án nào khớp bộ lọc hiện tại.
                </p>
                <button
                  type="button"
                  onClick={handleCreateSample}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full border border-dashed border-studio-border hover:bg-studio-muted text-xs font-medium"
                >
                  <Sparkles className="w-3.5 h-3.5 text-studio-accent" />
                  Mở bài mẫu tham khảo
                </button>
              </div>
            ) : (
              <div className="divide-y divide-studio-border">
                {projects.map((proj) => {
                  const st = STATUS_META[proj.status] || STATUS_META.draft;
                  return (
                    <div
                      key={proj.id}
                      data-gsap="project-row"
                      className="p-4 md:px-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-studio-muted/60 transition-colors"
                    >
                      <div className="flex items-start gap-3 min-w-0">
                        <div className="w-10 h-10 rounded-xl bg-[#EEF2FF] dark:bg-[#4F63D8]/20 text-[#3B4C9E] dark:text-blue-300 grid place-items-center text-xs font-bold font-mono shrink-0">
                          {proj.platforms.includes("facebook") && proj.platforms.includes("tiktok")
                            ? "FB+TT"
                            : proj.platforms[0]?.slice(0, 2).toUpperCase()}
                        </div>
                        <div className="min-w-0 space-y-1">
                          <div className="flex items-center gap-2 flex-wrap">
                            <Link
                              href={`/projects/${proj.id}`}
                              className="font-semibold text-sm hover:text-studio-accent truncate"
                            >
                              {proj.title}
                            </Link>
                            {proj.is_demo && (
                              <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-[#EEF2FF] dark:bg-blue-500/15 text-[#3B4C9E] dark:text-blue-300">
                                Mẫu
                              </span>
                            )}
                          </div>
                          <div className="flex items-center gap-2.5 text-xs text-studio-ink-muted flex-wrap">
                            <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-medium ${st.badge}`}>
                              <span className={`w-1.5 h-1.5 rounded-full ${st.dot}`} />
                              {st.label}
                            </span>
                            <span className="font-mono text-[11px] tabular-nums">
                              {new Date(proj.updated_at).toLocaleString("vi-VN")}
                            </span>
                          </div>
                        </div>
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        <Link
                          href={`/projects/${proj.id}`}
                          className="inline-flex items-center gap-1 px-3.5 py-1.5 rounded-full bg-studio-bg border border-studio-border hover:border-[#4F63D8] hover:text-[#4F63D8] text-xs font-medium transition-colors"
                        >
                          Mở Studio
                          <ArrowRight className="w-3.5 h-3.5" />
                        </Link>
                        <button
                          type="button"
                          onClick={() => handleDelete(proj.id, proj.title)}
                          title="Xóa dự án"
                          className="p-2 rounded-full border border-studio-border text-studio-ink-muted hover:text-rose-600 hover:border-rose-400 transition-colors"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>

        {/* Right 4-col: 6-Step Workflow Timeline + Active Brand Kits */}
        <div className="xl:col-span-4 space-y-6">
          {/* 6-Step Studio Timeline Card */}
          <div className="rounded-2xl bg-studio-surface border border-studio-border p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold">Quy trình 6 bước</h2>
              {latestProject && (
                <Link
                  href={`/projects/${latestProject.id}`}
                  className="text-xs font-medium text-studio-accent hover:underline"
                >
                  Mở gần nhất
                </Link>
              )}
            </div>

            <div className="space-y-2">
              {SIX_STAGES.map((stage, idx) => {
                const highlight = idx === 0;
                return (
                  <div key={stage.step} className="flex items-center gap-2.5">
                    <span className="w-6 text-[11px] font-mono text-studio-ink-muted text-right">
                      {idx + 1}
                    </span>
                    <div
                      className={`flex-1 px-3 py-2.5 rounded-xl flex items-center justify-between gap-2 ${
                        highlight
                          ? "bg-[#5D70E3] text-white shadow-sm"
                          : "bg-studio-muted/80 text-studio-ink"
                      }`}
                    >
                      <span className="text-xs font-semibold truncate">{stage.title}</span>
                      <CheckCircle2
                        className={`w-3.5 h-3.5 shrink-0 ${
                          highlight ? "text-white/90" : "text-studio-ink-muted/50"
                        }`}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Active Brand Kits Card */}
          <div className="rounded-2xl bg-studio-surface border border-studio-border p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold">Brand Kits đang hoạt động</h2>
              <Link href="/brand-kit" className="text-xs font-medium text-studio-accent hover:underline">
                Quản lý
              </Link>
            </div>

            {brandKits.length === 0 ? (
              <p className="text-xs text-studio-ink-muted">Chưa có Brand Kit nào.</p>
            ) : (
              <div className="space-y-2.5">
                {brandKits.map((kit) => (
                  <Link
                    key={kit.id}
                    href="/brand-kit"
                    className="p-3 rounded-xl bg-studio-muted/70 hover:bg-studio-muted flex items-center justify-between gap-3 transition-colors"
                  >
                    <div className="flex items-center gap-2.5 min-w-0">
                      <div className="flex -space-x-1.5 shrink-0">
                        <span
                          className="w-5 h-5 rounded-full border border-black/15"
                          style={{ backgroundColor: kit.bg_color }}
                        />
                        <span
                          className="w-5 h-5 rounded-full border border-black/15"
                          style={{ backgroundColor: kit.accent_color }}
                        />
                      </div>
                      <div className="min-w-0">
                        <div className="text-xs font-semibold truncate">{kit.shop_name}</div>
                        <div className="text-[11px] text-studio-ink-muted truncate">
                          {kit.tagline || kit.tone}
                        </div>
                      </div>
                    </div>
                    {kit.is_default && (
                      <span className="px-2 py-0.5 rounded-full bg-[#EEF2FF] dark:bg-blue-500/15 text-[#3B4C9E] dark:text-blue-300 text-[10px] font-medium shrink-0">
                        Mặc định
                      </span>
                    )}
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
