"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  FolderKanban,
  ImageIcon,
  Layers,
  Loader2,
  Moon,
  Palette,
  PanelLeftClose,
  PanelLeftOpen,
  RotateCcw,
  Sparkles,
  Sun,
  Trash2,
} from "lucide-react";
import { PROJECTS_CHANGED_EVENT, creatorApi } from "@/lib/creator-api";
import { HealthStatus, ProjectListItem, ProjectStatus } from "@/lib/creator-types";
import { gsap, prefersReducedMotion, useGSAP } from "@/lib/gsap";

const RAIL_KEY = "autocontent_rail_collapsed";
const THEME_KEY = "autocontent_theme";

const NAV_ITEMS = [
  { href: "/projects", label: "Workspace", shortcut: "1", icon: FolderKanban },
  { href: "/brand-kit", label: "Brand Kit", shortcut: "2", icon: Palette },
  { href: "/image-tools", label: "Media Studio", shortcut: "3", icon: ImageIcon },
];

const STATUS_DOT: Record<ProjectStatus, string> = {
  draft: "bg-amber-400",
  ready: "bg-sky-400",
  published_manual: "bg-emerald-400",
};

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const isStudio = pathname.startsWith("/projects/") && pathname !== "/projects";

  const [collapsed, setCollapsed] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">("light");
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [recentProjects, setRecentProjects] = useState<ProjectListItem[]>([]);
  const [wakingUp, setWakingUp] = useState(false);
  const [demoBusy, setDemoBusy] = useState(false);

  const shellRef = useRef<HTMLDivElement>(null);
  const panelRef = useRef<HTMLDivElement>(null);

  // Entrance & collapse/route GSAP animations
  useGSAP(
    () => {
      if (prefersReducedMotion()) return;
      if (!collapsed && panelRef.current) {
        gsap.from(panelRef.current, {
          x: -14,
          autoAlpha: 0,
          duration: 0.24,
          ease: "power2.out",
          clearProps: "transform,opacity,visibility",
        });
      }
      gsap.from("[data-gsap='nav-item']", {
        x: -8,
        autoAlpha: 0,
        duration: 0.28,
        stagger: 0.04,
        ease: "power2.out",
        clearProps: "transform,opacity,visibility",
      });
    },
    { scope: shellRef, dependencies: [collapsed], revertOnUpdate: true }
  );

  // Subtle highlight glide when active route changes
  useGSAP(
    () => {
      if (prefersReducedMotion()) return;
      gsap.from("[data-gsap='nav-active']", {
        x: -6,
        duration: 0.22,
        ease: "power2.out",
        clearProps: "transform",
      });
    },
    { scope: shellRef, dependencies: [pathname], revertOnUpdate: true }
  );

  useEffect(() => {
    try {
      setCollapsed(localStorage.getItem(RAIL_KEY) === "1");
      setTheme(localStorage.getItem(THEME_KEY) === "dark" ? "dark" : "light");
    } catch {
      // ignore
    }

    let cancelled = false;
    const timer = setTimeout(() => {
      if (!cancelled) setWakingUp(true);
    }, 1800);

    creatorApi
      .getHealth()
      .then((h) => {
        if (!cancelled) {
          setHealth(h);
          setWakingUp(false);
        }
      })
      .catch(() => {
        if (!cancelled) setWakingUp(false);
      })
      .finally(() => clearTimeout(timer));

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, []);

  const refreshRecentProjects = useCallback(() => {
    creatorApi
      .listProjects()
      .then((list) => setRecentProjects(list))
      .catch(() => {
        // ignore if backend waking up
      });
  }, []);

  // Refresh recent projects on route transitions & live project create/delete events
  useEffect(() => {
    refreshRecentProjects();
  }, [pathname, refreshRecentProjects]);

  useEffect(() => {
    window.addEventListener(PROJECTS_CHANGED_EVENT, refreshRecentProjects);
    return () => window.removeEventListener(PROJECTS_CHANGED_EVENT, refreshRecentProjects);
  }, [refreshRecentProjects]);

  const handleDeleteRecent = async (e: React.MouseEvent, proj: ProjectListItem) => {
    e.preventDefault();
    e.stopPropagation();
    if (!window.confirm(`Xóa dự án "${proj.title}"?`)) return;
    setRecentProjects((prev) => prev.filter((p) => p.id !== proj.id));
    try {
      await creatorApi.deleteProject(proj.id);
      if (pathname === `/projects/${proj.id}`) {
        router.push("/projects");
      }
    } catch {
      refreshRecentProjects();
    }
  };

  const toggleCollapsed = useCallback(() => {
    setCollapsed((prev) => {
      const next = !prev;
      try {
        localStorage.setItem(RAIL_KEY, next ? "1" : "0");
      } catch {
        // ignore
      }
      return next;
    });
  }, []);

  // Keyboard shortcuts: Alt+1/2/3 to switch sections, Alt+[ to toggle sidebar
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (!e.altKey) return;
      if (e.key === "1") {
        e.preventDefault();
        router.push("/projects");
      } else if (e.key === "2") {
        e.preventDefault();
        router.push("/brand-kit");
      } else if (e.key === "3") {
        e.preventDefault();
        router.push("/image-tools");
      } else if (e.key === "[") {
        e.preventDefault();
        toggleCollapsed();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [router, toggleCollapsed]);

  const toggleTheme = () => {
    setTheme((prev) => {
      const next = prev === "dark" ? "light" : "dark";
      document.documentElement.classList.toggle("dark", next === "dark");
      try {
        localStorage.setItem(THEME_KEY, next);
      } catch {
        // ignore
      }
      return next;
    });
  };

  const handleCreateDemoSample = async () => {
    setDemoBusy(true);
    try {
      const proj = await creatorApi.createDemoProject();
      router.push(`/projects/${proj.id}`);
    } finally {
      setDemoBusy(false);
    }
  };

  const handleResetDemo = async () => {
    if (!window.confirm("Khôi phục dữ liệu mẫu sạch cho phiên khách hiện tại?")) return;
    setDemoBusy(true);
    try {
      await creatorApi.resetDemo();
      router.push("/projects");
      router.refresh();
      window.location.reload();
    } finally {
      setDemoBusy(false);
    }
  };

  return (
    <div ref={shellRef} className="min-h-screen flex bg-studio-bg text-studio-ink">
      {/* Dual-Layer Cobalt & Periwinkle Desktop Sidebar */}
      <aside className="hidden lg:flex shrink-0 shadow-[4px_0_24px_rgba(37,51,125,0.12)] z-20 select-none">
        {/* Left Periwinkle Utility & Collapsed Rail */}
        <div className="w-14 bg-[#5D70E3] dark:bg-[#2c3a8c] text-white flex flex-col items-center py-4 gap-2.5">
          <Link
            href="/projects"
            title="AutoContent Studio"
            className="w-9 h-9 rounded-xl bg-white/20 hover:bg-white/30 grid place-items-center transition-all hover:scale-105"
          >
            <Layers className="w-4 h-4" />
          </Link>

          <div className="w-6 h-px bg-white/20 my-0.5" />

          {/* Show nav icons here only when expanded panel is collapsed (zero duplicate icons!) */}
          {collapsed ? (
            NAV_ITEMS.map((item) => {
              const active =
                item.href === "/projects"
                  ? pathname === "/projects" || pathname.startsWith("/projects/")
                  : pathname.startsWith(item.href);
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  title={`${item.label} (Alt+${item.shortcut})`}
                  className={`group relative w-9 h-9 rounded-xl grid place-items-center transition-all ${
                    active
                      ? "bg-white text-[#39489B] shadow-sm scale-105"
                      : "text-white/85 hover:bg-white/15 hover:text-white"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span className="pointer-events-none absolute left-12 px-2.5 py-1 rounded-lg bg-[#1e2433] text-white text-[11px] font-medium whitespace-nowrap opacity-0 translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all shadow-lg z-50">
                    {item.label}
                  </span>
                </Link>
              );
            })
          ) : (
            <button
              type="button"
              onClick={handleCreateDemoSample}
              disabled={demoBusy}
              title="Tạo nhanh bài mẫu 6 bước"
              className="group relative w-9 h-9 rounded-xl text-white/85 hover:bg-white/15 hover:text-white grid place-items-center transition-all disabled:opacity-50"
            >
              {demoBusy ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Sparkles className="w-4 h-4" />
              )}
              <span className="pointer-events-none absolute left-12 px-2.5 py-1 rounded-lg bg-[#1e2433] text-white text-[11px] font-medium whitespace-nowrap opacity-0 translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all shadow-lg z-50">
                Tạo bài mẫu
              </span>
            </button>
          )}

          {/* Keep bottom controls above the bottom-left corner so dev badges never overlap */}
          <div className="mt-auto mb-10 flex flex-col items-center gap-2">
            <button
              type="button"
              onClick={toggleTheme}
              title={theme === "dark" ? "Chuyển sang Light Mode" : "Chuyển sang Dark Mode"}
              className="w-9 h-9 rounded-xl text-white/85 hover:bg-white/15 hover:text-white grid place-items-center transition-colors"
            >
              {theme === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            <button
              type="button"
              onClick={toggleCollapsed}
              title={collapsed ? "Mở rộng sidebar (Alt+[)" : "Thu gọn sidebar (Alt+[)"}
              className="w-9 h-9 rounded-xl text-white/85 hover:bg-white/15 hover:text-white grid place-items-center transition-colors"
            >
              {collapsed ? (
                <PanelLeftOpen className="w-4 h-4" />
              ) : (
                <PanelLeftClose className="w-4 h-4" />
              )}
            </button>
          </div>
        </div>

        {/* Main Deep Indigo Navigation Panel */}
        {!collapsed && (
          <div
            ref={panelRef}
            className="w-[214px] bg-[#3B4C9E] dark:bg-[#1b2459] text-white flex flex-col py-4 pl-3"
          >
            {/* Brand Header + Quick Collapse */}
            <div className="pl-3 pr-3 mb-6 flex items-center justify-between">
              <Link href="/projects" className="font-bold text-base tracking-tight hover:opacity-90">
                AutoContent
              </Link>
              <button
                type="button"
                onClick={toggleCollapsed}
                title="Thu gọn (Alt+[)"
                className="p-1 rounded-lg text-white/60 hover:text-white hover:bg-white/10 transition-colors"
              >
                <PanelLeftClose className="w-3.5 h-3.5" />
              </button>
            </div>

            {/* Primary Navigation */}
            <nav className="space-y-1">
              {NAV_ITEMS.map((item) => {
                const active =
                  item.href === "/projects"
                    ? pathname === "/projects" || pathname.startsWith("/projects/")
                    : pathname.startsWith(item.href);
                const Icon = item.icon;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    data-gsap={active ? "nav-active" : "nav-item"}
                    className={`group flex items-center justify-between pl-3.5 pr-3 py-2.5 text-sm font-medium transition-all ${
                      active
                        ? "bg-studio-bg text-[#3B4C9E] dark:text-white rounded-l-full shadow-sm font-semibold"
                        : "text-white/80 hover:text-white hover:bg-white/10 hover:translate-x-0.5 rounded-l-full"
                    }`}
                  >
                    <span className="flex items-center gap-2.5 min-w-0">
                      <Icon className="w-4 h-4 shrink-0" />
                      <span className="truncate">{item.label}</span>
                    </span>
                    <span
                      className={`text-[10px] font-mono tabular-nums px-1.5 py-0.5 rounded-full ${
                        active
                          ? "bg-[#3B4C9E]/10 dark:bg-white/15 text-[#3B4C9E] dark:text-white"
                          : "text-white/45 group-hover:text-white/80"
                      }`}
                    >
                      {item.href === "/projects" && recentProjects.length > 0
                        ? recentProjects.length
                        : `⌥${item.shortcut}`}
                    </span>
                  </Link>
                );
              })}
            </nav>

            {/* Recent Campaigns Quick-Jump */}
            {recentProjects.length > 0 && (
              <div className="mt-7 pr-3 space-y-2 flex-1 min-h-0 overflow-y-auto">
                <div className="px-2 flex items-center justify-between text-[10px] font-semibold uppercase tracking-wider text-white/50">
                  <span>Gần đây</span>
                  <Link href="/projects" className="hover:text-white/90">
                    Tất cả
                  </Link>
                </div>
                <div className="space-y-1">
                  {recentProjects.slice(0, 4).map((proj) => {
                    const isCurrent = pathname === `/projects/${proj.id}`;
                    return (
                      <div
                        key={proj.id}
                        className={`group flex items-center justify-between gap-1 px-2.5 py-1.5 rounded-xl text-xs transition-all ${
                          isCurrent
                            ? "bg-white/20 text-white font-medium"
                            : "text-white/75 hover:bg-white/10 hover:text-white"
                        }`}
                      >
                        <Link
                          href={`/projects/${proj.id}`}
                          title={proj.title}
                          className="flex items-center gap-2 min-w-0 flex-1 py-0.5"
                        >
                          <span
                            className={`w-1.5 h-1.5 rounded-full shrink-0 ${
                              STATUS_DOT[proj.status] || STATUS_DOT.draft
                            }`}
                          />
                          <span className="truncate">{proj.title}</span>
                        </Link>
                        <button
                          type="button"
                          onClick={(e) => handleDeleteRecent(e, proj)}
                          title={`Xóa ${proj.title}`}
                          className="p-1 rounded-lg opacity-0 group-hover:opacity-100 text-white/70 hover:text-rose-200 hover:bg-white/10 shrink-0 transition-all"
                        >
                          <Trash2 className="w-3 h-3" />
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Bottom Utility */}
            <div className="mt-auto pr-3 pt-3 border-t border-white/15">
              <button
                type="button"
                onClick={handleResetDemo}
                disabled={demoBusy}
                className="w-full flex items-center gap-2 px-3 py-2 rounded-xl text-xs font-medium text-white/80 hover:text-white hover:bg-white/10 transition-colors disabled:opacity-50"
              >
                {demoBusy ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <RotateCcw className="w-3.5 h-3.5" />
                )}
                <span>Reset Demo</span>
              </button>
            </div>
          </div>
        )}
      </aside>

      {/* Main Column */}
      <div className={`flex-1 min-w-0 flex flex-col ${isStudio ? "md:h-screen md:overflow-hidden" : ""}`}>
        {/* Clean Top Utility Header Bar */}
        <div className="bg-studio-surface/80 backdrop-blur border-b border-studio-border px-4 md:px-7 py-2.5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2 flex-wrap text-xs">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#EEF2FF] dark:bg-blue-500/15 text-[#3B4C9E] dark:text-blue-300 font-medium">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
              Guest Sandbox
            </span>
            {health && (
              <span
                className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-mono tabular-nums ${
                  health.gemini_configured
                    ? "bg-blue-50 dark:bg-blue-500/15 text-blue-700 dark:text-blue-300"
                    : "bg-amber-50 dark:bg-amber-500/15 text-amber-700 dark:text-amber-300"
                }`}
              >
                {health.gemini_configured ? "Gemini Live" : "Mock"} · {health.daily_ai_used}/
                {health.daily_ai_limit}
              </span>
            )}
            {wakingUp && (
              <span className="inline-flex items-center gap-1.5 text-amber-700 dark:text-amber-300">
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                Đang kết nối...
              </span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleCreateDemoSample}
              disabled={demoBusy}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-[#4F63D8] text-white text-xs font-medium shadow-sm hover:opacity-95 transition-opacity disabled:opacity-50"
            >
              <Sparkles className="w-3.5 h-3.5" />
              Tạo bài mẫu
            </button>
            <button
              type="button"
              onClick={handleResetDemo}
              disabled={demoBusy}
              className="lg:hidden inline-flex items-center gap-1 px-2.5 py-1.5 rounded-full border border-studio-border bg-studio-surface text-xs"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Reset
            </button>
            <div className="hidden sm:flex items-center gap-2 pl-2 ml-1 border-l border-studio-border">
              <span className="w-7 h-7 rounded-full bg-[#3B4C9E] text-white grid place-items-center text-[11px] font-semibold">
                GC
              </span>
              <span className="text-xs font-medium">Guest</span>
            </div>
          </div>
        </div>

        {/* Mobile Top Navigation */}
        <header className="lg:hidden border-b border-studio-border bg-studio-surface px-3 py-2 flex items-center justify-between gap-2 overflow-x-auto">
          <div className="flex items-center gap-1.5">
            {NAV_ITEMS.map((item) => {
              const active =
                item.href === "/projects"
                  ? pathname === "/projects" || pathname.startsWith("/projects/")
                  : pathname.startsWith(item.href);
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap ${
                    active
                      ? "bg-[#3B4C9E] text-white"
                      : "text-studio-ink-muted hover:bg-studio-muted"
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </div>
          <button
            type="button"
            onClick={toggleTheme}
            className="p-1.5 rounded-full border border-studio-border text-studio-ink-muted"
            aria-label="Đổi giao diện Sáng/Tối"
          >
            {theme === "dark" ? <Sun className="w-3.5 h-3.5" /> : <Moon className="w-3.5 h-3.5" />}
          </button>
        </header>

        <main
          className={
            isStudio
              ? "flex-1 min-h-0 flex flex-col"
              : "flex-1 w-full max-w-[1280px] mx-auto p-4 md:p-7"
          }
        >
          {children}
        </main>
      </div>
    </div>
  );
}
