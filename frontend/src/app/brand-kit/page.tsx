"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Check, ChevronDown, ChevronRight, Loader2, Plus, Star, Trash2 } from "lucide-react";
import { ApiClientError, creatorApi } from "@/lib/creator-api";
import { BRAND_STARTER_PRESETS, BrandKit, BrandKitPayload } from "@/lib/creator-types";
import { gsap, prefersReducedMotion, useGSAP } from "@/lib/gsap";

const EMPTY_FORM: BrandKitPayload = {
  shop_name: "",
  tagline: "",
  tone: "",
  brand_voice: "",
  forbidden_claims: "",
  default_cta: "",
  heading_font: "Be Vietnam Pro",
  body_font: "Inter",
  bg_color: "#FAFAFA",
  text_color: "#09090B",
  accent_color: "#2563EB",
  visual_style: "",
  logo_position_note: "",
  is_default: true,
};

export default function BrandKitPage() {
  const [kits, setKits] = useState<BrandKit[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [form, setForm] = useState<BrandKitPayload>(EMPTY_FORM);
  const [showVisualSection, setShowVisualSection] = useState(false);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      if (loading || prefersReducedMotion()) return;
      gsap.from("[data-gsap='brand-block']", {
        y: 14,
        autoAlpha: 0,
        duration: 0.36,
        stagger: 0.07,
        ease: "power2.out",
        clearProps: "transform,opacity,visibility",
      });
    },
    { scope: containerRef, dependencies: [loading], revertOnUpdate: true }
  );

  const loadKits = useCallback(async () => {
    setLoading(true);
    try {
      const list = await creatorApi.listBrandKits();
      setKits(list);
      if (list.length > 0 && !selectedId) {
        const active = list.find((k) => k.is_default) || list[0];
        setSelectedId(active.id);
        setForm({ ...active });
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể tải Brand Kits.");
    } finally {
      setLoading(false);
    }
  }, [selectedId]);

  useEffect(() => {
    loadKits();
  }, [loadKits]);

  const selectKit = (kit: BrandKit) => {
    setSelectedId(kit.id);
    setForm({
      shop_name: kit.shop_name,
      tagline: kit.tagline,
      tone: kit.tone,
      brand_voice: kit.brand_voice,
      forbidden_claims: kit.forbidden_claims,
      default_cta: kit.default_cta,
      heading_font: kit.heading_font,
      body_font: kit.body_font,
      bg_color: kit.bg_color,
      text_color: kit.text_color,
      accent_color: kit.accent_color,
      visual_style: kit.visual_style,
      logo_position_note: kit.logo_position_note,
      is_default: kit.is_default,
    });
    setError(null);
    setSuccessMsg(null);
  };

  const handleNewKit = () => {
    setSelectedId(null);
    setForm({ ...EMPTY_FORM, is_default: kits.length === 0 });
    setError(null);
    setSuccessMsg(null);
  };

  const applyPreset = (preset: BrandKitPayload) => {
    setForm((prev) => ({ ...preset, is_default: prev.is_default }));
    setSuccessMsg(`Đã nạp mẫu "${preset.shop_name}". Bấm Lưu để áp dụng.`);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const saved = selectedId
        ? await creatorApi.updateBrandKit(selectedId, form)
        : await creatorApi.createBrandKit(form);
      const updated = await creatorApi.listBrandKits();
      setKits(updated);
      setSelectedId(saved.id);
      setForm({ ...saved });
      setSuccessMsg("Đã lưu Brand Guidelines thành công.");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể lưu Brand Kit.");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!window.confirm("Xóa Brand Kit này?")) return;
    try {
      await creatorApi.deleteBrandKit(id);
      const remaining = await creatorApi.listBrandKits();
      setKits(remaining);
      if (remaining.length > 0) {
        selectKit(remaining[0]);
      } else {
        handleNewKit();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể xóa Brand Kit.");
    }
  };

  return (
    <div ref={containerRef} className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold tracking-[-0.025em]">Brand Guidelines</h1>
        <button
          type="button"
          onClick={handleNewKit}
          className="inline-flex items-center gap-1.5 px-3 py-2 rounded-md bg-studio-accent text-white text-sm font-medium self-start"
        >
          <Plus className="w-4 h-4" />
          Tạo Brand Kit mới
        </button>
      </div>

      {/* Fictional Starter Preset Strip */}
      <div className="p-3 rounded-lg border border-studio-border bg-studio-surface flex flex-wrap items-center gap-2">
        <span className="text-xs font-medium text-studio-ink-muted mr-1">Mẫu gợi ý:</span>
        {BRAND_STARTER_PRESETS.map((preset) => (
          <button
            key={preset.shop_name}
            type="button"
            onClick={() => applyPreset(preset)}
            className="inline-flex items-center gap-2 px-2.5 py-1.5 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium transition-colors"
          >
            <span className="flex items-center -space-x-1">
              <span className="w-3 h-3 rounded-full border border-black/20" style={{ background: preset.bg_color }} />
              <span className="w-3 h-3 rounded-full border border-black/20" style={{ background: preset.accent_color }} />
            </span>
            {preset.shop_name}
          </button>
        ))}
      </div>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-sm">
          {error}
        </div>
      )}
      {successMsg && (
        <div className="p-3 rounded-xl border border-emerald-500/40 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 text-sm flex items-center gap-2">
          <Check className="w-4 h-4" />
          {successMsg}
        </div>
      )}

      {loading ? (
        <div className="p-10 text-center text-sm text-studio-ink-muted flex items-center justify-center gap-2">
          <Loader2 className="w-4 h-4 animate-spin" />
          Đang tải Brand Kits...
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left 7-col Form */}
          <form
            onSubmit={handleSave}
            data-gsap="brand-block"
            className="lg:col-span-7 space-y-5 p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-[0_6px_24px_rgba(30,41,85,0.05)]"
          >
            <div className="space-y-3">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-studio-ink-muted">
                1. Định vị &amp; Giọng văn
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium mb-1">Tên thương hiệu / Shop *</label>
                  <input
                    type="text"
                    required
                    value={form.shop_name}
                    onChange={(e) => setForm({ ...form, shop_name: e.target.value })}
                    placeholder="VD: Luna Botanical"
                    className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Tagline</label>
                  <input
                    type="text"
                    value={form.tagline}
                    onChange={(e) => setForm({ ...form, tagline: e.target.value })}
                    placeholder="Dịu lành từ thiên nhiên"
                    className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Tone giọng (Tone)</label>
                <input
                  type="text"
                  value={form.tone}
                  onChange={(e) => setForm({ ...form, tone: e.target.value })}
                  placeholder="tinh tế, chân thực, am hiểu thành phần"
                  className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Quy tắc xưng hô &amp; Giọng văn (Brand Voice)</label>
                <textarea
                  rows={2}
                  value={form.brand_voice}
                  onChange={(e) => setForm({ ...form, brand_voice: e.target.value })}
                  className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Cam kết cấm / Từ nhạy cảm (Forbidden Claims)</label>
                <textarea
                  rows={2}
                  value={form.forbidden_claims}
                  onChange={(e) => setForm({ ...form, forbidden_claims: e.target.value })}
                  className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
                />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">CTA mặc định</label>
                <input
                  type="text"
                  value={form.default_cta}
                  onChange={(e) => setForm({ ...form, default_cta: e.target.value })}
                  className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
                />
              </div>
            </div>

            <div className="pt-4 border-t border-studio-border space-y-3">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-studio-ink-muted">
                2. Hệ thống Màu sắc (60/30/10) &amp; Typography
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                {[
                  { key: "bg_color" as const, label: "Màu nền (60%)" },
                  { key: "text_color" as const, label: "Màu chữ (30%)" },
                  { key: "accent_color" as const, label: "Màu nhấn (10%)" },
                ].map((c) => (
                  <div key={c.key}>
                    <label className="block text-xs font-medium mb-1">{c.label}</label>
                    <div className="flex items-center gap-2">
                      <input
                        type="color"
                        value={/^#[0-9A-Fa-f]{6}$/.test(form[c.key]) ? form[c.key] : "#2563EB"}
                        onChange={(e) => setForm({ ...form, [c.key]: e.target.value.toUpperCase() })}
                        className="h-9 w-10 rounded border border-studio-border bg-transparent cursor-pointer"
                      />
                      <input
                        type="text"
                        value={form[c.key]}
                        onChange={(e) => setForm({ ...form, [c.key]: e.target.value })}
                        className="flex-1 min-w-0 px-2.5 py-2 rounded-md border border-studio-border bg-studio-bg text-xs font-mono uppercase outline-none focus:border-studio-accent"
                      />
                    </div>
                  </div>
                ))}
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium mb-1">Heading Font</label>
                  <input
                    type="text"
                    value={form.heading_font}
                    onChange={(e) => setForm({ ...form, heading_font: e.target.value })}
                    className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Body Font</label>
                  <input
                    type="text"
                    value={form.body_font}
                    onChange={(e) => setForm({ ...form, body_font: e.target.value })}
                    className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none"
                  />
                </div>
              </div>
            </div>

            <div className="pt-4 border-t border-studio-border space-y-3">
              <button
                type="button"
                onClick={() => setShowVisualSection((v) => !v)}
                className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-studio-ink-muted hover:text-studio-ink"
              >
                {showVisualSection ? <ChevronDown className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
                3. Quy tắc hình ảnh, Logo &amp; Guardrails
              </button>
              {showVisualSection && (
                <div className="space-y-3 pt-1">
                  <div>
                    <label className="block text-xs font-medium mb-1">Phong cách hình ảnh (Visual Style)</label>
                    <textarea
                      rows={2}
                      value={form.visual_style}
                      onChange={(e) => setForm({ ...form, visual_style: e.target.value })}
                      className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium mb-1">Ghi chú vị trí Logo</label>
                    <input
                      type="text"
                      value={form.logo_position_note}
                      onChange={(e) => setForm({ ...form, logo_position_note: e.target.value })}
                      className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none"
                    />
                  </div>
                </div>
              )}

              <label className="flex items-center gap-2 text-sm pt-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={form.is_default}
                  onChange={(e) => setForm({ ...form, is_default: e.target.checked })}
                  className="rounded border-studio-border accent-blue-600"
                />
                Đặt làm Brand Kit mặc định cho toàn bộ Brief &amp; AI mới
              </label>
            </div>

            <div className="pt-2 flex items-center justify-end gap-2">
              <button
                type="submit"
                disabled={saving}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-md bg-studio-accent text-white text-sm font-medium hover:opacity-90 disabled:opacity-50"
              >
                {saving && <Loader2 className="w-4 h-4 animate-spin" />}
                {selectedId ? "Cập nhật Brand Kit" : "Lưu Brand Kit mới"}
              </button>
            </div>
          </form>

          {/* Right 5-col Sticky Brand Card + Switcher */}
          <div data-gsap="brand-block" className="lg:col-span-5 space-y-4 lg:sticky lg:top-6">
            <div className="rounded-2xl border border-studio-border bg-studio-surface p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] space-y-4">
              <div className="text-xs font-semibold uppercase tracking-wider text-studio-ink-muted">
                Brand Identity Card (Live)
              </div>

              <div
                className="rounded-lg p-5 border border-black/10 space-y-3 transition-colors"
                style={{ backgroundColor: form.bg_color, color: form.text_color }}
              >
                <div className="flex items-center justify-between gap-2">
                  <span
                    className="px-2 py-0.5 rounded text-[11px] font-medium text-white"
                    style={{ backgroundColor: form.accent_color }}
                  >
                    60 / 30 / 10
                  </span>
                  <span className="text-[11px] font-mono opacity-75">
                    {form.heading_font} · {form.body_font}
                  </span>
                </div>
                <div>
                  <h3 className="text-lg font-semibold leading-snug">
                    {form.shop_name || "Tên thương hiệu của bạn"}
                  </h3>
                  <p className="text-xs opacity-80 mt-0.5">
                    {form.tagline || "Tagline ngắn gọn của thương hiệu"}
                  </p>
                </div>
                <p className="text-xs leading-relaxed opacity-90">
                  {form.brand_voice || "Mô tả cách xưng hô và giọng văn nhất quán trên Facebook & TikTok."}
                </p>
                <div className="pt-2">
                  <span
                    className="inline-block px-3 py-1.5 rounded text-xs font-medium text-white"
                    style={{ backgroundColor: form.accent_color }}
                  >
                    {form.default_cta || "CTA mặc định"}
                  </span>
                </div>
              </div>

              {/* 60/30/10 visual bar */}
              <div className="h-3 rounded-full overflow-hidden flex border border-studio-border">
                <div style={{ width: "60%", backgroundColor: form.bg_color }} title="60% Background" />
                <div style={{ width: "30%", backgroundColor: form.text_color }} title="30% Ink" />
                <div style={{ width: "10%", backgroundColor: form.accent_color }} title="10% Accent" />
              </div>
            </div>

            {/* Saved Brand Kits List */}
            <div className="rounded-2xl border border-studio-border bg-studio-surface p-5 shadow-[0_6px_24px_rgba(30,41,85,0.05)] space-y-3">
              <div className="text-xs font-semibold uppercase tracking-wider text-studio-ink-muted">
                Bộ Brand Kit đã lưu ({kits.length})
              </div>
              <div className="space-y-2">
                {kits.map((kit) => (
                  <div
                    key={kit.id}
                    className={`p-3 rounded-md border flex items-center justify-between gap-2 cursor-pointer transition-colors ${
                      selectedId === kit.id
                        ? "border-studio-accent bg-studio-accent/10"
                        : "border-studio-border hover:bg-studio-muted/50"
                    }`}
                    onClick={() => selectKit(kit)}
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-1.5 text-sm font-medium truncate">
                        {kit.is_default && <Star className="w-3.5 h-3.5 text-amber-400 fill-amber-400 shrink-0" />}
                        <span className="truncate">{kit.shop_name}</span>
                      </div>
                      <div className="text-xs text-studio-ink-muted font-mono">
                        {kit.bg_color} · {kit.accent_color}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(kit.id);
                      }}
                      title="Xóa Brand Kit"
                      className="p-1.5 rounded text-studio-ink-muted hover:text-rose-400"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
