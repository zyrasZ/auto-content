"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  Loader2,
  PanelLeftClose,
  PanelLeftOpen,
  PanelRightClose,
  PanelRightOpen,
} from "lucide-react";
import { creatorApi } from "@/lib/creator-api";
import { gsap, prefersReducedMotion, useGSAP } from "@/lib/gsap";
import {
  BrandKit,
  MetricSnapshotRead,
  Platform,
  ProjectDetail,
  ReviewRead,
  StudioStep,
  VariantRead,
} from "@/lib/creator-types";
import { STUDIO_STEPS, StudioLeftPanel } from "@/components/studio/StudioLeftPanel";
import { StudioRightPanel } from "@/components/studio/StudioRightPanel";
import { BriefForm } from "@/components/steps/BriefForm";
import { ResearchIdeasStep } from "@/components/steps/ResearchIdeasStep";
import { VariantWorkspace } from "@/components/steps/VariantWorkspace";
import { MediaPlanPanel } from "@/components/steps/MediaPlanPanel";
import { ReviewChecklistPanel } from "@/components/steps/ReviewChecklistPanel";
import { AnalyticsPanel } from "@/components/steps/AnalyticsPanel";

const LEFT_KEY = "studio_left_panel_open";
const RIGHT_KEY = "studio_right_panel_open";

export default function ProjectStudioPage() {
  const params = useParams<{ id: string }>();
  const projectId = params.id;

  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [brandKit, setBrandKit] = useState<BrandKit | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [activeStep, setActiveStep] = useState<StudioStep>("brief");
  const [activePlatform, setActivePlatform] = useState<Platform>("facebook");
  const [draftVariant, setDraftVariant] = useState<VariantRead | null>(null);
  const [latestReview, setLatestReview] = useState<ReviewRead | null>(null);
  const [latestSnapshot, setLatestSnapshot] = useState<MetricSnapshotRead | null>(null);

  const [leftOpen, setLeftOpen] = useState(true);
  const [rightOpen, setRightOpen] = useState(true);
  const [isAdvancedMode, setIsAdvancedMode] = useState(false);
  const [mobilePane, setMobilePane] = useState<"steps" | "editor" | "preview">("editor");
  const centerCanvasRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (loading || !project || prefersReducedMotion()) return;
      gsap.from("[data-gsap='step-panel']", {
        y: 12,
        autoAlpha: 0,
        duration: 0.28,
        ease: "power2.out",
        clearProps: "transform,opacity,visibility",
      });
    },
    { scope: centerCanvasRef, dependencies: [activeStep, activePlatform, loading], revertOnUpdate: true }
  );

  useEffect(() => {
    try {
      const l = localStorage.getItem(LEFT_KEY);
      const r = localStorage.getItem(RIGHT_KEY);
      if (l !== null) setLeftOpen(l === "1");
      if (r !== null) setRightOpen(r === "1");
    } catch {
      // ignore
    }
  }, []);

  const toggleLeft = () => {
    setLeftOpen((prev) => {
      const next = !prev;
      try {
        localStorage.setItem(LEFT_KEY, next ? "1" : "0");
      } catch {
        // ignore
      }
      return next;
    });
  };

  const toggleRight = () => {
    setRightOpen((prev) => {
      const next = !prev;
      try {
        localStorage.setItem(RIGHT_KEY, next ? "1" : "0");
      } catch {
        // ignore
      }
      return next;
    });
  };

  const loadStudio = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [proj, kits] = await Promise.all([
        creatorApi.getProject(projectId),
        creatorApi.listBrandKits(),
      ]);
      setProject(proj);
      const defKit = kits.find((k) => k.is_default) || kits[0] || null;
      setBrandKit(defKit);

      const firstPlat = (proj.variants[0]?.platform || proj.platforms[0] || "facebook") as Platform;
      setActivePlatform(firstPlat);
      if (proj.variants.length > 0) {
        setActiveStep("writing");
      } else if (proj.brief) {
        setActiveStep("research_ideas");
      } else {
        setActiveStep("brief");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể khởi tạo Creator Studio.");
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadStudio();
  }, [loadStudio]);

  const activeVariant = useMemo(() => {
    if (!project) return null;
    return (
      project.variants.find((v) => v.platform === activePlatform) || project.variants[0] || null
    );
  }, [project, activePlatform]);

  useEffect(() => {
    setDraftVariant(activeVariant);
    setLatestReview(activeVariant?.reviews?.[0] || null);
  }, [activeVariant]);

  const handleVariantUpdate = useCallback((updated: VariantRead) => {
    setProject((prev) => {
      if (!prev) return prev;
      const exists = prev.variants.some((v) => v.id === updated.id);
      const nextVariants = exists
        ? prev.variants.map((v) => (v.id === updated.id ? updated : v))
        : [...prev.variants, updated];
      return { ...prev, variants: nextVariants };
    });
    setDraftVariant(updated);
  }, []);

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center p-10 text-sm text-studio-ink-muted gap-2">
        <Loader2 className="w-4 h-4 animate-spin" />
        Đang khởi tạo Creator Studio...
      </div>
    );
  }

  if (error || !project) {
    return (
      <div className="p-8 max-w-xl mx-auto space-y-4">
        <div role="alert" className="p-4 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-sm">
          {error || "Không tìm thấy dự án."}
        </div>
        <Link
          href="/projects"
          className="inline-flex items-center gap-1.5 px-3 py-2 rounded-md border border-studio-border text-sm"
        >
          <ArrowLeft className="w-4 h-4" />
          Quay lại Workspace
        </Link>
      </div>
    );
  }

  const availablePlatforms = (
    project.brief?.platforms || project.platforms || ["facebook"]
  ) as Platform[];

  return (
    <div className="flex-1 min-h-0 flex flex-col">
      {/* Studio Top Bar (56px) */}
      <div className="h-14 shrink-0 px-3 border-b border-studio-border bg-studio-surface flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <button
            type="button"
            onClick={toggleLeft}
            className="hidden lg:inline-flex p-1.5 rounded hover:bg-studio-muted text-studio-ink-muted"
            title={leftOpen ? "Thu gọn thanh bước" : "Mở thanh bước"}
          >
            {leftOpen ? <PanelLeftClose className="w-4 h-4" /> : <PanelLeftOpen className="w-4 h-4" />}
          </button>
          <Link
            href="/projects"
            className="inline-flex items-center gap-1 text-xs text-studio-ink-muted hover:text-studio-ink shrink-0"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Workspace
          </Link>
          <span className="text-studio-border">/</span>
          <h1 className="text-sm font-semibold truncate">{project.title}</h1>
        </div>

        {/* Horizontal WizardStepper when Left Panel is collapsed */}
        {!leftOpen && (
          <div className="hidden xl:flex items-center gap-1">
            {STUDIO_STEPS.map((s) => (
              <button
                key={s.id}
                type="button"
                onClick={() => setActiveStep(s.id)}
                className={`px-2 py-1 rounded text-[11px] font-medium ${
                  activeStep === s.id
                    ? "bg-studio-accent text-white"
                    : "text-studio-ink-muted hover:bg-studio-muted"
                }`}
              >
                {s.num}. {s.label}
              </button>
            ))}
          </div>
        )}

        <div className="flex items-center gap-2 shrink-0">
          {/* Synchronized Platform Switcher */}
          <div className="inline-flex rounded-md border border-studio-border bg-studio-bg p-0.5 text-xs">
            {availablePlatforms.map((plat) => (
              <button
                key={plat}
                type="button"
                onClick={() => setActivePlatform(plat)}
                className={`px-2.5 py-1 rounded font-medium capitalize transition-colors ${
                  activePlatform === plat
                    ? "bg-studio-accent text-white"
                    : "text-studio-ink-muted hover:text-studio-ink"
                }`}
              >
                {plat}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={toggleRight}
            className="hidden lg:inline-flex items-center gap-1 px-2 py-1.5 rounded border border-studio-border hover:bg-studio-muted text-xs text-studio-ink-muted"
            title={rightOpen ? "Ẩn Preview & AI" : "Hiện Preview & AI"}
          >
            {rightOpen ? <PanelRightClose className="w-4 h-4" /> : <PanelRightOpen className="w-4 h-4" />}
            <span className="hidden xl:inline">AI</span>
          </button>
        </div>
      </div>

      {/* Mobile <1024px 3-Pane Tab Bar */}
      <div className="lg:hidden grid grid-cols-3 border-b border-studio-border bg-studio-surface text-xs">
        {[
          { id: "steps" as const, label: "1. Quy trình" },
          { id: "editor" as const, label: "2. Soạn thảo" },
          { id: "preview" as const, label: "3. Preview & AI" },
        ].map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setMobilePane(tab.id)}
            className={`py-2.5 font-medium border-b-2 transition-colors ${
              mobilePane === tab.id
                ? "border-studio-accent text-studio-accent"
                : "border-transparent text-studio-ink-muted"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* 3-Panel Studio Body */}
      <div className="flex-1 min-h-0 flex overflow-hidden">
        {/* Left Panel */}
        <div className={`${mobilePane === "steps" ? "block w-full lg:w-auto" : "hidden"} ${leftOpen ? "lg:block" : "lg:hidden"}`}>
          <StudioLeftPanel
            project={project}
            brandKit={brandKit}
            activeStep={activeStep}
            onSelectStep={(s) => {
              setActiveStep(s);
              setMobilePane("editor");
            }}
            isAdvancedMode={isAdvancedMode}
            onToggleAdvanced={setIsAdvancedMode}
          />
        </div>

        {/* Center Editorial Canvas */}
        <div
          ref={centerCanvasRef}
          className={`flex-1 min-w-0 overflow-y-auto p-4 md:p-8 ${
            mobilePane === "editor" ? "block" : "hidden lg:block"
          }`}
        >
          <div data-gsap="step-panel" className="max-w-3xl mx-auto">
            {activeStep === "brief" && (
              <BriefForm
                project={project}
                brandKit={brandKit}
                isAdvancedMode={isAdvancedMode}
                onSaved={(brief, advance) => {
                  setProject((prev) =>
                    prev ? { ...prev, brief, platforms: brief.platforms } : prev
                  );
                  if (advance) setActiveStep("research_ideas");
                }}
              />
            )}

            {activeStep === "research_ideas" && (
              <ResearchIdeasStep
                project={project}
                onResearchUpdated={(brief) =>
                  setProject((prev) => (prev ? { ...prev, brief } : prev))
                }
                onIdeasUpdated={(ideas) =>
                  setProject((prev) => (prev ? { ...prev, ideas } : prev))
                }
                onVariantsGenerated={(variants) => {
                  setProject((prev) => (prev ? { ...prev, variants } : prev));
                  if (variants[0]) setActivePlatform(variants[0].platform);
                  setActiveStep("writing");
                }}
              />
            )}

            {activeStep === "writing" && (
              <VariantWorkspace
                variant={activeVariant}
                isAdvancedMode={isAdvancedMode}
                onDraftChange={setDraftVariant}
                onVariantSaved={handleVariantUpdate}
                onNextStep={() => setActiveStep("media")}
              />
            )}

            {activeStep === "media" && (
              <MediaPlanPanel
                variant={activeVariant}
                topic={project.brief?.topic || project.title}
                brandKit={brandKit}
                isAdvancedMode={isAdvancedMode}
                onDraftChange={setDraftVariant}
                onVariantSaved={handleVariantUpdate}
                onNextStep={() => setActiveStep("review")}
              />
            )}

            {activeStep === "review" && (
              <ReviewChecklistPanel
                variant={activeVariant}
                latestReview={latestReview}
                onReviewCreated={(rev) => {
                  setLatestReview(rev);
                  if (activeVariant) {
                    handleVariantUpdate({
                      ...activeVariant,
                      reviews: [rev, ...activeVariant.reviews],
                    });
                  }
                }}
                onVariantUpdated={handleVariantUpdate}
                onNextStep={() => setActiveStep("analytics")}
              />
            )}

            {activeStep === "analytics" && (
              <AnalyticsPanel
                variant={activeVariant}
                isAdvancedMode={isAdvancedMode}
                onLatestSnapshot={setLatestSnapshot}
              />
            )}
          </div>
        </div>

        {/* Right Panel */}
        <div className={`${mobilePane === "preview" ? "block w-full lg:w-auto" : "hidden"} ${rightOpen ? "lg:block" : "lg:hidden"}`}>
          <StudioRightPanel
            draftVariant={draftVariant}
            brandKit={brandKit}
            latestReview={latestReview}
            latestSnapshot={latestSnapshot}
          />
        </div>
      </div>
    </div>
  );
}
