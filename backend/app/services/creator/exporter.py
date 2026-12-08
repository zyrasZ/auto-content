"""UTF-8 Markdown and JSON export formatters for PostVariant."""

from datetime import datetime, timezone
import json

from app.models.creator import Brief, PostVariant, Project


def export_variant_markdown(project: Project, brief: Brief | None, variant: PostVariant) -> str:
    lines: list[str] = [
        f"# {project.title} — {variant.platform.upper()} ({variant.format})",
        "",
        f"- **Trạng thái:** `{variant.status}`",
        f"- **Nền tảng:** `{variant.platform}`",
        f"- **Định dạng:** `{variant.format}`",
    ]
    if brief:
        lines.extend(
            [
                f"- **Chủ đề:** {brief.topic}",
                f"- **Đối tượng:** {brief.audience}",
                f"- **Mục tiêu:** `{brief.objective}`",
            ]
        )

    lines.extend(
        [
            "",
            "## Nội dung bài đăng",
            "",
            "### Hook",
            variant.hook or "_(Trống)_",
            "",
        ]
    )
    if variant.context:
        lines.extend(["### Bối cảnh / Dẫn nhập", variant.context, ""])

    lines.extend(
        [
            "### Thân bài",
            variant.body or "_(Trống)_",
            "",
            "### CTA",
            variant.cta or "_(Trống)_",
            "",
            "### Hashtags",
            " ".join(variant.hashtags or []) or "_(Không có)_",
            "",
        ]
    )

    if variant.cover_text:
        lines.extend(["### Cover Text", variant.cover_text, ""])

    if variant.image_plan:
        ip = variant.image_plan
        lines.extend(
            [
                "## Kế hoạch Hình ảnh (Image Plan)",
                f"- **Loại ảnh:** {ip.get('image_type', 'single')} ({ip.get('slide_count', 1)} slide)",
                f"- **Headline trên ảnh:** {ip.get('headline', '')}",
                f"- **Nội dung phụ:** {ip.get('supportingText', '')}",
                f"- **Key Visual:** {ip.get('keyVisual', '')}",
                f"- **Bố cục:** {ip.get('layout', '')}",
                "",
            ]
        )

    if variant.video_plan and isinstance(variant.video_plan.get("scenes"), list):
        vp = variant.video_plan
        lines.extend(
            [
                f"## Kịch bản Video ({vp.get('duration', 30)}s) — {vp.get('title', '')}",
                "",
                "| Thời gian | Mục đích | Lời thoại / Narration | Hình ảnh (Visual) | Chữ trên khung (Overlay) | Âm thanh |",
                "|---|---|---|---|---|---|",
            ]
        )
        for s in vp["scenes"]:
            t_range = f"{s.get('start', 0)}s - {s.get('end', 0)}s"
            purpose = str(s.get("purpose", "")).replace("|", "/")
            narration = str(s.get("narration", "")).replace("|", "/")
            visual = str(s.get("visual", "")).replace("|", "/")
            overlay = str(s.get("overlay", "")).replace("|", "/")
            audio = str(s.get("audio", "")).replace("|", "/")
            lines.append(f"| {t_range} | {purpose} | {narration} | {visual} | {overlay} | {audio} |")
        lines.append("")

    if variant.warnings:
        lines.extend(["## Lưu ý & Cảnh báo", *[f"- {w}" for w in variant.warnings], ""])

    return "\n".join(lines)


def export_variant_json(project: Project, brief: Brief | None, variant: PostVariant) -> str:
    payload = {
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "project": {
            "id": str(project.id),
            "title": project.title,
            "status": project.status,
            "platforms": project.platforms,
        },
        "brief": {
            "topic": brief.topic,
            "audience": brief.audience,
            "objective": brief.objective,
            "facts": brief.facts,
            "tone": brief.tone,
            "cta": brief.cta,
        }
        if brief
        else None,
        "variant": {
            "id": str(variant.id),
            "platform": variant.platform,
            "format": variant.format,
            "status": variant.status,
            "hook": variant.hook,
            "context": variant.context,
            "body": variant.body,
            "cta": variant.cta,
            "hashtags": variant.hashtags,
            "keywords": variant.keywords,
            "cover_text": variant.cover_text,
            "image_plan": variant.image_plan,
            "video_plan": variant.video_plan,
            "checklist_state": variant.checklist_state,
            "warnings": variant.warnings,
            "is_mock": variant.is_mock,
        },
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)
