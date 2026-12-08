"use client";

import { useState } from "react";
import {
  Bookmark,
  ChevronLeft,
  ChevronRight,
  Eye,
  Heart,
  MessageCircle,
  Music2,
  Share2,
  ShieldAlert,
} from "lucide-react";
import { resolveMediaUrl } from "@/lib/creator-api";
import { BrandKit, VariantRead } from "@/lib/creator-types";

export function PlatformPreview({
  variant,
  brandKit,
}: {
  variant: VariantRead | null;
  brandKit: BrandKit | null;
}) {
  const [slideIdx, setSlideIdx] = useState(0);
  const [showSafeZones, setShowSafeZones] = useState(true);

  if (!variant) {
    return (
      <div className="p-4 rounded-lg border border-dashed border-studio-border text-xs text-studio-ink-muted text-center">
        Chưa có biến thể nào để hiển thị Preview. Hãy tạo bản nháp ở Bước 2 hoặc Bước 3.
      </div>
    );
  }

  const images = variant.assets.filter((a) => a.kind === "image");
  const videos = variant.assets.filter((a) => a.kind === "video");
  const safeIdx = images.length > 0 ? slideIdx % images.length : 0;
  const shopName = brandKit?.shop_name || "AutoContent Brand";
  const bg = variant.image_plan?.colors?.bg || brandKit?.bg_color || "#F8F6F1";
  const text = variant.image_plan?.colors?.text || brandKit?.text_color || "#1F2421";
  const accent = variant.image_plan?.colors?.accent || brandKit?.accent_color || "#5E7461";

  return (
    <div className="space-y-3">
      <div className="px-2.5 py-1.5 rounded-lg border border-amber-500/30 bg-amber-50 dark:bg-amber-500/10 text-[11px] text-amber-800 dark:text-amber-300 flex items-center gap-1.5">
        <ShieldAlert className="w-3.5 h-3.5 shrink-0" />
        <span>Preview mô phỏng — Chỉ mang tính tham khảo bố cục</span>
      </div>

      {variant.platform === "facebook" ? (
        <div className="rounded-lg border border-studio-border bg-white text-zinc-900 overflow-hidden shadow-sm">
          {/* FB Header */}
          <div className="p-3 flex items-center gap-2.5">
            <div
              className="w-9 h-9 rounded-full grid place-items-center text-xs font-semibold text-white shrink-0"
              style={{ backgroundColor: accent }}
            >
              {shopName.slice(0, 2).toUpperCase()}
            </div>
            <div className="min-w-0">
              <div className="text-xs font-semibold truncate">{shopName}</div>
              <div className="text-[11px] text-zinc-500">Vừa xong · Công khai</div>
            </div>
          </div>

          {/* Caption */}
          <div className="px-3 pb-3 text-xs leading-relaxed whitespace-pre-wrap space-y-2">
            {variant.hook && <p className="font-medium">{variant.hook}</p>}
            {variant.context && <p className="text-zinc-700">{variant.context}</p>}
            {variant.body && <p>{variant.body}</p>}
            {variant.cta && <p className="font-medium">{variant.cta}</p>}
            {variant.hashtags.length > 0 && (
              <p className="text-blue-600 font-medium">{variant.hashtags.join(" ")}</p>
            )}
          </div>

          {/* Media Area */}
          {videos.length > 0 ? (
            <video
              controls
              src={resolveMediaUrl(videos[0].storage_url)}
              className="w-full max-h-72 bg-black"
            />
          ) : images.length > 0 ? (
            <div className="relative bg-zinc-100">
              <img
                src={resolveMediaUrl(images[safeIdx].storage_url)}
                alt={images[safeIdx].file_name}
                className="w-full aspect-[4/5] object-cover"
              />
              {images.length > 1 && (
                <div className="absolute inset-x-2 top-1/2 -translate-y-1/2 flex justify-between">
                  <button
                    type="button"
                    onClick={() => setSlideIdx((i) => (i - 1 + images.length) % images.length)}
                    className="p-1.5 rounded-full bg-black/60 text-white"
                  >
                    <ChevronLeft className="w-4 h-4" />
                  </button>
                  <button
                    type="button"
                    onClick={() => setSlideIdx((i) => (i + 1) % images.length)}
                    className="p-1.5 rounded-full bg-black/60 text-white"
                  >
                    <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div
              className="aspect-[4/5] p-5 flex flex-col justify-between border-t border-zinc-200"
              style={{ backgroundColor: bg, color: text }}
            >
              <div className="flex items-center justify-between text-[10px] font-mono uppercase opacity-75">
                <span>{variant.image_plan?.image_type || variant.format}</span>
                <span>{shopName}</span>
              </div>
              <div className="space-y-2.5 my-auto">
                <h4 className="text-base font-bold leading-snug">
                  {variant.image_plan?.headline || variant.cover_text || variant.hook || "Tiêu đề ảnh 4:5"}
                </h4>
                {variant.image_plan?.supportingText && (
                  <p className="text-xs whitespace-pre-wrap opacity-90 leading-relaxed">
                    {variant.image_plan.supportingText}
                  </p>
                )}
              </div>
              <div className="space-y-1.5">
                {variant.image_plan?.cta && (
                  <span
                    className="inline-block px-2.5 py-1 rounded text-[11px] font-medium text-white"
                    style={{ backgroundColor: accent }}
                  >
                    {variant.image_plan.cta}
                  </span>
                )}
                {variant.image_plan?.keyVisual && (
                  <p className="text-[10px] opacity-70 line-clamp-2">
                    Visual: {variant.image_plan.keyVisual}
                  </p>
                )}
              </div>
            </div>
          )}

          {/* Neutral footer (no fake counts) */}
          <div className="px-3 py-2 border-t border-zinc-200 flex items-center justify-around text-[11px] text-zinc-500 font-medium">
            <span>Thích (--)</span>
            <span>Bình luận (--)</span>
            <span>Chia sẻ (--)</span>
          </div>
        </div>
      ) : (
        /* TikTok 9:16 Frame */
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-[11px] text-studio-ink-muted">Khung 9:16 (TikTok / Reels)</span>
            <button
              type="button"
              onClick={() => setShowSafeZones((s) => !s)}
              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] border ${
                showSafeZones
                  ? "border-studio-accent text-studio-accent bg-studio-accent/10"
                  : "border-studio-border text-studio-ink-muted"
              }`}
            >
              <Eye className="w-3 h-3" />
              Safe Zone
            </button>
          </div>

          <div className="mx-auto max-w-[300px] aspect-[9/16] rounded-xl bg-zinc-950 text-white relative overflow-hidden border border-zinc-800 shadow-lg flex flex-col justify-between">
            {videos.length > 0 ? (
              <video
                controls
                src={resolveMediaUrl(videos[0].storage_url)}
                className="absolute inset-0 w-full h-full object-cover"
              />
            ) : images.length > 0 ? (
              <img
                src={resolveMediaUrl(images[safeIdx].storage_url)}
                alt={images[safeIdx].file_name}
                className="absolute inset-0 w-full h-full object-cover"
              />
            ) : (
              <div className="absolute inset-0 p-5 flex flex-col items-center justify-center text-center bg-gradient-to-b from-zinc-900 via-zinc-950 to-black">
                <span className="px-2 py-0.5 rounded bg-white/10 text-[10px] font-mono mb-3">
                  {variant.cover_text || "COVER TEXT 9:16"}
                </span>
                <p className="text-xs text-zinc-300 leading-relaxed max-w-[210px]">
                  {variant.video_plan?.scenes?.[0]?.visual ||
                    variant.image_plan?.keyVisual ||
                    "Khung hình mở đầu 3 giây"}
                </p>
              </div>
            )}

            {/* Safe zone overlays */}
            {showSafeZones && (
              <>
                <div className="pointer-events-none absolute top-0 inset-x-0 h-12 border-b border-dashed border-rose-400/50 bg-rose-500/10 text-[9px] text-rose-200 flex items-center justify-center">
                  Vùng thanh trạng thái (tránh đặt chữ)
                </div>
                <div className="pointer-events-none absolute right-0 top-24 bottom-24 w-14 border-l border-dashed border-amber-400/50 bg-amber-500/10 flex items-center justify-center">
                  <span className="-rotate-90 text-[9px] text-amber-200 whitespace-nowrap">
                    Vùng Icon
                  </span>
                </div>
              </>
            )}

            {/* Right Action Icons with neutral "--" counters */}
            <div className="relative z-10 mt-auto flex items-end justify-between p-3 bg-gradient-to-t from-black/85 via-black/40 to-transparent pt-12">
              <div className="pr-12 space-y-1 text-left">
                <div className="text-xs font-semibold">
                  @{shopName.toLowerCase().replace(/[^a-z0-9]/g, "").slice(0, 14) || "autocontent"}
                </div>
                <p className="text-[11px] leading-snug line-clamp-3">
                  {variant.hook || variant.body}
                </p>
                {variant.hashtags.length > 0 && (
                  <p className="text-[10px] text-sky-300 line-clamp-1">
                    {variant.hashtags.join(" ")}
                  </p>
                )}
                <div className="flex items-center gap-1 text-[10px] text-zinc-300 pt-0.5">
                  <Music2 className="w-3 h-3" />
                  <span className="truncate">
                    {variant.video_plan?.scenes?.[0]?.audio || "Âm thanh gốc"}
                  </span>
                </div>
              </div>

              <div className="flex flex-col items-center gap-2.5 text-[10px] font-mono">
                <div className="flex flex-col items-center">
                  <Heart className="w-4 h-4" />
                  <span>--</span>
                </div>
                <div className="flex flex-col items-center">
                  <MessageCircle className="w-4 h-4" />
                  <span>--</span>
                </div>
                <div className="flex flex-col items-center">
                  <Bookmark className="w-4 h-4" />
                  <span>--</span>
                </div>
                <div className="flex flex-col items-center">
                  <Share2 className="w-4 h-4" />
                  <span>--</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
