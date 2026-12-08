"""Null-preserving, denominator-explicit analytics engine."""


def _pct(numerator: float | int | None, denominator: float | int | None) -> float | None:
    """Compute percentage cleanly; returns None (N/A) when inputs are missing or <= 0."""
    if numerator is None or denominator is None or denominator <= 0:
        return None
    return round((float(numerator) / float(denominator)) * 100.0, 2)


def compute_snapshot_metrics(snapshot: dict) -> dict:
    """Compute platform-honest KPI ratios preserving SQL NULL semantics."""
    likes = snapshot.get("likes")
    comments = snapshot.get("comments")
    shares = snapshot.get("shares")
    saves = snapshot.get("saves")

    engagement_parts = {"likes": likes, "comments": comments, "shares": shares, "saves": saves}
    present_values = [v for v in engagement_parts.values() if v is not None]
    missing_components = [k for k, v in engagement_parts.items() if v is None]
    engagement = sum(present_values) if present_values else None

    reach = snapshot.get("reach")
    impressions = snapshot.get("impressions")
    views = snapshot.get("views")
    clicks = snapshot.get("clicks")
    conversions = snapshot.get("conversions")
    completed_views = snapshot.get("completed_views")
    avg_watch = snapshot.get("average_watch_seconds")
    duration = snapshot.get("duration_seconds")

    return {
        "engagement": engagement,
        "missing_engagement_components": missing_components,
        "er_by_reach_pct": _pct(engagement, reach),
        "er_by_impressions_pct": _pct(engagement, impressions),
        "er_by_views_pct": _pct(engagement, views),
        "ctr_pct": _pct(clicks, impressions),
        "conversion_rate_pct": _pct(conversions, clicks),
        "average_watch_pct": _pct(avg_watch, duration),  # >100% allowed on looped replays
        "completion_rate_pct": _pct(completed_views, views),
    }


def generate_rule_hypotheses(platform: str, computed: dict) -> list[str]:
    """Generate deterministic [Giả thuyết] improvement suggestions from computed ratios."""
    hypotheses: list[str] = []

    avg_watch_pct = computed.get("average_watch_pct")
    completion_pct = computed.get("completion_rate_pct")
    er_reach = computed.get("er_by_reach_pct")
    er_views = computed.get("er_by_views_pct")
    ctr = computed.get("ctr_pct")

    if avg_watch_pct is not None and avg_watch_pct < 45.0:
        hypotheses.append(
            "[Giả thuyết] Tỷ lệ xem trung bình dưới 45% cho thấy phần mở đầu 3 giây chưa giữ chân người xem; thử rút gọn Hook hoặc chèn chữ trực quan ở khung hình đầu."
        )
    elif avg_watch_pct is not None and avg_watch_pct > 100.0:
        hypotheses.append(
            "[Giả thuyết] Tỷ lệ xem trung bình vượt 100% cho thấy người xem có xu hướng xem lại (loop); có thể giữ nhịp dựng này nhưng kiểm tra thêm completion_rate để tách biệt lượt xem lặp."
        )

    if completion_pct is not None and completion_pct < 25.0:
        hypotheses.append(
            "[Giả thuyết] Tỷ lệ xem hết video (completion rate) dưới 25% gợi ý phần thân video hơi dài hoặc thiếu nhịp chuyển cảnh giữa video."
        )

    er_val = er_views if platform == "tiktok" else (er_reach if er_reach is not None else er_views)
    if er_val is not None and er_val < 2.0:
        hypotheses.append(
            "[Giả thuyết] Tỷ lệ tương tác thấp dưới 2% có thể do câu hỏi mở hoặc CTA cuối bài chưa tạo động lực bình luận/lưu bài."
        )

    if ctr is not None and ctr < 1.0:
        hypotheses.append(
            "[Giả thuyết] CTR dưới 1% cho thấy lời kêu gọi nhấp link chưa đủ rõ lợi ích hoặc vị trí CTA nằm quá sâu dưới nút 'Xem thêm'."
        )

    if not hypotheses:
        hypotheses.append(
            "[Giả thuyết] Dữ liệu hiện tại chưa đủ các mẫu đối chiếu theo thời gian hoặc các chỉ số đang ở ngưỡng ổn định; nên ghi nhận thêm 1–2 snapshot sau 24h–48h để so sánh xu hướng."
        )

    return hypotheses
