"use client";

import { useEffect, useState } from "react";
import { BarChart3, Loader2, Plus, Trash2 } from "lucide-react";
import { ApiClientError, creatorApi } from "@/lib/creator-api";
import { MetricSnapshotRead, VariantRead } from "@/lib/creator-types";

function parseNullableNumber(raw: string, isFloat = false): number | null {
  const trimmed = raw.trim();
  if (!trimmed) return null;
  const n = isFloat ? Number.parseFloat(trimmed) : Number.parseInt(trimmed, 10);
  return Number.isFinite(n) ? n : null;
}

export function AnalyticsPanel({
  variant,
  isAdvancedMode,
  onLatestSnapshot,
}: {
  variant: VariantRead | null;
  isAdvancedMode: boolean;
  onLatestSnapshot: (snap: MetricSnapshotRead | null) => void;
}) {
  const [snapshots, setSnapshots] = useState<MetricSnapshotRead[]>([]);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [reach, setReach] = useState("");
  const [impressions, setImpressions] = useState("");
  const [views, setViews] = useState("");
  const [likes, setLikes] = useState("");
  const [comments, setComments] = useState("");
  const [shares, setShares] = useState("");
  const [saves, setSaves] = useState("");
  const [completedViews, setCompletedViews] = useState("");
  const [avgWatch, setAvgWatch] = useState("");
  const [duration, setDuration] = useState("");
  const [clicks, setClicks] = useState("");
  const [conversions, setConversions] = useState("");
  const [notes, setNotes] = useState("");

  useEffect(() => {
    if (!variant) return;
    setLoading(true);
    creatorApi
      .listMetrics(variant.id)
      .then((list) => {
        setSnapshots(list);
        onLatestSnapshot(list[0] || null);
      })
      .catch(() => {
        setSnapshots([]);
        onLatestSnapshot(null);
      })
      .finally(() => setLoading(false));
  }, [variant?.id]);

  if (!variant) {
    return (
      <div className="p-6 rounded-lg border border-dashed border-studio-border text-center text-xs text-studio-ink-muted">
        Chưa có biến thể để ghi nhận số liệu.
      </div>
    );
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      const created = await creatorApi.createMetricSnapshot(variant.id, {
        reach: parseNullableNumber(reach),
        impressions: parseNullableNumber(impressions),
        views: parseNullableNumber(views),
        likes: parseNullableNumber(likes),
        comments: parseNullableNumber(comments),
        shares: parseNullableNumber(shares),
        saves: parseNullableNumber(saves),
        completed_views: parseNullableNumber(completedViews),
        average_watch_seconds: parseNullableNumber(avgWatch, true),
        duration_seconds: parseNullableNumber(duration, true),
        clicks: parseNullableNumber(clicks),
        conversions: parseNullableNumber(conversions),
        notes: notes.trim(),
      });
      const next = [created, ...snapshots];
      setSnapshots(next);
      onLatestSnapshot(created);
      setNotes("");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể lưu số liệu.");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await creatorApi.deleteMetricSnapshot(variant.id, id);
      const next = snapshots.filter((s) => s.id !== id);
      setSnapshots(next);
      onLatestSnapshot(next[0] || null);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể xóa snapshot.");
    }
  };

  const latest = snapshots[0] || null;
  const fmtPct = (v: number | null) => (v === null ? "N/A" : `${v}%`);

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold tracking-tight">
        Bước 6: Analytics ({variant.platform.toUpperCase()})
      </h2>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-xs">
          {error}
        </div>
      )}

      {/* Honest KPI Summary */}
      {latest && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5">
          {[
            { label: "Tổng tương tác", val: latest.computed.engagement ?? "N/A" },
            { label: "ER / Reach", val: fmtPct(latest.computed.er_by_reach_pct) },
            { label: "ER / Views", val: fmtPct(latest.computed.er_by_views_pct) },
            { label: "Avg Watch %", val: fmtPct(latest.computed.average_watch_pct) },
            { label: "Completion Rate", val: fmtPct(latest.computed.completion_rate_pct) },
            { label: "CTR", val: fmtPct(latest.computed.ctr_pct) },
            { label: "Conversion Rate", val: fmtPct(latest.computed.conversion_rate_pct) },
            { label: "Thiếu thành phần", val: latest.computed.missing_engagement_components.length },
          ].map((tile) => (
            <div key={tile.label} className="p-3 rounded-xl border border-studio-border bg-studio-surface shadow-sm">
              <div className="text-[11px] text-studio-ink-muted">{tile.label}</div>
              <div className="text-lg font-semibold font-mono tabular-nums mt-0.5">{tile.val}</div>
            </div>
          ))}
        </div>
      )}

      {/* Input Form */}
      <form
        onSubmit={handleSubmit}
        className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3"
      >
        <div className="flex items-center gap-2 text-sm font-semibold">
          <BarChart3 className="w-4 h-4 text-studio-accent" />
          Ghi nhận Snapshot mới
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5 text-xs">
          {[
            { label: "Reach", val: reach, set: setReach },
            { label: "Views", val: views, set: setViews },
            { label: "Likes", val: likes, set: setLikes },
            { label: "Comments", val: comments, set: setComments },
            { label: "Shares", val: shares, set: setShares },
            { label: "Saves", val: saves, set: setSaves },
            { label: "Avg Watch (s)", val: avgWatch, set: setAvgWatch, step: "0.1" },
            { label: "Duration (s)", val: duration, set: setDuration, step: "0.1" },
          ].map((f) => (
            <label key={f.label} className="space-y-1">
              <span className="text-studio-ink-muted">{f.label}</span>
              <input
                type="number"
                min={0}
                step={f.step || "1"}
                value={f.val}
                onChange={(e) => f.set(e.target.value)}
                placeholder="NULL"
                className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-bg font-mono tabular-nums"
              />
            </label>
          ))}

          {isAdvancedMode &&
            [
              { label: "Impressions", val: impressions, set: setImpressions },
              { label: "Completed Views", val: completedViews, set: setCompletedViews },
              { label: "Clicks", val: clicks, set: setClicks },
              { label: "Conversions", val: conversions, set: setConversions },
            ].map((f) => (
              <label key={f.label} className="space-y-1">
                <span className="text-studio-ink-muted">{f.label}</span>
                <input
                  type="number"
                  min={0}
                  value={f.val}
                  onChange={(e) => f.set(e.target.value)}
                  placeholder="NULL"
                  className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-bg font-mono tabular-nums"
                />
              </label>
            ))}
        </div>

        <input
          type="text"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Ghi chú bối cảnh đo (VD: Sau 24 giờ đăng tự nhiên)"
          className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs"
        />

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90 disabled:opacity-50"
          >
            {saving ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Plus className="w-3.5 h-3.5" />}
            Lưu Snapshot &amp; Sinh giả thuyết
          </button>
        </div>
      </form>

      {/* Snapshot History */}
      {loading ? (
        <div className="text-xs text-studio-ink-muted">Đang tải lịch sử số liệu...</div>
      ) : (
        snapshots.length > 0 && (
          <div className="space-y-3">
            {snapshots.map((snap) => (
              <div
                key={snap.id}
                className="p-4 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-2 text-xs"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-studio-ink-muted tabular-nums">
                    {new Date(snap.measured_at).toLocaleString("vi-VN")}
                  </span>
                  <button
                    type="button"
                    onClick={() => handleDelete(snap.id)}
                    className="p-1 text-studio-ink-muted hover:text-rose-400"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
                {snap.notes && <p className="text-studio-ink-muted">{snap.notes}</p>}
                <div className="space-y-1 pt-1">
                  {snap.analysis.hypotheses.map((h, idx) => (
                    <p key={idx} className="leading-relaxed">
                      {h}
                    </p>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )
      )}
    </div>
  );
}
