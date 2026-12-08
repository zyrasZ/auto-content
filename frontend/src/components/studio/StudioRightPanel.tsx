"use client";

import { useState } from "react";
import { ShieldCheck, Sparkles } from "lucide-react";
import { BrandKit, MetricSnapshotRead, ReviewRead, VariantRead } from "@/lib/creator-types";
import { PlatformPreview } from "./PlatformPreview";

export function StudioRightPanel({
  draftVariant,
  brandKit,
  latestReview,
  latestSnapshot,
}: {
  draftVariant: VariantRead | null;
  brandKit: BrandKit | null;
  latestReview: ReviewRead | null;
  latestSnapshot: MetricSnapshotRead | null;
}) {
  const [tab, setTab] = useState<"preview" | "ai">("preview");

  return (
    <aside className="w-full lg:w-[360px] shrink-0 border-l border-studio-border bg-studio-surface flex flex-col h-full overflow-hidden">
      <div className="p-2 border-b border-studio-border grid grid-cols-2 gap-1 bg-studio-bg">
        <button
          type="button"
          onClick={() => setTab("preview")}
          className={`py-1.5 rounded text-xs font-medium transition-colors ${
            tab === "preview"
              ? "bg-studio-surface text-studio-ink border border-studio-border"
              : "text-studio-ink-muted hover:text-studio-ink"
          }`}
        >
          Live Preview
        </button>
        <button
          type="button"
          onClick={() => setTab("ai")}
          className={`py-1.5 rounded text-xs font-medium transition-colors ${
            tab === "ai"
              ? "bg-studio-surface text-studio-ink border border-studio-border"
              : "text-studio-ink-muted hover:text-studio-ink"
          }`}
        >
          AI &amp; Tối ưu
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-3.5 space-y-4">
        {tab === "preview" ? (
          <PlatformPreview variant={draftVariant} brandKit={brandKit} />
        ) : (
          <div className="space-y-4 text-xs">
            {/* Brand Guardrails */}
            <div className="p-3 rounded-md border border-studio-border bg-studio-bg space-y-1.5">
              <div className="flex items-center gap-1.5 font-semibold text-studio-ink">
                <ShieldCheck className="w-4 h-4 text-studio-accent" />
                Brand Guardrails
              </div>
              {brandKit ? (
                <>
                  <p className="text-studio-ink-muted">
                    <span className="font-medium text-studio-ink">Tone:</span> {brandKit.tone || "—"}
                  </p>
                  <p className="text-studio-ink-muted">
                    <span className="font-medium text-studio-ink">Cấm cam kết:</span>{" "}
                    {brandKit.forbidden_claims || "Không có ghi chú"}
                  </p>
                </>
              ) : (
                <p className="text-studio-ink-muted">Chưa gán Brand Kit mặc định.</p>
              )}
            </div>

            {/* Latest Rubric */}
            <div className="p-3 rounded-md border border-studio-border bg-studio-bg space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-semibold">Điểm Rubric gần nhất</span>
                <span className="font-mono font-semibold text-sm tabular-nums text-studio-accent">
                  {latestReview
                    ? latestReview.total_score !== null
                      ? `${latestReview.total_score}/100`
                      : "Chưa đánh giá"
                    : "--"}
                </span>
              </div>
              {latestReview && latestReview.warnings.length > 0 && (
                <ul className="space-y-1 text-amber-700 dark:text-amber-300 list-disc pl-4">
                  {latestReview.warnings.map((w, i) => (
                    <li key={i}>{w}</li>
                  ))}
                </ul>
              )}
            </div>

            {/* Latest AI Hypotheses */}
            <div className="p-3 rounded-md border border-studio-border bg-studio-bg space-y-2">
              <div className="flex items-center gap-1.5 font-semibold">
                <Sparkles className="w-4 h-4 text-studio-accent" />
                Giả thuyết tối ưu
              </div>
              {latestSnapshot && latestSnapshot.analysis.hypotheses.length > 0 ? (
                <ul className="space-y-1.5 text-studio-ink-muted">
                  {latestSnapshot.analysis.hypotheses.map((h, i) => (
                    <li key={i} className="leading-relaxed">
                      {h}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-studio-ink-muted">
                  Ghi nhận số liệu ở Bước 6 để xem các giả thuyết cải thiện theo nền tảng.
                </p>
              )}
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}
