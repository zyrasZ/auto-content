"""Server-validated 7-criterion quality rubric and independent 6-item checklist gate."""

from app.core.errors import CreatorAPIError

DEFAULT_CHECKLIST_ITEMS: list[dict[str, str]] = [
    {"key": "facts_verified", "label": "Đã đối chiếu số liệu, giá bán & thông tin sản phẩm có thật"},
    {"key": "copyright_cleared", "label": "Hình ảnh/âm thanh/nội dung đảm bảo bản quyền sử dụng"},
    {"key": "sensitive_checked", "label": "Không chứa cam kết cấm, từ ngữ nhạy cảm hoặc vi phạm chính sách"},
    {"key": "links_cta_checked", "label": "Đã kiểm tra link đích, CTA và thông tin liên hệ chính xác"},
    {"key": "subtitles_safezone", "label": "Chữ/phụ đề nằm gọn trong vùng hiển thị an toàn trên mobile"},
    {"key": "preview_checked", "label": "Đã xem kỹ Live Preview trên định dạng Facebook/TikTok"},
]

DEFAULT_CHECKLIST_STATE: dict[str, bool] = {item["key"]: False for item in DEFAULT_CHECKLIST_ITEMS}

RUBRIC_CRITERIA: list[tuple[str, str, int]] = [
    ("audience_objective", "Phù hợp đối tượng & mục tiêu", 20),
    ("hook_honesty", "Hook thu hút nhưng trung thực", 20),
    ("value_clarity", "Nội dung rõ ràng & giá trị cụ thể", 20),
    ("platform_format", "Chuẩn định dạng Facebook/TikTok", 15),
    ("cta", "CTA tự nhiên & rõ hành động", 10),
    ("keywords_hashtags", "Từ khóa & ngữ cảnh (không phạt nếu bỏ trống hashtag)", 5),
    ("readability_media", "Độ dễ đọc & kế hoạch Media đi kèm", 10),
]


def normalize_checklist_state(state: dict | None) -> dict[str, bool]:
    normalized = dict(DEFAULT_CHECKLIST_STATE)
    if isinstance(state, dict):
        for key in normalized:
            normalized[key] = bool(state.get(key, False))
    return normalized


def ensure_checklist_complete(state: dict | None) -> None:
    normalized = normalize_checklist_state(state)
    missing = [key for key, val in normalized.items() if not val]
    if missing:
        raise CreatorAPIError(
            422,
            "CHECKLIST_INCOMPLETE",
            f"Còn thiếu {len(missing)} mục trong danh sách kiểm tra trước khi đăng.",
            {"checklist_state": f"Cần hoàn tất đủ 6/6 mục kiểm tra (còn {len(missing)} mục)."},
        )


def compute_rubric_result(
    *,
    hook: str,
    body: str,
    cta: str,
    platform: str,
    has_media_plan: bool,
    brief_facts: list[str],
    ai_criteria: list[dict] | None = None,
) -> tuple[int | None, list[dict], list[str]]:
    """Clamp scores server-side, compute total_score (or None if empty hook/body), and surface warnings."""
    warnings: list[str] = []
    if not brief_facts:
        warnings.append(
            "Brief chưa có dữ liệu xác thực (facts). Hãy kiểm tra kỹ số liệu trước khi xuất bản."
        )
    if not has_media_plan:
        warnings.append("Biến thể chưa có Media Plan (Image/Video Plan) đi kèm.")

    incomplete_content = not (hook or "").strip() or not (body or "").strip()

    ai_by_key: dict[str, dict] = {}
    if ai_criteria:
        for item in ai_criteria:
            if isinstance(item, dict) and item.get("key"):
                ai_by_key[str(item["key"])] = item

    criteria_scores: list[dict] = []
    total = 0
    for key, label, max_score in RUBRIC_CRITERIA:
        ai_item = ai_by_key.get(key, {})
        if key == "keywords_hashtags" and "score" not in ai_item:
            raw_score = max_score  # Missing hashtags never incur penalties
        elif "score" in ai_item and isinstance(ai_item["score"], (int, float)):
            raw_score = int(round(ai_item["score"]))
        else:
            raw_score = _heuristic_score(key, max_score, hook, body, cta, platform, has_media_plan)

        clamped = max(0, min(max_score, raw_score))
        # Ensure missing hashtags never penalize even if AI returned a lower score
        if key == "keywords_hashtags":
            clamped = max_score

        feedback = str(ai_item.get("feedback") or _default_feedback(key, clamped, max_score))
        criteria_scores.append(
            {
                "key": key,
                "label": label,
                "score": None if incomplete_content else clamped,
                "max_score": max_score,
                "feedback": feedback,
            }
        )
        total += clamped

    return (None if incomplete_content else total), criteria_scores, warnings


def _heuristic_score(
    key: str,
    max_score: int,
    hook: str,
    body: str,
    cta: str,
    platform: str,
    has_media_plan: bool,
) -> int:
    if key == "audience_objective":
        return max_score - 3 if len(body.strip()) < 60 else max_score - 1
    if key == "hook_honesty":
        return max_score - 2 if len(hook.strip()) >= 12 else max(8, max_score - 8)
    if key == "value_clarity":
        return max_score - 2 if len(body.strip()) >= 80 else max(10, max_score - 7)
    if key == "platform_format":
        return max_score - 1 if platform in ("facebook", "tiktok") else max_score - 4
    if key == "cta":
        return max_score if (cta or "").strip() else 4
    if key == "keywords_hashtags":
        return max_score
    if key == "readability_media":
        return max_score - 1 if has_media_plan else 5
    return max_score


def _default_feedback(key: str, score: int, max_score: int) -> str:
    if score >= max_score - 1:
        return "Đạt chuẩn cấu trúc tốt."
    if key == "cta" and score < max_score:
        return "Nên bổ sung lời kêu gọi hành động (CTA) cụ thể."
    if key == "readability_media" and score < max_score:
        return "Cần hoàn thiện Media Plan để hỗ trợ hình ảnh/video."
    return "Có thể tinh chỉnh thêm để tăng độ rõ ràng và tính thuyết phục."
