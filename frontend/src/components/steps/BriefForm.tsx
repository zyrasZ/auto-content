"use client";

import { useEffect, useState } from "react";
import { ArrowRight, Check, Info, Loader2 } from "lucide-react";
import { ApiClientError, creatorApi } from "@/lib/creator-api";
import {
  BrandKit,
  BriefRead,
  ContentFormat,
  OBJECTIVE_META,
  Objective,
  Platform,
  ProjectDetail,
} from "@/lib/creator-types";

export function BriefForm({
  project,
  brandKit,
  isAdvancedMode,
  onSaved,
}: {
  project: ProjectDetail;
  brandKit: BrandKit | null;
  isAdvancedMode: boolean;
  onSaved: (brief: BriefRead, advanceToStep2: boolean) => void;
}) {
  const existing = project.brief;

  const [topic, setTopic] = useState(existing?.topic || "");
  const [audience, setAudience] = useState(existing?.audience || "");
  const [objective, setObjective] = useState<Objective>(existing?.objective || "engagement");
  const [platforms, setPlatforms] = useState<Platform[]>(
    existing?.platforms || project.platforms || ["facebook"]
  );
  const [formatByPlatform, setFormatByPlatform] = useState<Record<string, ContentFormat>>(
    existing?.format_by_platform || { facebook: "image_post", tiktok: "short_video" }
  );

  // Optional fields (auto-filled from default BrandKit for new briefs)
  const [factsText, setFactsText] = useState((existing?.facts || []).join("\n"));
  const [painPoint, setPainPoint] = useState(existing?.pain_point || "");
  const [insight, setInsight] = useState(existing?.insight || "");
  const [keyMessage, setKeyMessage] = useState(existing?.key_message || "");
  const [tone, setTone] = useState(existing?.tone || brandKit?.tone || "");
  const [brandVoice, setBrandVoice] = useState(
    existing?.brand_voice || brandKit?.brand_voice || ""
  );
  const [forbiddenClaims, setForbiddenClaims] = useState(
    existing?.forbidden_claims || brandKit?.forbidden_claims || ""
  );
  const [cta, setCta] = useState(existing?.cta || brandKit?.default_cta || "");
  const [keywordsText, setKeywordsText] = useState((existing?.keywords || []).join(", "));
  const [sourceUrlsText, setSourceUrlsText] = useState((existing?.source_urls || []).join("\n"));
  const [targetDuration, setTargetDuration] = useState<number>(
    existing?.target_duration_seconds || 30
  );

  const [saving, setSaving] = useState(false);
  const [savedNotice, setSavedNotice] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    if (!existing && brandKit) {
      setTone((t) => t || brandKit.tone);
      setBrandVoice((v) => v || brandKit.brand_voice);
      setForbiddenClaims((f) => f || brandKit.forbidden_claims);
      setCta((c) => c || brandKit.default_cta);
    }
  }, [existing, brandKit]);

  const togglePlatform = (p: Platform) => {
    setPlatforms((prev) => {
      if (prev.includes(p)) {
        return prev.length > 1 ? prev.filter((x) => x !== p) : prev;
      }
      return [...prev, p];
    });
  };

  const setPlatformFormat = (p: Platform, fmt: ContentFormat) => {
    setFormatByPlatform((prev) => ({
      ...prev,
      [p]: p === "tiktok" && fmt === "image_post" ? "carousel" : fmt,
    }));
  };

  const handleSubmit = async (advance: boolean) => {
    setSaving(true);
    setError(null);
    setFieldErrors({});
    setSavedNotice(false);
    try {
      const payload = {
        topic: topic.trim(),
        audience: audience.trim(),
        objective,
        platforms,
        format_by_platform: formatByPlatform,
        facts: factsText
          .split("\n")
          .map((s) => s.trim())
          .filter(Boolean),
        pain_point: painPoint.trim(),
        insight: insight.trim(),
        key_message: keyMessage.trim(),
        tone: tone.trim(),
        brand_voice: brandVoice.trim(),
        forbidden_claims: forbiddenClaims.trim(),
        cta: cta.trim(),
        keywords: keywordsText
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        source_urls: sourceUrlsText
          .split("\n")
          .map((s) => s.trim())
          .filter(Boolean),
        target_duration_seconds: targetDuration,
      };
      const saved = await creatorApi.upsertBrief(project.id, payload);
      setSavedNotice(true);
      onSaved(saved, advance);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
        setFieldErrors(err.fieldErrors);
      } else {
        setError("Không thể lưu Content Brief.");
      }
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold tracking-tight">Bước 1: Content Brief</h2>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-xs">
          {error}
        </div>
      )}
      {savedNotice && (
        <div className="p-2.5 rounded-xl border border-emerald-500/40 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 text-xs flex items-center gap-1.5">
          <Check className="w-4 h-4" />
          Đã lưu Content Brief thành công.
        </div>
      )}

      {/* 4 Core Required Fields */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-4">
        <div>
          <label className="block text-xs font-medium mb-1">Chủ đề / Sản phẩm chính *</label>
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="VD: Serum Rau Má B5 5% phục hồi da nhạy cảm"
            className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
          />
          {fieldErrors.topic && <p className="text-xs text-rose-400 mt-1">{fieldErrors.topic}</p>}
        </div>

        <div>
          <label className="block text-xs font-medium mb-1">Đối tượng mục tiêu (Audience) *</label>
          <input
            type="text"
            value={audience}
            onChange={(e) => setAudience(e.target.value)}
            placeholder="VD: Nhân viên văn phòng 22–32 tuổi da dầu nhạy cảm"
            className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
          />
          {fieldErrors.audience && (
            <p className="text-xs text-rose-400 mt-1">{fieldErrors.audience}</p>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium mb-1">Mục tiêu chiến dịch *</label>
            <select
              value={objective}
              onChange={(e) => setObjective(e.target.value as Objective)}
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none"
            >
              {(Object.keys(OBJECTIVE_META) as Objective[]).map((obj) => (
                <option key={obj} value={obj}>
                  {OBJECTIVE_META[obj].label}
                </option>
              ))}
            </select>
            <p className="text-[11px] text-studio-ink-muted mt-1.5 flex items-start gap-1">
              <Info className="w-3.5 h-3.5 shrink-0 mt-0.5 text-studio-accent" />
              <span>{OBJECTIVE_META[objective].kpiHint}</span>
            </p>
          </div>

          <div>
            <label className="block text-xs font-medium mb-1">Nền tảng &amp; Định dạng *</label>
            <div className="space-y-2">
              {(["facebook", "tiktok"] as Platform[]).map((p) => {
                const enabled = platforms.includes(p);
                const currentFmt =
                  formatByPlatform[p] || (p === "facebook" ? "image_post" : "short_video");
                return (
                  <div
                    key={p}
                    className="flex items-center justify-between gap-2 p-2 rounded border border-studio-border bg-studio-bg"
                  >
                    <label className="flex items-center gap-2 text-xs font-medium cursor-pointer">
                      <input
                        type="checkbox"
                        checked={enabled}
                        onChange={() => togglePlatform(p)}
                        className="accent-blue-600"
                      />
                      <span className="capitalize">{p}</span>
                    </label>
                    {enabled && (
                      <select
                        value={currentFmt}
                        onChange={(e) => setPlatformFormat(p, e.target.value as ContentFormat)}
                        className="px-2 py-1 rounded border border-studio-border bg-studio-surface text-xs"
                      >
                        {p === "facebook" && <option value="image_post">Ảnh đơn (Image Post)</option>}
                        <option value="carousel">Carousel nhiều ảnh</option>
                        <option value="short_video">Video ngắn (Short Video)</option>
                      </select>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>

      {/* Verified Facts */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-2">
        <label className="block text-xs font-medium">Dữ kiện xác thực (Facts)</label>
        <textarea
          rows={3}
          value={factsText}
          onChange={(e) => setFactsText(e.target.value)}
          placeholder="VD: Chứa 5% Panthenol B5&#10;Không cồn khô, không hương liệu"
          className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
        />
      </div>

      {/* Advanced Progressive Disclosure Fields */}
      {isAdvancedMode && (
        <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-studio-ink-muted">
            Thông số mở rộng (Chế độ Nâng cao)
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Nỗi đau (Pain Point)</label>
              <textarea
                rows={2}
                value={painPoint}
                onChange={(e) => setPainPoint(e.target.value)}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Insight khách hàng</label>
              <textarea
                rows={2}
                value={insight}
                onChange={(e) => setInsight(e.target.value)}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Thông điệp cốt lõi (Key Message)</label>
              <input
                type="text"
                value={keyMessage}
                onChange={(e) => setKeyMessage(e.target.value)}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Tone giọng</label>
              <input
                type="text"
                value={tone}
                onChange={(e) => setTone(e.target.value)}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Từ khóa (cách nhau dấu phẩy)</label>
              <input
                type="text"
                value={keywordsText}
                onChange={(e) => setKeywordsText(e.target.value)}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Thời lượng video mục tiêu (5–180s)</label>
              <input
                type="number"
                min={5}
                max={180}
                value={targetDuration}
                onChange={(e) => setTargetDuration(Number(e.target.value))}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs font-mono outline-none"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">CTA &amp; Cam kết cấm</label>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <input
                type="text"
                value={cta}
                onChange={(e) => setCta(e.target.value)}
                placeholder="CTA"
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
              <input
                type="text"
                value={forbiddenClaims}
                onChange={(e) => setForbiddenClaims(e.target.value)}
                placeholder="Cam kết cấm"
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">URL nguồn tham khảo (mỗi dòng 1 http/https URL)</label>
            <textarea
              rows={2}
              value={sourceUrlsText}
              onChange={(e) => setSourceUrlsText(e.target.value)}
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs font-mono outline-none"
            />
            {fieldErrors.source_urls && (
              <p className="text-xs text-rose-400 mt-1">{fieldErrors.source_urls}</p>
            )}
          </div>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-end gap-2">
        <button
          type="button"
          disabled={saving}
          onClick={() => handleSubmit(false)}
          className="px-4 py-2 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
        >
          Lưu Brief
        </button>
        <button
          type="button"
          disabled={saving}
          onClick={() => handleSubmit(true)}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90 disabled:opacity-50"
        >
          {saving && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
          Lưu &amp; Sang Nghiên cứu
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
}
