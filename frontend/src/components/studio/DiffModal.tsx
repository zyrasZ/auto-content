"use client";

import { useEffect, useRef, useState } from "react";
import { Check, Sparkles, X } from "lucide-react";
import { gsap, prefersReducedMotion, useGSAP } from "@/lib/gsap";

export function DiffModal({
  open,
  target,
  originalText,
  proposals,
  isMock,
  warning,
  onCancel,
  onApply,
}: {
  open: boolean;
  target: string;
  originalText: string;
  proposals: string[];
  isMock: boolean;
  warning: string;
  onCancel: () => void;
  onApply: (chosen: string) => void;
}) {
  const [selectedIdx, setSelectedIdx] = useState(0);
  const modalScopeRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (!open || prefersReducedMotion()) return;
      gsap.from("[data-gsap='diff-card']", {
        scale: 0.96,
        y: 12,
        autoAlpha: 0,
        duration: 0.24,
        ease: "power3.out",
        clearProps: "transform,opacity,visibility",
      });
      gsap.from("[data-gsap='diff-proposal']", {
        y: 8,
        autoAlpha: 0,
        duration: 0.22,
        stagger: 0.05,
        delay: 0.06,
        ease: "power2.out",
        clearProps: "transform,opacity,visibility",
      });
    },
    { scope: modalScopeRef, dependencies: [open], revertOnUpdate: true }
  );

  useEffect(() => {
    setSelectedIdx(0);
  }, [proposals, open]);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        onCancel();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onCancel]);

  if (!open) return null;

  return (
    <div
      ref={modalScopeRef}
      role="dialog"
      aria-modal="true"
      aria-label="So sánh & chọn phương án viết lại"
      className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4"
    >
      <div
        data-gsap="diff-card"
        className="w-full max-w-2xl rounded-2xl border border-studio-border bg-studio-surface shadow-2xl overflow-hidden flex flex-col max-h-[85vh]"
      >
        <div className="px-4 py-3 border-b border-studio-border flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-studio-accent" />
            <h3 className="text-sm font-semibold">
              Đề xuất viết lại phần <span className="font-mono uppercase">{target}</span>
            </h3>
            {isMock && (
              <span className="px-1.5 py-0.5 rounded text-[10px] font-mono border border-amber-500/30 bg-amber-50 dark:bg-amber-500/10 text-amber-700 dark:text-amber-400">
                Template/Mock
              </span>
            )}
          </div>
          <button
            type="button"
            onClick={onCancel}
            className="p-1 rounded hover:bg-studio-muted text-studio-ink-muted"
            aria-label="Đóng"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-4 overflow-y-auto space-y-4 text-sm">
          {warning && (
            <div className="p-2.5 rounded border border-amber-500/30 bg-amber-50 dark:bg-amber-500/10 text-amber-800 dark:text-amber-300 text-xs">
              {warning}
            </div>
          )}

          <div>
            <div className="text-[11px] font-semibold uppercase tracking-wider text-studio-ink-muted mb-1">
              Bản gốc hiện tại
            </div>
            <div className="p-3 rounded-md border border-studio-border bg-studio-bg text-xs whitespace-pre-wrap text-studio-ink-muted">
              {originalText || "(Trống)"}
            </div>
          </div>

          <div className="space-y-2">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-studio-ink-muted">
              Chọn 1 phương án áp dụng ({proposals.length})
            </div>
            {proposals.map((prop, idx) => {
              const active = idx === selectedIdx;
              return (
                <button
                  key={idx}
                  type="button"
                  data-gsap="diff-proposal"
                  onClick={() => setSelectedIdx(idx)}
                  className={`w-full text-left p-3 rounded-md border transition-colors ${
                    active
                      ? "border-studio-accent bg-studio-accent/10"
                      : "border-studio-border bg-studio-bg hover:bg-studio-muted/40"
                  }`}
                >
                  <div className="flex items-center justify-between text-[11px] font-mono text-studio-ink-muted mb-1">
                    <span>Phương án #{idx + 1}</span>
                    {active && <Check className="w-3.5 h-3.5 text-studio-accent" />}
                  </div>
                  <div className="text-xs whitespace-pre-wrap leading-relaxed">{prop}</div>
                </button>
              );
            })}
          </div>
        </div>

        <div className="px-4 py-3 border-t border-studio-border flex items-center justify-end gap-2">
          <button
            type="button"
            onClick={onCancel}
            className="px-3 py-1.5 rounded-md border border-studio-border text-xs font-medium hover:bg-studio-muted"
          >
            Hủy (Esc)
          </button>
          <button
            type="button"
            disabled={proposals.length === 0}
            onClick={() => onApply(proposals[selectedIdx] || "")}
            className="px-4 py-1.5 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90 disabled:opacity-50"
          >
            Áp dụng phương án #{selectedIdx + 1}
          </button>
        </div>
      </div>
    </div>
  );
}
