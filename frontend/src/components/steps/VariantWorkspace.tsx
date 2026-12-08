"use client";

import { useEffect, useState } from "react";
import { ArrowRight, Check, History, Loader2, RotateCcw, Sparkles } from "lucide-react";
import { ApiClientError, creatorApi } from "@/lib/creator-api";
import { RevisionRead, VariantRead } from "@/lib/creator-types";
import { DiffModal } from "@/components/studio/DiffModal";

export function VariantWorkspace({
  variant,
  isAdvancedMode,
  onDraftChange,
  onVariantSaved,
  onNextStep,
}: {
  variant: VariantRead | null;
  isAdvancedMode: boolean;
  onDraftChange: (draft: VariantRead | null) => void;
  onVariantSaved: (updated: VariantRead) => void;
  onNextStep: () => void;
}) {
  const [hook, setHook] = useState("");
  const [context, setContext] = useState("");
  const [body, setBody] = useState("");
  const [cta, setCta] = useState("");
  const [hashtagsText, setHashtagsText] = useState("");
  const [keywordsText, setKeywordsText] = useState("");
  const [coverText, setCoverText] = useState("");

  const [revisions, setRevisions] = useState<RevisionRead[]>([]);
  const [saving, setSaving] = useState(false);
  const [savedOk, setSavedOk] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [rewriting, setRewriting] = useState(false);
  const [diffState, setDiffState] = useState<{
    open: boolean;
    target: string;
    originalText: string;
    proposals: string[];
    isMock: boolean;
    warning: string;
  }>({ open: false, target: "hook", originalText: "", proposals: [], isMock: false, warning: "" });

  useEffect(() => {
    if (!variant) return;
    setHook(variant.hook || "");
    setContext(variant.context || "");
    setBody(variant.body || "");
    setCta(variant.cta || "");
    setHashtagsText((variant.hashtags || []).join(" "));
    setKeywordsText((variant.keywords || []).join(", "));
    setCoverText(variant.cover_text || "");
    setSavedOk(false);

    creatorApi
      .listRevisions(variant.id)
      .then(setRevisions)
      .catch(() => setRevisions([]));
  }, [variant?.id]);

  // Stream live keystrokes into Right Panel PlatformPreview without network chatter
  useEffect(() => {
    if (!variant) {
      onDraftChange(null);
      return;
    }
    const tags = hashtagsText
      .split(/\s+/)
      .map((s) => s.trim())
      .filter(Boolean)
      .map((t) => (t.startsWith("#") ? t : `#${t}`));
    onDraftChange({
      ...variant,
      hook,
      context,
      body,
      cta,
      hashtags: tags,
      cover_text: coverText,
    });
  }, [hook, context, body, cta, hashtagsText, coverText, variant, onDraftChange]);

  if (!variant) {
    return (
      <div className="p-6 rounded-lg border border-dashed border-studio-border text-center text-xs text-studio-ink-muted">
        Chưa có bản nháp cho nền tảng đang chọn. Hãy quay lại Bước 2 để tạo bản nháp.
      </div>
    );
  }

  const handleSave = async (overrideFields?: Partial<Record<string, unknown>>) => {
    setSaving(true);
    setError(null);
    setSavedOk(false);
    try {
      const nextHook = (overrideFields?.hook as string) ?? hook;
      const nextContext = (overrideFields?.context as string) ?? context;
      const nextBody = (overrideFields?.body as string) ?? body;
      const nextCta = (overrideFields?.cta as string) ?? cta;
      const nextHashtags = (overrideFields?.hashtags as string[]) ??
        hashtagsText
          .split(/\s+/)
          .map((s) => s.trim())
          .filter(Boolean);

      const updated = await creatorApi.patchVariant(variant.id, {
        hook: nextHook,
        context: nextContext,
        body: nextBody,
        cta: nextCta,
        hashtags: nextHashtags,
        keywords: keywordsText
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        cover_text: coverText,
        note: "Lưu từ trình soạn thảo",
      });
      onVariantSaved(updated);
      setSavedOk(true);
      setRevisions(await creatorApi.listRevisions(variant.id));
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể lưu chỉnh sửa.");
    } finally {
      setSaving(false);
    }
  };

  const handleRewrite = async (
    target: "hook" | "context" | "body" | "cta" | "hashtags",
    action: "3_hooks" | "shorten" | "expand" | "change_tone"
  ) => {
    setRewriting(true);
    setError(null);
    try {
      const res = await creatorApi.rewriteVariant(variant.id, { target, action });
      setDiffState({
        open: true,
        target: res.target,
        originalText: res.original_text,
        proposals: res.proposals,
        isMock: res.is_mock,
        warning: res.warning,
      });
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể gọi AI viết lại.");
    } finally {
      setRewriting(false);
    }
  };

  const applyRewriteProposal = async (chosen: string) => {
    const t = diffState.target;
    setDiffState((s) => ({ ...s, open: false }));
    if (t === "hook") {
      setHook(chosen);
      await handleSave({ hook: chosen });
    } else if (t === "context") {
      setContext(chosen);
      await handleSave({ context: chosen });
    } else if (t === "body") {
      setBody(chosen);
      await handleSave({ body: chosen });
    } else if (t === "cta") {
      setCta(chosen);
      await handleSave({ cta: chosen });
    } else if (t === "hashtags") {
      setHashtagsText(chosen);
      await handleSave({
        hashtags: chosen
          .split(/\s+/)
          .map((s) => s.trim())
          .filter(Boolean),
      });
    }
  };

  const handleRestore = async (revId: string) => {
    setSaving(true);
    try {
      const restored = await creatorApi.restoreRevision(variant.id, revId);
      onVariantSaved(restored);
      setRevisions(await creatorApi.listRevisions(variant.id));
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Không thể khôi phục phiên bản.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-2 flex-wrap">
        <h2 className="text-lg font-semibold tracking-tight">
          Bước 3: Soạn nội dung ({variant.platform.toUpperCase()})
        </h2>
        {variant.is_mock && (
          <span className="px-2 py-0.5 rounded-full border border-amber-500/30 bg-amber-50 dark:bg-amber-500/10 text-[11px] font-mono text-amber-800 dark:text-amber-300">
            Template/Mock
          </span>
        )}
      </div>

      {error && (
        <div role="alert" className="p-3 rounded-xl border border-rose-500/40 bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 text-xs">
          {error}
        </div>
      )}
      {savedOk && (
        <div className="p-2.5 rounded-xl border border-emerald-500/40 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 text-xs flex items-center gap-1.5">
          <Check className="w-4 h-4" />
          Đã lưu bản nháp &amp; ghi nhận phiên bản mới.
        </div>
      )}

      {/* Notion-style Editor Blocks */}
      <div className="p-5 rounded-2xl border border-studio-border bg-studio-surface shadow-sm space-y-4">
        <div>
          <div className="flex items-center justify-between mb-1">
            <label className="text-xs font-medium">Hook (Câu mở đầu)</label>
            <button
              type="button"
              disabled={rewriting}
              onClick={() => handleRewrite("hook", "3_hooks")}
              className="inline-flex items-center gap-1 text-[11px] text-studio-accent hover:underline disabled:opacity-50"
            >
              <Sparkles className="w-3 h-3" />
              Gợi ý 3 Hook khác
            </button>
          </div>
          <textarea
            rows={2}
            value={hook}
            onChange={(e) => setHook(e.target.value)}
            className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm leading-relaxed outline-none focus:border-studio-accent"
          />
        </div>

        {isAdvancedMode && (
          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="text-xs font-medium">Dẫn nhập / Bối cảnh (Context)</label>
              <button
                type="button"
                disabled={rewriting}
                onClick={() => handleRewrite("context", "shorten")}
                className="text-[11px] text-studio-accent hover:underline"
              >
                Rút gọn
              </button>
            </div>
            <textarea
              rows={2}
              value={context}
              onChange={(e) => setContext(e.target.value)}
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm leading-relaxed outline-none focus:border-studio-accent"
            />
          </div>
        )}

        <div>
          <div className="flex items-center justify-between mb-1">
            <label className="text-xs font-medium">Thân bài (Body)</label>
            <div className="flex items-center gap-3">
              <button
                type="button"
                disabled={rewriting}
                onClick={() => handleRewrite("body", "shorten")}
                className="text-[11px] text-studio-accent hover:underline"
              >
                Làm gọn
              </button>
              <button
                type="button"
                disabled={rewriting}
                onClick={() => handleRewrite("body", "expand")}
                className="text-[11px] text-studio-accent hover:underline"
              >
                Mở rộng ý
              </button>
            </div>
          </div>
          <textarea
            rows={7}
            value={body}
            onChange={(e) => setBody(e.target.value)}
            className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm leading-relaxed outline-none focus:border-studio-accent"
          />
        </div>

        <div>
          <div className="flex items-center justify-between mb-1">
            <label className="text-xs font-medium">CTA (Kêu gọi hành động)</label>
            <button
              type="button"
              disabled={rewriting}
              onClick={() => handleRewrite("cta", "change_tone")}
              className="text-[11px] text-studio-accent hover:underline"
            >
              Đổi cách diễn đạt
            </button>
          </div>
          <input
            type="text"
            value={cta}
            onChange={(e) => setCta(e.target.value)}
            className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-sm outline-none focus:border-studio-accent"
          />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-medium mb-1">Hashtags (cách nhau khoảng trắng)</label>
            <input
              type="text"
              value={hashtagsText}
              onChange={(e) => setHashtagsText(e.target.value)}
              className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs font-mono outline-none"
            />
          </div>
          {isAdvancedMode && (
            <div>
              <label className="block text-xs font-medium mb-1">Cover Text</label>
              <input
                type="text"
                value={coverText}
                onChange={(e) => setCoverText(e.target.value)}
                className="w-full px-3 py-2 rounded-md border border-studio-border bg-studio-bg text-xs outline-none"
              />
            </div>
          )}
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-end gap-2">
        <button
          type="button"
          disabled={saving}
          onClick={() => handleSave()}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md border border-studio-border hover:bg-studio-muted text-xs font-medium disabled:opacity-50"
        >
          {saving && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
          Lưu bản nháp
        </button>
        <button
          type="button"
          onClick={onNextStep}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-studio-accent text-white text-xs font-medium hover:opacity-90"
        >
          Sang Media &amp; Prompt
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Revision History */}
      {isAdvancedMode && revisions.length > 0 && (
        <div className="p-4 rounded-lg border border-studio-border bg-studio-surface space-y-2.5">
          <div className="flex items-center gap-1.5 text-xs font-semibold">
            <History className="w-4 h-4 text-studio-accent" />
            Lịch sử phiên bản ({revisions.length})
          </div>
          <div className="space-y-1.5 max-h-52 overflow-y-auto">
            {revisions.map((rev) => (
              <div
                key={rev.id}
                className="px-3 py-2 rounded border border-studio-border bg-studio-bg flex items-center justify-between gap-2 text-xs"
              >
                <div className="min-w-0">
                  <span className="font-mono font-semibold mr-2">v{rev.version_number}</span>
                  <span className="text-studio-ink-muted mr-2">[{rev.source}]</span>
                  <span className="truncate">{rev.note}</span>
                </div>
                <button
                  type="button"
                  onClick={() => handleRestore(rev.id)}
                  className="inline-flex items-center gap-1 px-2 py-1 rounded border border-studio-border hover:bg-studio-muted shrink-0 text-[11px]"
                >
                  <RotateCcw className="w-3 h-3" />
                  Khôi phục
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      <DiffModal
        open={diffState.open}
        target={diffState.target}
        originalText={diffState.originalText}
        proposals={diffState.proposals}
        isMock={diffState.isMock}
        warning={diffState.warning}
        onCancel={() => setDiffState((s) => ({ ...s, open: false }))}
        onApply={applyRewriteProposal}
      />
    </div>
  );
}
