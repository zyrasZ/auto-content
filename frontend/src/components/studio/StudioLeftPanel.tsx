"use client";

import Link from "next/link";
import { CheckCircle2, Circle } from "lucide-react";
import { BrandKit, ProjectDetail, StudioStep } from "@/lib/creator-types";

export const STUDIO_STEPS: Array<{ id: StudioStep; num: number; label: string }> = [
  { id: "brief", num: 1, label: "Content Brief" },
  { id: "research_ideas", num: 2, label: "Nghiên cứu & Ý tưởng" },
  { id: "writing", num: 3, label: "Soạn nội dung" },
  { id: "media", num: 4, label: "Media & Prompt" },
  { id: "review", num: 5, label: "Kiểm tra & Xuất" },
  { id: "analytics", num: 6, label: "Analytics" },
];

export function StudioLeftPanel({
  project,
  brandKit,
  activeStep,
  onSelectStep,
  isAdvancedMode,
  onToggleAdvanced,
}: {
  project: ProjectDetail;
  brandKit: BrandKit | null;
  activeStep: StudioStep;
  onSelectStep: (s: StudioStep) => void;
  isAdvancedMode: boolean;
  onToggleAdvanced: (adv: boolean) => void;
}) {
  const isStepDone = (step: StudioStep) => {
    if (step === "brief") return Boolean(project.brief);
    if (step === "research_ideas") return project.ideas.some((i) => i.is_selected);
    if (step === "writing") return project.variants.length > 0;
    if (step === "media") return project.variants.some((v) => Boolean(v.image_plan || v.video_plan));
    if (step === "review") return project.status !== "draft";
    return false;
  };

  return (
    <aside className="w-full lg:w-[270px] shrink-0 border-r border-studio-border bg-studio-surface flex flex-col h-full overflow-y-auto p-3 space-y-5">
      {/* 6-Step Nav */}
      <div className="space-y-1">
        <div className="px-2 text-[10px] font-semibold uppercase tracking-wider text-studio-ink-muted mb-2">
          Quy trình 6 bước
        </div>
        {STUDIO_STEPS.map((s) => {
          const active = activeStep === s.id;
          const done = isStepDone(s.id);
          return (
            <button
              key={s.id}
              type="button"
              onClick={() => onSelectStep(s.id)}
              className={`w-full flex items-center gap-2.5 px-2.5 py-2 rounded-md text-xs font-medium transition-colors text-left ${
                active
                  ? "bg-studio-accent/15 text-studio-accent border border-studio-accent/30"
                  : "text-studio-ink-muted hover:text-studio-ink hover:bg-studio-muted/60"
              }`}
            >
              {done ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0" />
              ) : (
                <Circle className="w-4 h-4 opacity-50 shrink-0" />
              )}
              <span className="font-mono text-[11px] opacity-75">{s.num}.</span>
              <span className="truncate">{s.label}</span>
            </button>
          );
        })}
      </div>

      {/* Progressive Disclosure Switch */}
      <div className="pt-3 border-t border-studio-border space-y-2">
        <div className="text-[10px] font-semibold uppercase tracking-wider text-studio-ink-muted">
          Chế độ hiển thị
        </div>
        <div className="grid grid-cols-2 p-0.5 rounded-md border border-studio-border bg-studio-bg text-xs">
          <button
            type="button"
            onClick={() => onToggleAdvanced(false)}
            className={`py-1.5 rounded font-medium transition-colors ${
              !isAdvancedMode ? "bg-studio-muted text-studio-ink" : "text-studio-ink-muted"
            }`}
          >
            Cơ bản
          </button>
          <button
            type="button"
            onClick={() => onToggleAdvanced(true)}
            className={`py-1.5 rounded font-medium transition-colors ${
              isAdvancedMode ? "bg-studio-muted text-studio-ink" : "text-studio-ink-muted"
            }`}
          >
            Nâng cao
          </button>
        </div>
      </div>

      {/* Brief Snapshot */}
      <div className="pt-3 border-t border-studio-border space-y-1.5">
        <div className="text-[10px] font-semibold uppercase tracking-wider text-studio-ink-muted">
          Brief Snapshot
        </div>
        {project.brief ? (
          <div className="p-2.5 rounded-md border border-studio-border bg-studio-bg text-xs space-y-1">
            <div className="font-medium line-clamp-2">{project.brief.topic}</div>
            <div className="text-studio-ink-muted line-clamp-2">{project.brief.audience}</div>
            <div className="text-[11px] font-mono text-studio-accent uppercase">
              {project.brief.objective}
            </div>
          </div>
        ) : (
          <p className="text-xs text-studio-ink-muted">Chưa lưu Brief.</p>
        )}
      </div>

      {/* Active Brand Kit */}
      <div className="pt-3 border-t border-studio-border space-y-1.5">
        <div className="flex items-center justify-between">
          <span className="text-[10px] font-semibold uppercase tracking-wider text-studio-ink-muted">
            Brand Kit Đang Dùng
          </span>
          <Link href="/brand-kit" className="text-[11px] text-studio-accent hover:underline">
            Sửa
          </Link>
        </div>
        {brandKit ? (
          <div className="p-2.5 rounded-md border border-studio-border bg-studio-bg text-xs space-y-1.5">
            <div className="font-medium truncate">{brandKit.shop_name}</div>
            <div className="flex items-center gap-1.5">
              {[brandKit.bg_color, brandKit.text_color, brandKit.accent_color].map((hex, i) => (
                <span
                  key={i}
                  className="w-4 h-4 rounded-sm border border-studio-border"
                  style={{ backgroundColor: hex }}
                  title={hex}
                />
              ))}
              <span className="text-[10px] font-mono text-studio-ink-muted ml-1">
                {brandKit.accent_color}
              </span>
            </div>
          </div>
        ) : (
          <p className="text-xs text-studio-ink-muted">Chưa có Brand Kit mặc định.</p>
        )}
      </div>
    </aside>
  );
}
