"use client";

import { useState } from "react";
import { ArrowRight, CheckCircle2, Lightbulb, Loader2, Search, Sparkles } from "lucide-react";
import { ApiClientError, creatorApi } from "@/lib/creator-api";
import {
  BriefRead,
  FORMULA_OPTIONS,
  Formula,
  IdeaRead,
  ProjectDetail,
  VariantRead,
} from "@/lib/creator-types";

export function ResearchIdeasStep({
  project,
  onResearchUpdated,
  onIdeasUpdated,
  onVariantsGenerated,
}: {
  project: ProjectDetail;
  onResearchUpdated: (brief: BriefRead) => void;
  onIdeasUpdated: (ideas: IdeaRead[]) => void;
  onVariantsGenerated: (variants: VariantRead[]) => void;
}) {
  const [busyAction, setBusyAction] = useState<"research" | "ideas" | "variants" | null>(null);
  const [formula, setFormula] = useState<Formula>("pas");
  const [overwriteExisting, setOverwriteExisting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const research = project.brief?.research_summary;
  const selectedIdea = project.ideas.find((i) => i.is_selected) || null;

  const handleRunResearch = async () => {
    setBusyAction("research");
    setError(null);
    try {
      const updated = await creatorApi.runResearch(project.id);
      onResearchUpdated(updated);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể chạy phân tích đối tượng.");
    } finally {
      setBusyAction(null);
    }
  };

  const handleGenerateIdeas = async () => {
    setBusyAction("ideas");
    setError(null);
    try {
      const ideas = await creatorApi.generateIdeas(project.id);
      onIdeasUpdated(ideas);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể gợi ý ý tưởng.");
    } finally {
      setBusyAction(null);
    }
  };

  const handleSelectIdea = async (ideaId: string) => {
    setError(null);
    try {
      const updated = await creatorApi.selectIdea(project.id, ideaId);
      onIdeasUpdated(updated);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể chọn ý tưởng.");
    }
  };

  const handleGenerateVariants = async () => {
    setBusyAction("variants");
    setError(null);
    try {
      const variants = await creatorApi.generateVariants(project.id, {
        idea_id: selectedIdea?.id || null,
        formula,
        overwrite_existing: overwriteExisting,
      });
      onVariantsGenerated(variants);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể tạo bản nháp.");
    } finally {
      setBusyAction(null);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold tracking-tight">Bước 2: Nghiên cứu &amp; Ý tưởng</h2>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-xs">
          {error}
        </div>
      )}

      {/* Audience Research Section */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <div className="flex items-center gap-2 text-sm font-semibold">
            <Search className="w-4 h-4 text-studio-accent" />
            Phân tích đối tượng (Audience Research)
          </div>
          <button
            type="button"
            disabled={busyAction !== null}
            onClick={handleRunResearch}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
          >
            {busyAction === "research" && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
            {research ? "Phân tích lại" : "Phân tích đối tượng"}
          </button>
        </div>

        {research ? (
          <div className="space-y-2.5 text-xs">
            <p className="leading-relaxed">{research.audienceSummary}</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div className="p-3 rounded bg-studio-bg border border-studio-border">
                <div className="font-semibold mb-1 text-studio-ink-muted">Pain Points</div>
                <ul className="list-disc pl-4 space-y-1">
                  {research.painPoints.map((pt, i) => (
                    <li key={i}>{pt}</li>
                  ))}
                </ul>
              </div>
              <div className="p-3 rounded bg-studio-bg border border-studio-border">
                <div className="font-semibold mb-1 text-studio-ink-muted">Cơ hội nội dung</div>
                <ul className="list-disc pl-4 space-y-1">
                  {research.contentOpportunities.map((op, i) => (
                    <li key={i}>{op}</li>
                  ))}
                </ul>
              </div>
            </div>
            {research.assumedInsights.length > 0 && (
              <div className="p-2.5 rounded-lg border border-amber-500/30 bg-amber-50 dark:bg-amber-500/10 text-amber-800 dark:text-amber-300 space-y-1">
                {research.assumedInsights.map((ins, i) => (
                  <p key={i}>{ins}</p>
                ))}
              </div>
            )}
          </div>
        ) : (
          <p className="text-xs text-studio-ink-muted">
            Nhấn &ldquo;Phân tích đối tượng&rdquo; để tổng hợp pain points và giả định insight từ Brief.
          </p>
        )}
      </div>

      {/* Ideas Grid */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <div className="flex items-center gap-2 text-sm font-semibold">
            <Lightbulb className="w-4 h-4 text-studio-accent" />
            Góc ý tưởng ({project.ideas.length})
          </div>
          <button
            type="button"
            disabled={busyAction !== null}
            onClick={handleGenerateIdeas}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
          >
            {busyAction === "ideas" && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
            Gợi ý 3–5 ý tưởng
          </button>
        </div>

        {project.ideas.length === 0 ? (
          <div className="p-6 rounded border border-dashed border-studio-border text-center text-xs text-studio-ink-muted">
            Chưa có ý tưởng nào. Hãy bấm &ldquo;Gợi ý 3–5 ý tưởng&rdquo; (ý tưởng đã chọn sẽ luôn được giữ lại khi tạo mới).
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-2.5">
            {project.ideas.map((idea) => (
              <button
                key={idea.id}
                type="button"
                onClick={() => handleSelectIdea(idea.id)}
                className={`p-3.5 rounded-md border text-left transition-colors space-y-1.5 ${
                  idea.is_selected
                    ? "border-studio-accent bg-studio-accent/10"
                    : "border-studio-border bg-studio-bg hover:bg-studio-muted/50"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-sm">{idea.title}</span>
                  <div className="flex items-center gap-1.5 shrink-0">
                    {idea.is_mock && (
                      <span className="px-1.5 py-0.5 rounded text-[10px] font-mono border border-amber-500/30 bg-amber-50 dark:bg-amber-500/10 text-amber-700 dark:text-amber-400">
                        Template/Mock
                      </span>
                    )}
                    {idea.is_selected && <CheckCircle2 className="w-4 h-4 text-studio-accent" />}
                  </div>
                </div>
                <p className="text-xs text-studio-ink-muted">
                  <span className="font-medium text-studio-ink">Hook:</span> {idea.hook}
                </p>
                <p className="text-xs text-studio-ink-muted">
                  <span className="font-medium text-studio-ink">Góc tiếp cận:</span> {idea.angle}
                </p>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Formula & Variant Generation */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
        <div className="text-sm font-semibold">Khởi tạo bản nháp đa nền tảng</div>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-2">
          {FORMULA_OPTIONS.map((f) => (
            <button
              key={f.value}
              type="button"
              onClick={() => setFormula(f.value)}
              className={`p-2 rounded border text-left transition-colors ${
                formula === f.value
                  ? "border-studio-accent bg-studio-accent/10"
                  : "border-studio-border bg-studio-bg hover:bg-studio-muted/40"
              }`}
            >
              <div className="text-xs font-semibold">{f.label}</div>
              <div className="text-[10px] text-studio-ink-muted mt-0.5 line-clamp-2">{f.desc}</div>
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
          <label className="flex items-center gap-2 text-xs text-studio-ink-muted cursor-pointer">
            <input
              type="checkbox"
              checked={overwriteExisting}
              onChange={(e) => setOverwriteExisting(e.target.checked)}
              className="accent-blue-600"
            />
            Ghi đè bản nháp đã có (tự động lưu snapshot trước khi ghi đè)
          </label>
          <button
            type="button"
            disabled={busyAction !== null}
            onClick={handleGenerateVariants}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90 disabled:opacity-50"
          >
            {busyAction === "variants" ? (
              <Loader2 className="w-3.5 h-3.5 animate-spin" />
            ) : (
              <Sparkles className="w-3.5 h-3.5" />
            )}
            Tạo bài viết &amp; Sang Bước 3
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
}
