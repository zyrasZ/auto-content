"""Batch Media Studio (/image-tools/process-batch) endpoint with 512MB RAM safeguards."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, Request, Response, UploadFile

from app.api.deps import extract_client_ip
from app.core.config import Settings, get_settings
from app.core.errors import CreatorAPIError
from app.core.rate_limit import image_tools_ip_limiter
from app.services.media.image_processor import (
    BatchOptions,
    build_zip_archive,
    process_image_bytes,
)

router = APIRouter(prefix="/image-tools", tags=["image-tools"])


@router.post("/process-batch")
async def process_image_batch(
    request: Request,
    files: list[UploadFile] = File(...),
    logo: UploadFile | None = File(default=None),
    watermark_text: str = Form(default=""),
    watermark_mode: str = Form(default="corner"),
    watermark_position: str = Form(default="bottom_right"),
    watermark_opacity: float = Form(default=0.45),
    watermark_font_size_pct: float = Form(default=4.0),
    watermark_color: str = Form(default="#FFFFFF"),
    watermark_angle: float = Form(default=-25.0),
    watermark_x_pct: float | None = Form(default=None),
    watermark_y_pct: float | None = Form(default=None),
    logo_position: str = Form(default="top_right"),
    logo_x_pct: float | None = Form(default=None),
    logo_y_pct: float | None = Form(default=None),
    logo_scale_pct: float = Form(default=14.0),
    logo_opacity: float = Form(default=0.85),
    padding_pct: float = Form(default=4.0),
    max_width: int = Form(default=1280),
    output_format: str = Form(default="webp"),
    quality: int = Form(default=86),
    target_kb: int = Form(default=0),
    return_zip: bool = Form(default=False),
    settings: Settings = Depends(get_settings),
):
    client_ip = extract_client_ip(request)
    if not image_tools_ip_limiter.allow(
        f"img:{client_ip}", limit=settings.image_tools_hourly_ip_limit, window_seconds=3600
    ):
        raise CreatorAPIError(
            429,
            "RATE_LIMIT_EXCEEDED",
            "Bạn đã đạt giới hạn xử lý ảnh hàng giờ. Vui lòng thử lại sau.",
        )

    if not files:
        raise CreatorAPIError(400, "EMPTY_FILE", "Vui lòng chọn ít nhất 1 tệp ảnh.")

    max_files = settings.demo_image_batch_max_files if settings.demo_mode else 30
    if len(files) > max_files:
        raise CreatorAPIError(
            422,
            "BATCH_LIMIT_EXCEEDED",
            f"Tối đa {max_files} ảnh mỗi lượt xử lý để bảo vệ bộ nhớ hệ thống.",
            {"files": f"Giới hạn {max_files} ảnh mỗi lần."},
        )

    max_file_bytes = settings.demo_image_batch_max_file_mb * 1024 * 1024
    logo_bytes = await logo.read() if logo is not None else None
    if logo_bytes is not None and len(logo_bytes) > 5 * 1024 * 1024:
        raise CreatorAPIError(413, "FILE_TOO_LARGE", "Tệp logo không được vượt quá 5MB.")

    options = BatchOptions(
        watermark_text=watermark_text,
        watermark_mode=watermark_mode,
        watermark_position=watermark_position,
        watermark_opacity=watermark_opacity,
        watermark_font_size_pct=watermark_font_size_pct,
        watermark_color=watermark_color,
        watermark_angle=watermark_angle,
        watermark_x_pct=watermark_x_pct,
        watermark_y_pct=watermark_y_pct,
        logo_position=logo_position,
        logo_x_pct=logo_x_pct,
        logo_y_pct=logo_y_pct,
        logo_scale_pct=logo_scale_pct,
        logo_opacity=logo_opacity,
        padding_pct=padding_pct,
        max_width=max(200, min(4096, max_width)),
        output_format=output_format,
        quality=quality,
        target_kb=max(0, target_kb),
    )

    processed: list[dict] = []
    for upload in files:
        raw = await upload.read()
        if len(raw) > max_file_bytes:
            raise CreatorAPIError(
                413,
                "FILE_TOO_LARGE",
                f"Ảnh '{upload.filename}' vượt quá giới hạn {settings.demo_image_batch_max_file_mb}MB.",
            )
        processed.append(
            process_image_bytes(
                filename=upload.filename or "image.png",
                raw_bytes=raw,
                logo_bytes=logo_bytes,
                options=options,
            )
        )

    if return_zip:
        zip_bytes = build_zip_archive(processed)
        return Response(
            content=zip_bytes,
            media_type="application/zip",
            headers={"Content-Disposition": 'attachment; filename="edited-images.zip"'},
        )

    return {
        "count": len(processed),
        "items": [
            {k: v for k, v in item.items() if k != "raw_bytes"}
            for item in processed
        ],
    }
