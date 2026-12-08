"""Vendor-agnostic BaseAIProvider with GeminiAIProvider & deterministic MockTemplateProvider."""

from __future__ import annotations

from abc import ABC, abstractmethod
import json
import logging
import re
import time
from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import clear_settings_cache, get_settings
from app.core.rate_limit import ai_ip_limiter, check_and_consume_daily_ai_quota
from app.services.ai.prompts import (
    BASE_SYSTEM_INSTRUCTION,
    FORMULA_DESCRIPTIONS,
    build_prompt_payload,
    serialize_brief_for_ai,
)
from app.services.ai.schemas import (
    IdeaItemSchema,
    IdeasListOutputSchema,
    ImagePlanOutputSchema,
    MetricsAnalysisOutputSchema,
    ResearchOutputSchema,
    ReviewCriterionOutputSchema,
    ReviewOutputSchema,
    RewriteOutputSchema,
    VariantDraftOutputSchema,
    VideoPlanOutputSchema,
    VideoSceneSchema,
)
from app.services.creator.rubric import RUBRIC_CRITERIA
from app.services.creator.timeline import validate_video_timeline

logger = logging.getLogger(__name__)
SchemaT = TypeVar("SchemaT", bound=BaseModel)


class BaseAIProvider(ABC):
    def __init__(self, brand_kit: dict | None = None, fallback_reason: str = "") -> None:
        self.brand_kit = brand_kit
        self.fallback_reason = fallback_reason

    @abstractmethod
    def generate_research(self, brief) -> tuple[ResearchOutputSchema, bool]: ...

    @abstractmethod
    def generate_ideas(self, brief) -> tuple[IdeasListOutputSchema, bool]: ...

    @abstractmethod
    def generate_variant(
        self, brief, idea, platform: str, fmt: str, formula: str
    ) -> tuple[VariantDraftOutputSchema, bool]: ...

    @abstractmethod
    def rewrite_section(
        self, brief, variant, target: str, action: str, tone: str | None, instruction: str | None
    ) -> tuple[RewriteOutputSchema, bool]: ...

    @abstractmethod
    def generate_image_plan(
        self, brief, variant, image_type: str, slide_count: int
    ) -> tuple[ImagePlanOutputSchema, bool]: ...

    @abstractmethod
    def generate_video_plan(
        self, brief, variant, duration_seconds: int
    ) -> tuple[VideoPlanOutputSchema, bool]: ...

    @abstractmethod
    def review_variant(self, brief, variant) -> tuple[ReviewOutputSchema, bool]: ...

    @abstractmethod
    def analyze_metrics(
        self, brief, variant, computed_metrics: dict
    ) -> tuple[MetricsAnalysisOutputSchema, bool]: ...


class MockTemplateProvider(BaseAIProvider):
    """Deterministic, contextual fallback grounded in user's real Brief and Brand Kit."""

    def _shop_name(self) -> str:
        if self.brand_kit and self.brand_kit.get("shop_name"):
            return str(self.brand_kit["shop_name"])
        return "Thương hiệu của bạn"

    def _default_cta(self, brief) -> str:
        if getattr(brief, "cta", ""):
            return brief.cta
        if self.brand_kit and self.brand_kit.get("default_cta"):
            return str(self.brand_kit["default_cta"])
        return "Lưu lại bài viết hoặc nhắn tin để được tư vấn chi tiết hơn."

    def _colors(self) -> dict[str, str]:
        if self.brand_kit and isinstance(self.brand_kit.get("colors"), dict):
            return self.brand_kit["colors"]
        return {"bg": "#FAFAFA", "text": "#09090B", "accent": "#2563EB"}

    def generate_research(self, brief) -> tuple[ResearchOutputSchema, bool]:
        pain = brief.pain_point or f"Chưa rõ cách áp dụng '{brief.topic}' phù hợp nhu cầu thực tế."
        reason_tag = f" ({self.fallback_reason})" if self.fallback_reason else ""
        return (
            ResearchOutputSchema(
                audienceSummary=(
                    f"[Chế độ Template/Mock{reason_tag}] Nhóm mục tiêu '{brief.audience}' đang quan tâm "
                    f"tới '{brief.topic}' với mục tiêu '{brief.objective}'."
                ),
                painPoints=[
                    pain,
                    "Ngại thông tin quảng cáo chung chung, cần ví dụ thực tế và minh bạch dữ kiện.",
                ],
                assumedInsights=[
                    "[Giả định] Người đọc ưu tiên nội dung chia sẻ kinh nghiệm thực tế trước khi cân nhắc sản phẩm/dịch vụ.",
                    "[Giả định] Định dạng có gạch đầu dòng rõ ràng hoặc video ngắn <30s dễ giữ sự chú ý hơn.",
                ],
                contentOpportunities=[
                    f"Giải đáp hiểu lầm phổ biến xoay quanh '{brief.topic}'.",
                    "Checklist 3 bước áp dụng nhanh kèm lưu ý thực tế từ thương hiệu.",
                ],
            ),
            True,
        )

    def generate_ideas(self, brief) -> tuple[IdeasListOutputSchema, bool]:
        topic = brief.topic
        aud = brief.audience
        ideas = [
            IdeaItemSchema(
                title=f"3 điều cần biết trước khi áp dụng: {topic[:70]}",
                hook=f"Dành cho {aud}: Đừng bỏ qua 3 điểm cốt lõi này về {topic[:60]}!",
                angle="Giáo dục nền tảng — sửa hiểu lầm thường gặp",
                content_pillar=brief.content_pillar or "Kiến thức thực tế",
                reason="Tạo độ tin cậy ban đầu cho người mới mà không cần giật tít.",
                assumptions=["[Giả định] Đối tượng đang tìm kiếm hướng dẫn dễ kiểm chứng."],
            ),
            IdeaItemSchema(
                title=f"Góc nhìn thực tế: {topic[:75]}",
                hook=f"Vì sao nhiều người vẫn loay hoay với {topic[:60]} dù đã thử nhiều cách?",
                angle="Phân tích nguyên nhân và giải pháp từng bước",
                content_pillar="Giải quyết vấn đề",
                reason="Đi thẳng vào pain point của tệp khách hàng mục tiêu.",
                assumptions=["[Giả định] Người xem từng gặp trở ngại tương tự."],
            ),
            IdeaItemSchema(
                title=f"Checklist nhanh cùng {self._shop_name()}",
                hook=f"Lưu ngay bảng kiểm tra 3 bước đơn giản khi tìm hiểu {topic[:55]}.",
                angle="Checklist dễ lưu và chia sẻ",
                content_pillar="Hướng dẫn nhanh",
                reason="Khuyến khích hành động Lưu bài (Save) trên cả Facebook & TikTok.",
                assumptions=["[Giả định] Nội dung dạng checklist tăng tỷ lệ xem lại."],
            ),
        ]
        return IdeasListOutputSchema(ideas=ideas), True

    def generate_variant(
        self, brief, idea, platform: str, fmt: str, formula: str
    ) -> tuple[VariantDraftOutputSchema, bool]:
        facts = list(getattr(brief, "facts", []) or [])
        idea_hook = getattr(idea, "hook", "") if idea else ""
        idea_angle = getattr(idea, "angle", "") if idea else (brief.angle or brief.topic)

        hook = idea_hook or f"[{formula.upper()}] Bạn đang tìm hiểu về {brief.topic}?"
        context = (
            f"Góc tiếp cận ({formula.upper()}): {idea_angle}."
            if platform == "facebook"
            else f"Mở đầu nhanh 3s cho {brief.audience}."
        )
        facts_lines = "\n".join(f"• {f}" for f in facts[:4]) if facts else (
            "• [Placeholder: Bổ sung 1–3 thông số hoặc điểm nổi bật có thật của sản phẩm/chủ đề]"
        )

        if platform == "tiktok":
            body = (
                f"[0-3s] Mở màn trực diện với vấn đề của {brief.audience}.\n"
                f"[3-18s] Chia sẻ điểm chính về {brief.topic}:\n{facts_lines}\n"
                f"[18-25s] Tóm tắt giá trị cốt lõi: {brief.key_message or brief.topic}."
            )
        else:
            body = (
                f"Nếu bạn thuộc nhóm {brief.audience}, đây là những điểm cốt lõi khi tiếp cận {brief.topic}:\n\n"
                f"{facts_lines}\n\n"
                f"{brief.key_message or 'Hãy ưu tiên những bước rõ ràng, dễ kiểm chứng và phù hợp nhu cầu thực tế.'}"
            )

        kw = [k.strip() for k in (brief.keywords or []) if k.strip()]
        hashtags = [f"#{re.sub(r'[^0-9A-Za-zÀ-ỹ_]+', '', k)}" for k in kw[:4] if k] or ["#AutoContent", "#SocialStudio"]

        warnings = [
            "[Chế độ Template/Mock] Nội dung được tổng hợp tự động từ Brief theo khuôn mẫu xác định."
        ]
        if not facts:
            warnings.append("Chưa có dữ liệu xác thực (facts) trong Brief; cần thay thế [Placeholder] trước khi đăng.")

        return (
            VariantDraftOutputSchema(
                hook=hook,
                context=context,
                body=body,
                cta=self._default_cta(brief),
                hashtags=hashtags,
                keywords=kw,
                cover_text=brief.topic[:60],
                assumptions=[
                    "[Giả định] Độ dài và nhịp câu được tối ưu cho đọc nhanh trên di động."
                ],
                warnings=warnings,
            ),
            True,
        )

    def rewrite_section(
        self, brief, variant, target: str, action: str, tone: str | None, instruction: str | None
    ) -> tuple[RewriteOutputSchema, bool]:
        current = str(getattr(variant, target, "") or "")
        topic = brief.topic
        if target == "hashtags":
            base_tags = list(getattr(variant, "hashtags", []) or ["#AutoContent"])
            return (
                RewriteOutputSchema(
                    proposals=[
                        " ".join(base_tags[:3] + ["#ThucTe"]),
                        " ".join(base_tags[:2] + ["#ChiaSeKienThuc", "#SocialMedia"]),
                    ],
                    warning="[Chế độ Template/Mock] Đề xuất hashtag giữ nguyên từ khóa chính.",
                ),
                True,
            )

        if action == "3_hooks":
            proposals = [
                f"Đừng bỏ qua điều này nếu bạn đang tìm hiểu về {topic[:60]}!",
                f"3 điểm thực tế về {topic[:60]} mà {brief.audience[:40]} nên kiểm tra trước.",
                f"Vì sao cách tiếp cận cũ với {topic[:55]} chưa mang lại kết quả như mong đợi?",
            ]
        elif action == "shorten":
            short = current[:140].strip()
            proposals = [
                short + ("..." if len(current) > 140 else ""),
                f"Tóm gọn: {brief.key_message or topic}",
            ]
        elif action == "expand":
            proposals = [
                f"{current}\n\nĐiểm quan trọng cho {brief.audience}: {brief.key_message or topic}.",
                f"{current}\n\nGợi ý áp dụng ngay: đối chiếu thông tin thực tế và thử nghiệm từng bước nhỏ.",
            ]
        else:
            tone_label = tone or "chân thực, rõ ràng"
            note = f" ({instruction})" if instruction else ""
            proposals = [
                f"[{tone_label}{note}] {current or topic}",
                f"{current or topic} — trình bày lại theo giọng văn {tone_label}.",
            ]

        return (
            RewriteOutputSchema(
                proposals=proposals,
                warning="[Chế độ Template/Mock] Đề xuất viết lại được tạo từ khuôn mẫu cục bộ.",
            ),
            True,
        )

    def generate_image_plan(
        self, brief, variant, image_type: str, slide_count: int
    ) -> tuple[ImagePlanOutputSchema, bool]:
        colors = self._colors()
        facts = list(getattr(brief, "facts", []) or [])
        bullets = "\n".join(f"• {f}" for f in facts[:3]) or "• Điểm nổi bật 1\n• Điểm nổi bật 2"
        headline = (variant.cover_text or brief.topic)[:56]
        prompt = (
            f"Clean commercial studio photography for {self._shop_name()}, topic '{brief.topic}', "
            f"palette {colors.get('bg')} / {colors.get('text')} / {colors.get('accent')}, "
            f"40% negative space for readable overlay text, crisp natural lighting."
        )
        slides = [
            {"slide": str(i + 1), "focus": f"Slide {i + 1}: Minh họa ý chính #{i + 1} cho {brief.topic[:40]}"}
            for i in range(max(1, slide_count))
        ]
        return (
            ImagePlanOutputSchema(
                image_type=image_type,
                slide_count=max(1, slide_count),
                headline=headline,
                supportingText=bullets,
                cta=variant.cta or self._default_cta(brief),
                keyVisual=f"Ảnh sản phẩm/chủ đề '{brief.topic}' theo phong cách {self.brand_kit.get('visual_style', 'tối giản sạch sẽ') if self.brand_kit else 'tối giản sạch sẽ'}.",
                layout="Bố cục 4:5 giữ 35–45% khoảng thở cho tiêu đề và 2–3 gạch đầu dòng giới thiệu.",
                colors=colors,
                typography=f"{(self.brand_kit or {}).get('heading_font', 'Be Vietnam Pro')} + {(self.brand_kit or {}).get('body_font', 'Inter')}",
                altText=f"Hình ảnh minh họa chủ đề {brief.topic}",
                imagePrompts=[prompt],
                slides=slides if slide_count > 1 else [],
            ),
            True,
        )

    def generate_video_plan(
        self, brief, variant, duration_seconds: int
    ) -> tuple[VideoPlanOutputSchema, bool]:
        dur = max(10, min(180, int(duration_seconds or 30)))
        t1 = round(dur * 0.15, 1)
        t2 = round(dur * 0.55, 1)
        t3 = round(dur * 0.85, 1)
        scenes = [
            VideoSceneSchema(
                start=0,
                end=t1,
                purpose="Hook 3 giây đầu",
                narration=variant.hook or f"Cùng tìm hiểu nhanh về {brief.topic}",
                visual="Cận cảnh chủ đề chính trong ánh sáng tự nhiên.",
                overlay=(variant.cover_text or brief.topic)[:48],
                audio="Nhạc nền nhẹ, mở đầu dứt khoát.",
            ),
            VideoSceneSchema(
                start=t1,
                end=t2,
                purpose="Triển khai vấn đề & giá trị",
                narration=brief.pain_point or f"Điểm cốt lõi dành cho {brief.audience}.",
                visual="Cảnh trung trực quan, chèn text gọn bên trái tránh vùng icon TikTok.",
                overlay="Thông tin chính xác từ Brief",
                audio="Giọng đọc rõ ràng.",
            ),
            VideoSceneSchema(
                start=t2,
                end=t3,
                purpose="Minh chứng thực tế",
                narration=brief.key_message or (brief.facts[0] if brief.facts else brief.topic),
                visual="Quay cận chi tiết sản phẩm / ví dụ thực hành.",
                overlay="Kiểm chứng thực tế",
                audio="Âm thanh tự nhiên + nhạc nền.",
            ),
            VideoSceneSchema(
                start=t3,
                end=float(dur),
                purpose="CTA kết thúc",
                narration=variant.cta or self._default_cta(brief),
                visual="Khung hình kết cân đối vùng an toàn trên và dưới.",
                overlay="Lưu & Theo dõi",
                audio="Nhạc kết êm.",
            ),
        ]
        return (
            VideoPlanOutputSchema(
                title=f"Kịch bản {dur}s — {brief.topic[:60]}",
                duration=float(dur),
                scenes=scenes,
            ),
            True,
        )

    def review_variant(self, brief, variant) -> tuple[ReviewOutputSchema, bool]:
        criteria: list[ReviewCriterionOutputSchema] = []
        for key, _, max_score in RUBRIC_CRITERIA:
            score = max_score - 2 if (variant.hook and variant.body) else max_score // 2
            if key == "keywords_hashtags":
                score = max_score
            criteria.append(
                ReviewCriterionOutputSchema(
                    key=key,
                    score=score,
                    feedback="[Template/Mock] Đánh giá cấu trúc cơ bản; kiểm tra lại thông tin thực tế trước khi đăng.",
                )
            )
        return (
            ReviewOutputSchema(
                criteria=criteria,
                warnings=["[Chế độ Template/Mock] Điểm Rubric chỉ phản ánh cấu trúc văn bản, không dự đoán lượt viral."],
            ),
            True,
        )

    def analyze_metrics(
        self, brief, variant, computed_metrics: dict
    ) -> tuple[MetricsAnalysisOutputSchema, bool]:
        from app.services.creator.analytics import generate_rule_hypotheses

        hyps = generate_rule_hypotheses(variant.platform, computed_metrics)
        return (
            MetricsAnalysisOutputSchema(
                summary="[Chế độ Template/Mock] Phân tích dựa trên các tỷ lệ có mẫu số hợp lệ (không gộp chéo Facebook và TikTok).",
                hypotheses=hyps,
                warnings=[],
            ),
            True,
        )


class GeminiAIProvider(BaseAIProvider):
    """Google Gemini provider using google-genai SDK with strict JSON schema & Mock fallback."""

    def __init__(self, api_key: str, model: str, brand_kit: dict | None = None) -> None:
        super().__init__(brand_kit=brand_kit)
        self._api_key = api_key
        self._model = model
        self._mock = MockTemplateProvider(brand_kit=brand_kit)
        self._settings = get_settings()

    def _model_candidates(self) -> list[str]:
        candidates = [self._model, "gemini-2.5-flash-lite", "gemini-2.5-flash"]
        seen: list[str] = []
        for m in candidates:
            if m and m not in seen:
                seen.append(m)
        return seen

    @staticmethod
    def _strip_code_fences(raw: str) -> str:
        text = raw.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
        return text.strip()

    def _call_gemini_json(self, prompt: str, schema_cls: type[SchemaT]) -> SchemaT | None:
        try:
            from google import genai
            from google.genai import types
        except Exception as exc:
            logger.warning("google-genai SDK unavailable: %s", exc)
            return None

        deadline = time.monotonic() + self._settings.ai_call_budget_seconds
        client = genai.Client(
            api_key=self._api_key,
            http_options=types.HttpOptions(timeout=self._settings.gemini_http_timeout_ms),
        )

        for model_name in self._model_candidates():
            if time.monotonic() >= deadline:
                break
            for use_schema in (True, False):
                if time.monotonic() >= deadline:
                    break
                try:
                    config_kwargs: dict = {
                        "system_instruction": BASE_SYSTEM_INSTRUCTION,
                        "response_mime_type": "application/json",
                        "temperature": 0.4,
                    }
                    if use_schema:
                        config_kwargs["response_schema"] = schema_cls
                    if "gemini-3" in model_name and hasattr(types, "ThinkingConfig"):
                        config_kwargs["thinking_config"] = types.ThinkingConfig(
                            thinking_level="LOW"
                        )

                    resp = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=types.GenerateContentConfig(**config_kwargs),
                    )
                    raw_text = self._strip_code_fences(resp.text or "")
                    if not raw_text:
                        continue
                    data = json.loads(raw_text)
                    return schema_cls.model_validate(data)
                except Exception as exc:
                    msg = str(exc).upper()
                    if "401" in msg or "403" in msg or "API_KEY_INVALID" in msg:
                        logger.warning("Gemini auth failure; falling back to Mock immediately.")
                        return None
                    logger.info("Gemini attempt failed (%s, schema=%s): %s", model_name, use_schema, exc)
                    continue
        return None

    def generate_research(self, brief) -> tuple[ResearchOutputSchema, bool]:
        prompt = build_prompt_payload(
            task="Phân tích chân dung đối tượng mục tiêu, pain points, assumedInsights (đánh dấu [Giả định]), và contentOpportunities.",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
        )
        res = self._call_gemini_json(prompt, ResearchOutputSchema)
        if res is not None:
            return res, False
        self._mock.fallback_reason = "Gemini fallback"
        return self._mock.generate_research(brief)

    def generate_ideas(self, brief) -> tuple[IdeasListOutputSchema, bool]:
        prompt = build_prompt_payload(
            task="Đề xuất 3 đến 5 ý tưởng nội dung khác biệt góc tiếp cận (ideas[]), mỗi ý tưởng gồm title, hook, angle, content_pillar, reason, assumptions.",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
        )
        res = self._call_gemini_json(prompt, IdeasListOutputSchema)
        if res is not None:
            return res, False
        return self._mock.generate_ideas(brief)

    def generate_variant(
        self, brief, idea, platform: str, fmt: str, formula: str
    ) -> tuple[VariantDraftOutputSchema, bool]:
        prompt = build_prompt_payload(
            task=f"Viết bản nháp bài đăng cho nền tảng {platform} định dạng {fmt} theo công thức {formula}.",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
            extra={
                "platform": platform,
                "format": fmt,
                "formula": formula,
                "formula_guide": FORMULA_DESCRIPTIONS.get(formula, ""),
                "selected_idea": {
                    "title": getattr(idea, "title", ""),
                    "hook": getattr(idea, "hook", ""),
                    "angle": getattr(idea, "angle", ""),
                }
                if idea
                else None,
            },
        )
        res = self._call_gemini_json(prompt, VariantDraftOutputSchema)
        if res is not None:
            return res, False
        return self._mock.generate_variant(brief, idea, platform, fmt, formula)

    def rewrite_section(
        self, brief, variant, target: str, action: str, tone: str | None, instruction: str | None
    ) -> tuple[RewriteOutputSchema, bool]:
        count_hint = "Đúng 3 phương án khác nhau" if action == "3_hooks" else "2 phương án cải thiện"
        prompt = build_prompt_payload(
            task=f"Viết lại riêng phần '{target}' theo hành động '{action}'. Trả về {count_hint} trong proposals[].",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
            extra={
                "target": target,
                "action": action,
                "requested_tone": tone,
                "custom_instruction": instruction,
                "current_text": getattr(variant, target, ""),
            },
        )
        res = self._call_gemini_json(prompt, RewriteOutputSchema)
        if res is not None:
            return res, False
        return self._mock.rewrite_section(brief, variant, target, action, tone, instruction)

    def generate_image_plan(
        self, brief, variant, image_type: str, slide_count: int
    ) -> tuple[ImagePlanOutputSchema, bool]:
        prompt = build_prompt_payload(
            task="Trong vai Senior Art Director, lập ImagePlan: headline tiếng Việt 5–7 từ, supportingText 2–3 gạch đầu dòng giới thiệu sản phẩm dựa trên BRIEF_DATA, cta ngắn, bảng màu Hex, typography, layout giữ 35–45% khoảng thở, và imagePrompts[] tiếng Anh cho studio.",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
            extra={"image_type": image_type, "slide_count": slide_count, "hook": variant.hook},
        )
        res = self._call_gemini_json(prompt, ImagePlanOutputSchema)
        if res is not None:
            return res, False
        return self._mock.generate_image_plan(brief, variant, image_type, slide_count)

    def generate_video_plan(
        self, brief, variant, duration_seconds: int
    ) -> tuple[VideoPlanOutputSchema, bool]:
        prompt = build_prompt_payload(
            task=f"Lập kịch bản VideoPlan dài đúng {duration_seconds}s. Bắt buộc scenes[0].start == 0, không hở/chồng lấn giữa các phân cảnh, và scenes[-1].end == {duration_seconds}.",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
            extra={"duration_seconds": duration_seconds, "hook": variant.hook, "body": variant.body},
        )
        res = self._call_gemini_json(prompt, VideoPlanOutputSchema)
        if res is not None:
            try:
                validate_video_timeline(res.model_dump())
                return res, False
            except Exception:
                logger.warning("Gemini returned invalid video timeline; falling back to Mock.")
        return self._mock.generate_video_plan(brief, variant, duration_seconds)

    def review_variant(self, brief, variant) -> tuple[ReviewOutputSchema, bool]:
        prompt = build_prompt_payload(
            task="Chấm điểm cấu trúc 7 tiêu chí Rubric (không đánh đồng điểm cấu trúc với khả năng viral, không đánh giá thẩm mỹ ảnh thật khi chỉ có mô tả chữ).",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
            extra={
                "criteria_max_scores": {k: m for k, _, m in RUBRIC_CRITERIA},
                "variant": {
                    "platform": variant.platform,
                    "format": variant.format,
                    "hook": variant.hook,
                    "body": variant.body,
                    "cta": variant.cta,
                    "has_image_plan": bool(variant.image_plan),
                    "has_video_plan": bool(variant.video_plan),
                },
            },
        )
        res = self._call_gemini_json(prompt, ReviewOutputSchema)
        if res is not None:
            return res, False
        return self._mock.review_variant(brief, variant)

    def analyze_metrics(
        self, brief, variant, computed_metrics: dict
    ) -> tuple[MetricsAnalysisOutputSchema, bool]:
        prompt = build_prompt_payload(
            task="Phân tích số liệu đã tính toán cho một nền tảng riêng biệt. Mọi đề xuất trong hypotheses[] BẮT BUỘC mở đầu bằng '[Giả thuyết] ' và không suy diễn nhân quả quá mức từ một chỉ số đơn lẻ.",
            brief_data=serialize_brief_for_ai(brief),
            brand_context=self.brand_kit,
            extra={"platform": variant.platform, "computed_metrics": computed_metrics},
        )
        res = self._call_gemini_json(prompt, MetricsAnalysisOutputSchema)
        if res is not None:
            fixed_hyps = [
                h if h.startswith("[Giả thuyết]") else f"[Giả thuyết] {h}" for h in res.hypotheses
            ]
            res.hypotheses = fixed_hyps
            return res, False
        return self._mock.analyze_metrics(brief, variant, computed_metrics)


def get_ai_provider(
    *,
    brand_kit: dict | None = None,
    client_ip: str = "local",
    db: Session | None = None,
    consume_quota: bool = True,
) -> BaseAIProvider:
    """Resolve GeminiAIProvider if configured & within Demo quota, else MockTemplateProvider."""
    clear_settings_cache()
    settings = get_settings()

    if settings.demo_force_mock:
        return MockTemplateProvider(brand_kit=brand_kit, fallback_reason="DEMO_FORCE_MOCK")

    if not settings.gemini_api_key.strip():
        return MockTemplateProvider(brand_kit=brand_kit, fallback_reason="Chưa cấu hình GEMINI_API_KEY")

    if settings.demo_mode and consume_quota:
        ip_ok = ai_ip_limiter.allow(
            f"ai:{client_ip}",
            limit=settings.demo_session_hourly_ai_limit,
            window_seconds=3600,
        )
        if not ip_ok:
            return MockTemplateProvider(
                brand_kit=brand_kit,
                fallback_reason=f"Đạt giới hạn {settings.demo_session_hourly_ai_limit} lượt AI/giờ",
            )
        daily_ok = check_and_consume_daily_ai_quota(db, settings.demo_global_daily_ai_limit)
        if not daily_ok:
            return MockTemplateProvider(
                brand_kit=brand_kit,
                fallback_reason="Đạt ngưỡng quota AI công khai trong ngày",
            )

    return GeminiAIProvider(
        api_key=settings.gemini_api_key.strip(),
        model=settings.gemini_model,
        brand_kit=brand_kit,
    )
