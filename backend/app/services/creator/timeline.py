"""Strict continuous video storyboard timeline validation."""

from app.core.errors import CreatorAPIError

_EPS = 1e-6


def validate_video_timeline(video_plan: dict | None) -> dict | None:
    """Validate that storyboard scenes start at 0, have no gaps/overlaps, and sum to duration."""
    if video_plan is None:
        return None

    duration_raw = video_plan.get("duration")
    scenes = video_plan.get("scenes")

    try:
        duration = float(duration_raw)
    except (TypeError, ValueError):
        raise CreatorAPIError(
            422,
            "INVALID_TIMELINE",
            "Thời lượng video (duration) phải là số dương.",
            {"video_plan.duration": "Thời lượng phải lớn hơn 0 giây."},
        )

    if duration <= 0:
        raise CreatorAPIError(
            422,
            "INVALID_TIMELINE",
            "Thời lượng video phải lớn hơn 0 giây.",
            {"video_plan.duration": "Thời lượng phải lớn hơn 0 giây."},
        )

    if not isinstance(scenes, list) or len(scenes) == 0:
        raise CreatorAPIError(
            422,
            "INVALID_TIMELINE",
            "Kịch bản video cần ít nhất 1 phân cảnh (scene).",
            {"video_plan.scenes": "Cần ít nhất 1 phân cảnh."},
        )

    prev_end = 0.0
    for idx, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            raise CreatorAPIError(
                422,
                "INVALID_TIMELINE",
                f"Phân cảnh #{idx + 1} không hợp lệ.",
                {f"video_plan.scenes[{idx}]": "Dữ liệu phân cảnh phải là object."},
            )
        try:
            start = float(scene.get("start"))
            end = float(scene.get("end"))
        except (TypeError, ValueError):
            raise CreatorAPIError(
                422,
                "INVALID_TIMELINE",
                f"Phân cảnh #{idx + 1} thiếu mốc thời gian start/end hợp lệ.",
                {f"video_plan.scenes[{idx}]": "start và end phải là số."},
            )

        if idx == 0 and abs(start - 0.0) > _EPS:
            raise CreatorAPIError(
                422,
                "INVALID_TIMELINE",
                "Phân cảnh đầu tiên phải bắt đầu từ 0 giây.",
                {"video_plan.scenes[0].start": "Phải bắt đầu tại 0."},
            )

        if end <= start:
            raise CreatorAPIError(
                422,
                "INVALID_TIMELINE",
                f"Phân cảnh #{idx + 1} có thời gian kết thúc ({end}s) phải lớn hơn bắt đầu ({start}s).",
                {f"video_plan.scenes[{idx}].end": "end phải lớn hơn start."},
            )

        if idx > 0 and abs(start - prev_end) > _EPS:
            raise CreatorAPIError(
                422,
                "INVALID_TIMELINE",
                f"Phân cảnh #{idx + 1} bị hở hoặc chồng lấn thời gian ({start}s != {prev_end}s).",
                {f"video_plan.scenes[{idx}].start": f"Phải nối tiếp đúng mốc {prev_end}s."},
            )

        prev_end = end

    if abs(prev_end - duration) > _EPS:
        raise CreatorAPIError(
            422,
            "INVALID_TIMELINE",
            f"Tổng thời gian các phân cảnh ({prev_end}s) phải khớp thời lượng video ({duration}s).",
            {"video_plan.duration": f"Phân cảnh cuối kết thúc ở {prev_end}s, không khớp {duration}s."},
        )

    return video_plan
