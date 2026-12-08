"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Download, Loader2, PackageCheck, Upload } from "lucide-react";
import { ApiClientError, creatorApi } from "@/lib/creator-api";
import { BatchImageItem } from "@/lib/creator-types";
import { gsap, prefersReducedMotion, useGSAP } from "@/lib/gsap";

const PRESET_STORAGE_KEY = "autocontent_image_tools_preset_v1";

interface ImageToolsPreset {
  watermarkText: string;
  watermarkMode: "corner" | "tiled";
  watermarkColor: string;
  watermarkOpacity: number;
  watermarkFontSizePct: number;
  watermarkAngle: number;
  watermarkXPct: number;
  watermarkYPct: number;
  logoXPct: number;
  logoYPct: number;
  logoScalePct: number;
  logoOpacity: number;
  maxWidth: number;
  outputFormat: "webp" | "jpeg" | "png";
  quality: number;
  targetKb: number;
}

const DEFAULT_PRESET: ImageToolsPreset = {
  watermarkText: "Luna Botanical",
  watermarkMode: "corner",
  watermarkColor: "#FFFFFF",
  watermarkOpacity: 0.55,
  watermarkFontSizePct: 4.5,
  watermarkAngle: -25,
  watermarkXPct: 76,
  watermarkYPct: 90,
  logoXPct: 86,
  logoYPct: 14,
  logoScalePct: 16,
  logoOpacity: 0.9,
  maxWidth: 1280,
  outputFormat: "webp",
  quality: 86,
  targetKb: 220,
};

export default function ImageToolsPage() {
  const [preset, setPreset] = useState<ImageToolsPreset>(DEFAULT_PRESET);
  const [files, setFiles] = useState<File[]>([]);
  const [logoFile, setLogoFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [logoUrl, setLogoUrl] = useState<string | null>(null);

  const [results, setResults] = useState<BatchImageItem[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dragTarget, setDragTarget] = useState<"logo" | "text" | null>(null);

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const baseImgRef = useRef<HTMLImageElement | null>(null);
  const logoImgRef = useRef<HTMLImageElement | null>(null);
  const pageRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (prefersReducedMotion()) return;
      gsap.from("[data-gsap='media-panel']", {
        y: 14,
        autoAlpha: 0,
        duration: 0.36,
        stagger: 0.08,
        ease: "power2.out",
        clearProps: "transform,opacity,visibility",
      });
    },
    { scope: pageRef }
  );

  useGSAP(
    () => {
      if (results.length === 0 || prefersReducedMotion()) return;
      gsap.from("[data-gsap='batch-item']", {
        y: 12,
        scale: 0.97,
        autoAlpha: 0,
        duration: 0.28,
        stagger: 0.05,
        ease: "power2.out",
        clearProps: "transform,opacity,visibility",
      });
    },
    { scope: pageRef, dependencies: [results.length], revertOnUpdate: true }
  );

  useEffect(() => {
    try {
      const raw = localStorage.getItem(PRESET_STORAGE_KEY);
      if (raw) {
        setPreset((prev) => ({ ...prev, ...JSON.parse(raw) }));
      }
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    try {
      localStorage.setItem(PRESET_STORAGE_KEY, JSON.stringify(preset));
    } catch {
      // ignore
    }
  }, [preset]);

  useEffect(() => {
    if (files.length === 0) {
      setPreviewUrl(null);
      baseImgRef.current = null;
      return;
    }
    const url = URL.createObjectURL(files[0]);
    setPreviewUrl(url);
    const img = new Image();
    img.onload = () => {
      baseImgRef.current = img;
      drawCanvas();
    };
    img.src = url;
    return () => URL.revokeObjectURL(url);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [files]);

  useEffect(() => {
    if (!logoFile) {
      setLogoUrl(null);
      logoImgRef.current = null;
      return;
    }
    const url = URL.createObjectURL(logoFile);
    setLogoUrl(url);
    const img = new Image();
    img.onload = () => {
      logoImgRef.current = img;
      drawCanvas();
    };
    img.src = url;
    return () => URL.revokeObjectURL(url);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [logoFile]);

  const drawCanvas = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    if (baseImgRef.current) {
      const img = baseImgRef.current;
      const ratio = Math.min(w / img.width, h / img.height);
      const dw = img.width * ratio;
      const dh = img.height * ratio;
      const dx = (w - dw) / 2;
      const dy = (h - dh) / 2;
      ctx.fillStyle = "#18181b";
      ctx.fillRect(0, 0, w, h);
      ctx.drawImage(img, dx, dy, dw, dh);
    } else {
      ctx.fillStyle = "#18181b";
      ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = "#71717a";
      ctx.font = "14px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("Tải ảnh sản phẩm để kéo thả Logo & Watermark trực tiếp", w / 2, h / 2);
    }

    // Draw logo
    if (logoImgRef.current) {
      const logo = logoImgRef.current;
      const targetW = Math.max(24, w * (preset.logoScalePct / 100));
      const targetH = targetW * (logo.height / logo.width);
      const lx = (preset.logoXPct / 100) * w - targetW / 2;
      const ly = (preset.logoYPct / 100) * h - targetH / 2;
      ctx.save();
      ctx.globalAlpha = preset.logoOpacity;
      ctx.drawImage(logo, lx, ly, targetW, targetH);
      ctx.strokeStyle = "rgba(59,130,246,0.75)";
      ctx.setLineDash([4, 3]);
      ctx.strokeRect(lx - 2, ly - 2, targetW + 4, targetH + 4);
      ctx.restore();
    }

    // Draw watermark text
    if (preset.watermarkText.trim()) {
      ctx.save();
      ctx.globalAlpha = preset.watermarkOpacity;
      ctx.fillStyle = preset.watermarkColor;
      const fontPx = Math.max(12, Math.round((preset.watermarkFontSizePct / 100) * w));
      ctx.font = `600 ${fontPx}px sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";

      if (preset.watermarkMode === "tiled") {
        const rad = (preset.watermarkAngle * Math.PI) / 180;
        for (let yy = 50; yy < h; yy += 110) {
          for (let xx = 70; xx < w; xx += 170) {
            ctx.save();
            ctx.translate(xx, yy);
            ctx.rotate(rad);
            ctx.fillText(preset.watermarkText, 0, 0);
            ctx.restore();
          }
        }
      } else {
        const tx = (preset.watermarkXPct / 100) * w;
        const ty = (preset.watermarkYPct / 100) * h;
        ctx.fillText(preset.watermarkText, tx, ty);
        ctx.strokeStyle = "rgba(16,185,129,0.7)";
        ctx.setLineDash([4, 3]);
        const tw = ctx.measureText(preset.watermarkText).width;
        ctx.strokeRect(tx - tw / 2 - 6, ty - fontPx / 2 - 4, tw + 12, fontPx + 8);
      }
      ctx.restore();
    }
  }, [preset]);

  useEffect(() => {
    drawCanvas();
  }, [drawCanvas, previewUrl, logoUrl]);

  const getPointerPct = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const xPct = Math.max(0, Math.min(100, ((e.clientX - rect.left) / rect.width) * 100));
    const yPct = Math.max(0, Math.min(100, ((e.clientY - rect.top) / rect.height) * 100));
    return { xPct: Number(xPct.toFixed(1)), yPct: Number(yPct.toFixed(1)) };
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const { xPct, yPct } = getPointerPct(e);
    e.currentTarget.setPointerCapture(e.pointerId);
    const distLogo = Math.hypot(xPct - preset.logoXPct, yPct - preset.logoYPct);
    const distText = Math.hypot(xPct - preset.watermarkXPct, yPct - preset.watermarkYPct);
    if (logoImgRef.current && distLogo <= distText) {
      setDragTarget("logo");
    } else {
      setDragTarget("text");
    }
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (!dragTarget) return;
    const { xPct, yPct } = getPointerPct(e);
    if (dragTarget === "logo") {
      setPreset((p) => ({ ...p, logoXPct: xPct, logoYPct: yPct }));
    } else if (preset.watermarkMode === "corner") {
      setPreset((p) => ({ ...p, watermarkXPct: xPct, watermarkYPct: yPct }));
    }
  };

  const buildFormData = (returnZip: boolean) => {
    const fd = new FormData();
    files.forEach((f) => fd.append("files", f));
    if (logoFile) fd.append("logo", logoFile);
    fd.append("watermark_text", preset.watermarkText);
    fd.append("watermark_mode", preset.watermarkMode);
    fd.append("watermark_color", preset.watermarkColor);
    fd.append("watermark_opacity", String(preset.watermarkOpacity));
    fd.append("watermark_font_size_pct", String(preset.watermarkFontSizePct));
    fd.append("watermark_angle", String(preset.watermarkAngle));
    fd.append("watermark_x_pct", String(preset.watermarkXPct));
    fd.append("watermark_y_pct", String(preset.watermarkYPct));
    fd.append("logo_x_pct", String(preset.logoXPct));
    fd.append("logo_y_pct", String(preset.logoYPct));
    fd.append("logo_scale_pct", String(preset.logoScalePct));
    fd.append("logo_opacity", String(preset.logoOpacity));
    fd.append("max_width", String(preset.maxWidth));
    fd.append("output_format", preset.outputFormat);
    fd.append("quality", String(preset.quality));
    fd.append("target_kb", String(preset.targetKb));
    fd.append("return_zip", returnZip ? "true" : "false");
    return fd;
  };

  const handleProcess = async (asZip: boolean) => {
    if (files.length === 0) {
      setError("Vui lòng chọn ít nhất 1 ảnh sản phẩm.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const fd = buildFormData(asZip);
      if (asZip) {
        await creatorApi.processImageBatchZip(fd);
      } else {
        const res = await creatorApi.processImageBatchPreview(fd);
        setResults(res.items);
      }
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể xử lý hàng loạt ảnh.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div ref={pageRef} className="space-y-6">
      <h1 className="text-2xl font-semibold tracking-[-0.025em]">Media Studio</h1>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-sm">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Controls */}
        <div
          data-gsap="media-panel"
          className="lg:col-span-5 space-y-4 p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-[0_6px_24px_rgba(30,41,85,0.05)]"
        >
          <div className="space-y-2">
            <label className="block text-xs font-semibold uppercase tracking-wider text-studio-ink-muted">
              1. Ảnh đầu vào
            </label>
            <label className="flex items-center justify-center gap-2 p-3 rounded-md border border-dashed border-studio-border hover:bg-studio-muted/50 cursor-pointer text-xs font-medium">
              <Upload className="w-4 h-4 text-studio-accent" />
              <span>{files.length > 0 ? `Đã chọn ${files.length} ảnh` : "Chọn nhiều ảnh (JPG/PNG/WebP)"}</span>
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                multiple
                className="hidden"
                onChange={(e) => setFiles(Array.from(e.target.files || []).slice(0, 10))}
              />
            </label>
            <label className="flex items-center justify-between gap-2 px-3 py-2 rounded-md border border-studio-border hover:bg-studio-muted/50 cursor-pointer text-xs">
              <span>{logoFile ? `Logo: ${logoFile.name}` : "Tải Logo PNG (tùy chọn)"}</span>
              <input
                type="file"
                accept="image/png,image/webp,image/jpeg"
                className="hidden"
                onChange={(e) => setLogoFile(e.target.files?.[0] || null)}
              />
            </label>
          </div>

          <div className="pt-3 border-t border-studio-border space-y-3">
            <div className="text-xs font-semibold uppercase tracking-wider text-studio-ink-muted">
              2. Chữ Watermark &amp; Logo
            </div>
            <input
              type="text"
              value={preset.watermarkText}
              onChange={(e) => setPreset({ ...preset, watermarkText: e.target.value })}
              placeholder="Nội dung watermark (để trống nếu không cần)"
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none"
            />
            <div className="grid grid-cols-2 gap-2">
              <select
                value={preset.watermarkMode}
                onChange={(e) =>
                  setPreset({ ...preset, watermarkMode: e.target.value as "corner" | "tiled" })
                }
                className="px-2.5 py-2 rounded-md border border-studio-border bg-studio-bg text-xs"
              >
                <option value="corner">Đơn điểm (kéo thả)</option>
                <option value="tiled">Lặp chéo toàn ảnh</option>
              </select>
              <input
                type="color"
                value={preset.watermarkColor}
                onChange={(e) => setPreset({ ...preset, watermarkColor: e.target.value })}
                className="w-full h-9 rounded border border-studio-border bg-transparent"
              />
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs">
              <label className="space-y-1">
                <span>Độ mờ chữ ({Math.round(preset.watermarkOpacity * 100)}%)</span>
                <input
                  type="range"
                  min={0.05}
                  max={1}
                  step={0.05}
                  value={preset.watermarkOpacity}
                  onChange={(e) => setPreset({ ...preset, watermarkOpacity: Number(e.target.value) })}
                  className="w-full"
                />
              </label>
              <label className="space-y-1">
                <span>Cỡ logo ({preset.logoScalePct}%)</span>
                <input
                  type="range"
                  min={5}
                  max={50}
                  step={1}
                  value={preset.logoScalePct}
                  onChange={(e) => setPreset({ ...preset, logoScalePct: Number(e.target.value) })}
                  className="w-full"
                />
              </label>
            </div>
          </div>

          <div className="pt-3 border-t border-studio-border space-y-3">
            <div className="text-xs font-semibold uppercase tracking-wider text-studio-ink-muted">
              3. Nén &amp; Xuất tệp
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>
                <label className="block mb-1">Chiều rộng tối đa (px)</label>
                <input
                  type="number"
                  min={320}
                  max={4096}
                  value={preset.maxWidth}
                  onChange={(e) => setPreset({ ...preset, maxWidth: Number(e.target.value) })}
                  className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-bg font-mono"
                />
              </div>
              <div>
                <label className="block mb-1">Định dạng</label>
                <select
                  value={preset.outputFormat}
                  onChange={(e) =>
                    setPreset({
                      ...preset,
                      outputFormat: e.target.value as "webp" | "jpeg" | "png",
                    })
                  }
                  className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-bg"
                >
                  <option value="webp">WebP (Nhẹ nhất)</option>
                  <option value="jpeg">JPEG</option>
                  <option value="png">PNG</option>
                </select>
              </div>
              <div>
                <label className="block mb-1">Chất lượng (1–100)</label>
                <input
                  type="number"
                  min={1}
                  max={100}
                  value={preset.quality}
                  onChange={(e) => setPreset({ ...preset, quality: Number(e.target.value) })}
                  className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-bg font-mono"
                />
              </div>
              <div>
                <label className="block mb-1">Target KB (0 = tắt)</label>
                <input
                  type="number"
                  min={0}
                  value={preset.targetKb}
                  onChange={(e) => setPreset({ ...preset, targetKb: Number(e.target.value) })}
                  className="w-full px-2.5 py-1.5 rounded border border-studio-border bg-studio-bg font-mono"
                />
              </div>
            </div>

            <div className="flex flex-wrap gap-2 pt-2">
              <button
                type="button"
                disabled={busy}
                onClick={() => handleProcess(false)}
                className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
              >
                {busy && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                Xem trước kết quả
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => handleProcess(true)}
                className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90 disabled:opacity-50"
              >
                <Download className="w-3.5 h-3.5" />
                Tải tất cả (.zip)
              </button>
            </div>
          </div>
        </div>

        {/* Right Interactive Canvas + Output */}
        <div data-gsap="media-panel" className="lg:col-span-7 space-y-4">
          <div className="rounded-2xl border border-studio-border bg-studio-surface p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] space-y-2">
            <div className="flex items-center justify-between text-xs text-studio-ink-muted">
              <span>Preview Canvas</span>
              <span className="font-mono tabular-nums">
                Logo {preset.logoXPct}%/{preset.logoYPct}% · Text {preset.watermarkXPct}%/{preset.watermarkYPct}%
              </span>
            </div>
            <canvas
              ref={canvasRef}
              width={640}
              height={420}
              onPointerDown={handlePointerDown}
              onPointerMove={handlePointerMove}
              onPointerUp={() => setDragTarget(null)}
              onPointerCancel={() => setDragTarget(null)}
              className="w-full rounded-md border border-studio-border cursor-move touch-none bg-zinc-900"
            />
          </div>

          {results.length > 0 && (
            <div className="rounded-2xl border border-studio-border bg-studio-surface p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] space-y-3">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                <PackageCheck className="w-4 h-4" />
                Đã xử lý {results.length} ảnh
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {results.map((item, idx) => {
                  const reduction =
                    item.original_bytes > 0
                      ? Math.round((1 - item.output_bytes / item.original_bytes) * 100)
                      : 0;
                  return (
                    <div
                      key={`${item.output_filename}-${idx}`}
                      data-gsap="batch-item"
                      className="p-2.5 rounded-md border border-studio-border bg-studio-bg space-y-2"
                    >
                      <img
                        src={item.data_url}
                        alt={item.output_filename}
                        className="w-full h-36 object-contain rounded bg-black/40"
                      />
                      <div className="flex items-center justify-between gap-2 text-xs">
                        <div className="min-w-0">
                          <div className="font-medium truncate">{item.output_filename}</div>
                          <div className="text-studio-ink-muted font-mono tabular-nums">
                            {item.output_width}×{item.output_height} · {(item.output_bytes / 1024).toFixed(1)}KB (
                            {reduction >= 0 ? `-${reduction}%` : `+${Math.abs(reduction)}%`})
                          </div>
                        </div>
                        <a
                          href={item.data_url}
                          download={item.output_filename}
                          className="p-1.5 rounded border border-studio-border hover:bg-studio-muted shrink-0"
                          title="Tải ảnh này"
                        >
                          <Download className="w-3.5 h-3.5" />
                        </a>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
