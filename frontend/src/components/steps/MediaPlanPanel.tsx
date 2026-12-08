"use client";

import { useEffect, useMemo, useState } from "react";
import { ArrowRight, Check, Copy, Loader2, Plus, Sparkles, Trash2, Upload } from "lucide-react";
import { ApiClientError, creatorApi, resolveMediaUrl } from "@/lib/creator-api";
import { BrandKit, ImagePlan, VariantRead, VideoPlan, VideoScene } from "@/lib/creator-types";
import { buildArtDirectionPrompt } from "@/lib/prompt-builder";
import { validateClientTimeline } from "@/lib/timeline";

export function MediaPlanPanel({
  variant,
  topic,
  brandKit,
  isAdvancedMode,
  onDraftChange,
  onVariantSaved,
  onNextStep,
}: {
  variant: VariantRead | null;
  topic: string;
  brandKit: BrandKit | null;
  isAdvancedMode: boolean;
  onDraftChange: (draft: VariantRead | null) => void;
  onVariantSaved: (updated: VariantRead) => void;
  onNextStep: () => void;
}) {
  const [imagePlan, setImagePlan] = useState<ImagePlan>({});
  const [videoPlan, setVideoPlan] = useState<VideoPlan | null>(null);
  const [imageType, setImageType] = useState("single");
  const [slideCount, setSlideCount] = useState(1);
  const [durationSeconds, setDurationSeconds] = useState(30);

  const [includeTextOverlay, setIncludeTextOverlay] = useState(true);
  const [copiedPrompt, setCopiedPrompt] = useState(false);

  const [busy, setBusy] = useState<"ai" | "save" | "upload" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [savedOk, setSavedOk] = useState(false);

  useEffect(() => {
    if (!variant) return;
    setImagePlan(variant.image_plan || {});
    setVideoPlan(variant.video_plan || null);
    setImageType(variant.image_plan?.image_type || (variant.format === "carousel" ? "carousel" : "single"));
    setSlideCount(variant.image_plan?.slide_count || (variant.format === "carousel" ? 4 : 1));
    setDurationSeconds(variant.video_plan?.duration || 30);
    setError(null);
    setSavedOk(false);
  }, [variant?.id, variant?.image_plan, variant?.video_plan]);

  useEffect(() => {
    if (!variant) return;
    onDraftChange({
      ...variant,
      image_plan: variant.format === "short_video" ? null : imagePlan,
      video_plan: variant.format === "short_video" ? videoPlan : null,
    });
  }, [imagePlan, videoPlan, variant, onDraftChange]);

  const timelineError = useMemo(() => {
    if (variant?.format !== "short_video") return null;
    return validateClientTimeline(videoPlan);
  }, [variant?.format, videoPlan]);

  const generatedPrompt = useMemo(
    () =>
      buildArtDirectionPrompt({
        brandKit,
        imagePlan: variant?.format === "short_video" ? null : imagePlan,
        videoPlan: variant?.format === "short_video" ? videoPlan : null,
        topic,
        includeTextOverlay,
      }),
    [brandKit, imagePlan, videoPlan, variant?.format, topic, includeTextOverlay]
  );

  if (!variant) {
    return (
      <div className="p-6 rounded-lg border border-dashed border-studio-border text-center text-xs text-studio-ink-muted">
        Chưa có biến thể để lập kế hoạch Media. Hãy tạo bản nháp ở Bước 2.
      </div>
    );
  }

  const isVideo = variant.format === "short_video";

  const handleGeneratePlan = async () => {
    setBusy("ai");
    setError(null);
    try {
      const updated = await creatorApi.generateMediaPlan(variant.id, {
        image_type: imageType,
        slide_count: slideCount,
        duration_seconds: durationSeconds,
      });
      onVariantSaved(updated);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể tạo Media Plan.");
    } finally {
      setBusy(null);
    }
  };

  const handleSavePlan = async () => {
    if (isVideo && timelineError) {
      setError(timelineError);
      return;
    }
    setBusy("save");
    setError(null);
    setSavedOk(false);
    try {
      const payload = isVideo
        ? { video_plan: videoPlan, note: "Cập nhật kịch bản Video" }
        : {
            image_plan: { ...imagePlan, image_type: imageType, slide_count: slideCount },
            note: "Cập nhật kế hoạch Hình ảnh",
          };
      const updated = await creatorApi.patchVariant(variant.id, payload);
      onVariantSaved(updated);
      setSavedOk(true);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể lưu Media Plan.");
    } finally {
      setBusy(null);
    }
  };

  const handleUploadAsset = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    setBusy("upload");
    setError(null);
    try {
      const asset = await creatorApi.uploadVariantAsset(variant.id, file);
      onVariantSaved({ ...variant, assets: [...variant.assets, asset] });
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Tải tệp thất bại.");
    } finally {
      setBusy(null);
    }
  };

  const handleDeleteAsset = async (assetId: string) => {
    try {
      await creatorApi.deleteVariantAsset(variant.id, assetId);
      onVariantSaved({
        ...variant,
        assets: variant.assets.filter((a) => a.id !== assetId),
      });
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể xóa tệp.");
    }
  };

  const updateScene = (idx: number, field: keyof VideoScene, value: string | number) => {
    if (!videoPlan) return;
    const nextScenes = videoPlan.scenes.map((s, i) => (i === idx ? { ...s, [field]: value } : s));
    setVideoPlan({ ...videoPlan, scenes: nextScenes });
  };

  const copyPrompt = async () => {
    await navigator.clipboard.writeText(generatedPrompt);
    setCopiedPrompt(true);
    setTimeout(() => setCopiedPrompt(false), 1800);
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-2 flex-wrap">
        <h2 className="text-lg font-semibold tracking-tight">
          Bước 4: Media &amp; Prompt ({variant.format})
        </h2>
        <button
          type="button"
          disabled={busy !== null}
          onClick={handleGeneratePlan}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
        >
          {busy === "ai" ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5 text-studio-accent" />}
          Tạo lại Media Plan
        </button>
      </div>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-xs">
          {error}
        </div>
      )}
      {savedOk && (
        <div className="p-2.5 rounded-xl border border-emerald-500/40 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 text-xs flex items-center gap-1.5">
          <Check className="w-4 h-4" />
          Đã lưu Media Plan.
        </div>
      )}

      {isVideo ? (
        <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div className="md:col-span-2">
              <label className="block text-xs font-medium mb-1">Tiêu đề kịch bản</label>
              <input
                type="text"
                value={videoPlan?.title || ""}
                onChange={(e) =>
                  setVideoPlan((vp) => ({
                    title: e.target.value,
                    duration: vp?.duration || durationSeconds,
                    scenes: vp?.scenes || [],
                  }))
                }
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Tổng thời lượng (giây)</label>
              <input
                type="number"
                min={5}
                max={180}
                value={videoPlan?.duration ?? durationSeconds}
                onChange={(e) => {
                  const val = Number(e.target.value);
                  setDurationSeconds(val);
                  setVideoPlan((vp) => (vp ? { ...vp, duration: val } : null));
                }}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs font-mono outline-none"
              />
            </div>
          </div>

          {timelineError && (
            <div className="p-2.5 rounded-lg border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-300 text-xs">
              Lỗi dòng thời gian: {timelineError}
            </div>
          )}

          <div className="space-y-3">
            {(videoPlan?.scenes || []).map((scene, idx) => (
              <div key={idx} className="p-3 rounded-md border border-studio-border bg-studio-bg space-y-2 text-xs">
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <span className="font-mono font-semibold text-studio-accent">Phân cảnh #{idx + 1}</span>
                  <div className="flex items-center gap-2">
                    <label className="flex items-center gap-1">
                      Start
                      <input
                        type="number"
                        step="0.5"
                        value={scene.start}
                        onChange={(e) => updateScene(idx, "start", Number(e.target.value))}
                        className="w-16 px-2 py-1 rounded border border-studio-border bg-studio-surface font-mono"
                      />
                    </label>
                    <label className="flex items-center gap-1">
                      End
                      <input
                        type="number"
                        step="0.5"
                        value={scene.end}
                        onChange={(e) => updateScene(idx, "end", Number(e.target.value))}
                        className="w-16 px-2 py-1 rounded border border-studio-border bg-studio-surface font-mono"
                      />
                    </label>
                    {videoPlan && videoPlan.scenes.length > 1 && (
                      <button
                        type="button"
                        onClick={() =>
                          setVideoPlan({
                            ...videoPlan,
                            scenes: videoPlan.scenes.filter((_, i) => i !== idx),
                          })
                        }
                        className="p-1 text-studio-ink-muted hover:text-rose-400"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  <input
                    type="text"
                    value={scene.purpose}
                    onChange={(e) => updateScene(idx, "purpose", e.target.value)}
                    placeholder="Mục đích cảnh"
                    className="px-2.5 py-1.5 rounded border border-studio-border bg-studio-surface"
                  />
                  <input
                    type="text"
                    value={scene.overlay}
                    onChange={(e) => updateScene(idx, "overlay", e.target.value)}
                    placeholder="Chữ hiển thị (Overlay)"
                    className="px-2.5 py-1.5 rounded border border-studio-border bg-studio-surface"
                  />
                </div>
                <textarea
                  rows={2}
                  value={scene.narration}
                  onChange={(e) => updateScene(idx, "narration", e.target.value)}
                  placeholder="Lời thoại / Voiceover"
                  className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-surface"
                />
                <input
                  type="text"
                  value={scene.visual}
                  onChange={(e) => updateScene(idx, "visual", e.target.value)}
                  placeholder="Mô tả hình ảnh (Visual)"
                  className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-surface"
                />
              </div>
            ))}

            {videoPlan && (
              <button
                type="button"
                onClick={() => {
                  const lastEnd = videoPlan.scenes[videoPlan.scenes.length - 1]?.end ?? 0;
                  setVideoPlan({
                    ...videoPlan,
                    duration: lastEnd + 5,
                    scenes: [
                      ...videoPlan.scenes,
                      {
                        start: lastEnd,
                        end: lastEnd + 5,
                        purpose: "Cảnh bổ sung",
                        narration: "",
                        visual: "",
                        overlay: "",
                        audio: "",
                      },
                    ],
                  });
                }}
                className="inline-flex items-center gap-1 text-xs text-studio-accent hover:underline"
              >
                <Plus className="w-3.5 h-3.5" />
                Thêm phân cảnh nối tiếp
              </button>
            )}
          </div>
        </div>
      ) : (
        <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Loại hình ảnh</label>
              <select
                value={imageType}
                onChange={(e) => setImageType(e.target.value)}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs"
              >
                <option value="single">Ảnh đơn (Single)</option>
                <option value="carousel">Carousel</option>
                <option value="infographic">Infographic</option>
                <option value="quote">Quote Card</option>
                <option value="before_after">Before / After</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Số slide (1–10)</label>
              <input
                type="number"
                min={1}
                max={10}
                value={slideCount}
                onChange={(e) => setSlideCount(Number(e.target.value))}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs font-mono"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium mb-1">Headline trên ảnh</label>
            <input
              type="text"
              value={imagePlan.headline || ""}
              onChange={(e) => setImagePlan({ ...imagePlan, headline: e.target.value })}
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Nội dung giới thiệu SP trên ảnh (2–3 ý)</label>
            <textarea
              rows={3}
              value={imagePlan.supportingText || ""}
              onChange={(e) => setImagePlan({ ...imagePlan, supportingText: e.target.value })}
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">CTA Badge trên ảnh</label>
            <input
              type="text"
              value={imagePlan.cta || ""}
              onChange={(e) => setImagePlan({ ...imagePlan, cta: e.target.value })}
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs"
            />
          </div>

          {isAdvancedMode && (
            <div className="space-y-3 pt-2 border-t border-studio-border">
              <div>
                <label className="block text-xs font-medium mb-1">Key Visual</label>
                <textarea
                  rows={2}
                  value={imagePlan.keyVisual || ""}
                  onChange={(e) => setImagePlan({ ...imagePlan, keyVisual: e.target.value })}
                  className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs"
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Bố cục &amp; Khoảng thở</label>
                <input
                  type="text"
                  value={imagePlan.layout || ""}
                  onChange={(e) => setImagePlan({ ...imagePlan, layout: e.target.value })}
                  className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs"
                />
              </div>
            </div>
          )}
        </div>
      )}

      {/* Client Art-Direction Prompt Builder */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-2.5">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <span className="text-xs font-semibold">Art-Direction Prompt Builder (kèm Brand Kit)</span>
          <div className="flex items-center gap-2">
            <label className="flex items-center gap-1.5 text-[11px] cursor-pointer">
              <input
                type="checkbox"
                checked={includeTextOverlay}
                onChange={(e) => setIncludeTextOverlay(e.target.checked)}
                className="accent-blue-600"
              />
              {includeTextOverlay ? "Có chữ giới thiệu SP trên ảnh" : "Ảnh nền sạch — tự chèn chữ sau"}
            </label>
            <button
              type="button"
              onClick={copyPrompt}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded border border-studio-border hover:bg-studio-muted text-[11px] font-medium"
            >
              {copiedPrompt ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
              {copiedPrompt ? "Đã copy" : "Copy Prompt"}
            </button>
          </div>
        </div>
        <pre className="p-3 rounded bg-studio-bg border border-studio-border text-[11px] font-mono whitespace-pre-wrap leading-relaxed text-studio-ink-muted">
          {generatedPrompt}
        </pre>
      </div>

      {/* Real Media Asset Upload */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-3">
        <div className="flex items-center justify-between gap-2">
          <div className="text-xs font-semibold">Tải ảnh / video thật lên Preview (Cloudflare R2)</div>
          <label className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium cursor-pointer">
            {busy === "upload" ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Upload className="w-3.5 h-3.5 text-studio-accent" />}
            Chọn tệp (JPG/PNG/WebP/MP4)
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp,video/mp4,video/webm,video/quicktime"
              className="hidden"
              onChange={handleUploadAsset}
            />
          </label>
        </div>

        {variant.assets.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {variant.assets.map((asset) => (
              <div
                key={asset.id}
                className="p-2 rounded border border-studio-border bg-studio-bg flex items-center justify-between gap-2 text-xs"
              >
                <div className="flex items-center gap-2 min-w-0">
                  {asset.kind === "image" && (
                    <img
                      src={resolveMediaUrl(asset.storage_url)}
                      alt={asset.file_name}
                      className="w-10 h-10 rounded object-cover shrink-0"
                    />
                  )}
                  <div className="min-w-0">
                    <div className="font-medium truncate">{asset.file_name}</div>
                    <div className="text-[11px] text-studio-ink-muted font-mono">
                      {(asset.file_size / 1024).toFixed(1)}KB
                      {asset.width && asset.height ? ` · ${asset.width}×${asset.height}` : ""}
                    </div>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => handleDeleteAsset(asset.id)}
                  className="p-1 text-studio-ink-muted hover:text-rose-400"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="flex flex-wrap items-center justify-end gap-2">
        <button
          type="button"
          disabled={busy !== null}
          onClick={handleSavePlan}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
        >
          {busy === "save" && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
          Lưu Media Plan
        </button>
        <button
          type="button"
          onClick={onNextStep}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90"
        >
          Sang Kiểm tra &amp; Xuất
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  );
}
