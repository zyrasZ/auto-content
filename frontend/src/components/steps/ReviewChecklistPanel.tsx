"use client";

import { useState } from "react";
import {
  ArrowRight,
  Check,
  CheckCircle2,
  ClipboardCheck,
  Copy,
  Download,
  Loader2,
  Send,
  ShieldCheck,
} from "lucide-react";
import { ApiClientError, creatorApi } from "@/lib/creator-api";
import {
  CHECKLIST_ITEMS,
  FacebookPublishResponse,
  ProjectStatus,
  ReviewRead,
  VariantRead,
} from "@/lib/creator-types";

export function ReviewChecklistPanel({
  variant,
  latestReview,
  onReviewCreated,
  onVariantUpdated,
  onNextStep,
}: {
  variant: VariantRead | null;
  latestReview: ReviewRead | null;
  onReviewCreated: (review: ReviewRead) => void;
  onVariantUpdated: (updated: VariantRead) => void;
  onNextStep: () => void;
}) {
  const [busy, setBusy] = useState<"review" | "checklist" | "status" | "publish" | null>(null);
  const [copiedCaption, setCopiedCaption] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [publishReceipt, setPublishReceipt] = useState<FacebookPublishResponse | null>(null);

  if (!variant) {
    return (
      <div className="p-6 rounded-lg border border-dashed border-studio-border text-center text-xs text-studio-ink-muted">
        Chưa có biến thể để kiểm tra. Hãy tạo bản nháp ở Bước 2.
      </div>
    );
  }

  const checklist = variant.checklist_state || {};
  const checkedCount = CHECKLIST_ITEMS.filter((i) => Boolean(checklist[i.key])).length;

  const handleRunReview = async () => {
    setBusy("review");
    setError(null);
    try {
      const rev = await creatorApi.runReview(variant.id);
      onReviewCreated(rev);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể chấm điểm Rubric.");
    } finally {
      setBusy(null);
    }
  };

  const handleToggleChecklist = async (key: string) => {
    setBusy("checklist");
    setError(null);
    const nextState = { ...checklist, [key]: !checklist[key] };
    try {
      const updated = await creatorApi.updateChecklist(variant.id, nextState);
      onVariantUpdated(updated);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể cập nhật checklist.");
    } finally {
      setBusy(null);
    }
  };

  const handleStatusChange = async (status: ProjectStatus) => {
    setBusy("status");
    setError(null);
    try {
      const updated = await creatorApi.updateVariantStatus(variant.id, status);
      onVariantUpdated(updated);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể đổi trạng thái.");
    } finally {
      setBusy(null);
    }
  };

  const handleSimulatedPublish = async () => {
    setBusy("publish");
    setError(null);
    try {
      const res = await creatorApi.publishFacebook(variant.id);
      setPublishReceipt(res);
      onVariantUpdated(res.variant);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể đăng bài.");
    } finally {
      setBusy(null);
    }
  };

  const handleCopyCaption = async () => {
    const full = [variant.hook, variant.context, variant.body, variant.cta, variant.hashtags.join(" ")]
      .filter(Boolean)
      .join("\n\n");
    await navigator.clipboard.writeText(full);
    setCopiedCaption(true);
    setTimeout(() => setCopiedCaption(false), 1800);
  };

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold tracking-tight">
        Bước 5: Kiểm tra &amp; Xuất bản ({variant.platform.toUpperCase()})
      </h2>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-xs">
          {error}
        </div>
      )}

      {/* 7-Criterion Rubric */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-studio-accent" />
            <span className="text-sm font-semibold">Rubric 7 tiêu chí (0–100)</span>
            {latestReview && (
              <span className="px-2 py-0.5 rounded bg-studio-accent/15 text-studio-accent font-mono text-xs font-semibold tabular-nums">
                {latestReview.total_score !== null ? `${latestReview.total_score}/100` : "Chưa đánh giá"}
              </span>
            )}
          </div>
          <button
            type="button"
            disabled={busy !== null}
            onClick={handleRunReview}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
          >
            {busy === "review" && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
            Chấm điểm Rubric
          </button>
        </div>

        {latestReview && (
          <div className="space-y-2">
            {latestReview.warnings.length > 0 && (
              <div className="p-2.5 rounded-lg border border-amber-500/30 bg-amber-50 dark:bg-amber-500/10 text-amber-800 dark:text-amber-300 text-xs space-y-1">
                {latestReview.warnings.map((w, i) => (
                  <p key={i}>{w}</p>
                ))}
              </div>
            )}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {latestReview.criteria_scores.map((c) => (
                <div key={c.key} className="p-2.5 rounded border border-studio-border bg-studio-bg text-xs space-y-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-medium">{c.label}</span>
                    <span className="font-mono font-semibold tabular-nums">
                      {c.score !== null ? `${c.score}/${c.max_score}` : `--/${c.max_score}`}
                    </span>
                  </div>
                  <p className="text-[11px] text-studio-ink-muted">{c.feedback}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* 6-Item Pre-Publish Verification Checklist */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm font-semibold">
            <ClipboardCheck className="w-4 h-4 text-studio-accent" />
            Checklist xác minh trước khi đăng ({checkedCount}/6)
          </div>
          {checkedCount === 6 && (
            <span className="text-xs text-emerald-700 dark:text-emerald-400 font-medium inline-flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              Đạt cổng xuất bản
            </span>
          )}
        </div>
        <div className="space-y-2">
          {CHECKLIST_ITEMS.map((item) => (
            <label
              key={item.key}
              className="flex items-start gap-2.5 p-2.5 rounded border border-studio-border bg-studio-bg text-xs cursor-pointer hover:bg-studio-muted/40"
            >
              <input
                type="checkbox"
                checked={Boolean(checklist[item.key])}
                onChange={() => handleToggleChecklist(item.key)}
                className="mt-0.5 accent-blue-600"
              />
              <span>{item.label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Export & Publishing */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={handleCopyCaption}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium"
          >
            {copiedCaption ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
            {copiedCaption ? "Đã copy" : "Copy toàn bộ bài"}
          </button>
          <button
            type="button"
            onClick={() => creatorApi.downloadExport(variant.id, "md")}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium"
          >
            <Download className="w-3.5 h-3.5" />
            Xuất .md (UTF-8)
          </button>
          <button
            type="button"
            onClick={() => creatorApi.downloadExport(variant.id, "json")}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium"
          >
            <Download className="w-3.5 h-3.5" />
            Xuất .json
          </button>
        </div>

        <div className="pt-3 border-t border-studio-border flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={busy !== null}
              onClick={() => handleStatusChange("ready")}
              className="px-3 py-2 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
            >
              Đánh dấu Sẵn sàng (Ready)
            </button>
            <button
              type="button"
              disabled={busy !== null}
              onClick={() => handleStatusChange("published_manual")}
              className="px-3 py-2 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
            >
              Xác nhận Đã đăng thủ công
            </button>
            {variant.platform === "facebook" && (
              <button
                type="button"
                disabled={busy !== null}
                onClick={handleSimulatedPublish}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90 disabled:opacity-50"
              >
                {busy === "publish" ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Send className="w-3.5 h-3.5" />}
                Đăng Facebook (Demo Mô phỏng)
              </button>
            )}
          </div>

          <button
            type="button"
            onClick={onNextStep}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium"
          >
            Sang Analytics
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        {publishReceipt && (
          <div className="p-3 rounded-xl border border-emerald-500/40 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-800 dark:text-emerald-300 text-xs space-y-1">
            <div className="font-semibold flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4" />
              {publishReceipt.simulated
                ? "Đăng bài thành công (Chế độ Simulated Demo — không gửi ra Meta thật)"
                : "Đã xuất bản lên Facebook Fanpage"}
            </div>
            <div className="font-mono text-[11px]">
              Fanpage: {publishReceipt.page_name} · Post ID: {publishReceipt.post_id} · Mode:{" "}
              {publishReceipt.published_mode} ({publishReceipt.media_count} media)
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
