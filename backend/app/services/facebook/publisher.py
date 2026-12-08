"""Facebook publishing adapter supporting Simulated Public Demo Mode & Meta Graph API."""

from __future__ import annotations

import uuid

import httpx

from app.core.config import get_settings
from app.core.errors import CreatorAPIError
from app.models.creator import Asset, PostVariant


def build_facebook_caption(variant: PostVariant) -> str:
    parts = [p.strip() for p in (variant.hook, variant.context, variant.body, variant.cta) if p and p.strip()]
    if variant.hashtags:
        parts.append(" ".join(variant.hashtags))
    return "\n\n".join(parts).strip()


def publish_facebook_variant(
    *,
    variant: PostVariant,
    assets: list[Asset],
    page_id: str | None = None,
    access_token: str | None = None,
    page_name: str | None = None,
) -> dict:
    """Publish Facebook variant in Simulated Demo Mode or via Meta Graph API."""
    settings = get_settings()

    if variant.platform != "facebook":
        raise CreatorAPIError(
            422,
            "UNSUPPORTED_PUBLISH_PLATFORM",
            "Đăng trực tiếp chỉ hỗ trợ biến thể Facebook. Vui lòng xuất file cho TikTok.",
        )

    caption = build_facebook_caption(variant)
    if not caption:
        raise CreatorAPIError(422, "EMPTY_POST_CONTENT", "Nội dung bài đăng đang trống.")

    images = [a for a in assets if a.kind == "image"]
    videos = [a for a in assets if a.kind == "video"]

    if videos:
        mode = "video"
        media_count = 1
    elif len(images) > 1:
        mode = "multi_photo"
        media_count = len(images)
    elif len(images) == 1:
        mode = "single_photo"
        media_count = 1
    else:
        mode = "text"
        media_count = 0

    if settings.demo_mode:
        sim_post_id = f"demo_{uuid.uuid4().hex[:12]}"
        return {
            "success": True,
            "simulated": True,
            "page_id": page_id or "demo_page_luna",
            "page_name": page_name or "Luna Botanical (Demo Fanpage)",
            "post_id": sim_post_id,
            "permalink_url": None,
            "published_mode": mode,
            "media_count": media_count,
        }

    # Private mode Graph API path (kept clean & testable via mocked httpx)
    resolved_page = page_id or settings.facebook_page_id
    resolved_token = access_token or settings.facebook_access_token
    if not resolved_page or not resolved_token:
        raise CreatorAPIError(
            400,
            "FACEBOOK_NOT_CONFIGURED",
            "Chưa cấu hình Fanpage hoặc Access Token hợp lệ.",
        )

    graph_base = f"https://graph.facebook.com/{settings.facebook_graph_version}"
    with httpx.Client(timeout=30.0) as client:
        if mode == "single_photo":
            img = images[0]
            file_bytes = _read_asset_bytes(img, client)
            resp = client.post(
                f"{graph_base}/{resolved_page}/photos",
                data={"caption": caption, "access_token": resolved_token},
                files={"source": (img.file_name, file_bytes, img.mime_type)},
            )
        else:
            resp = client.post(
                f"{graph_base}/{resolved_page}/feed",
                data={"message": caption, "access_token": resolved_token},
            )

        if resp.status_code in (401, 403):
            raise CreatorAPIError(400, "FACEBOOK_TOKEN_EXPIRED", "Facebook token đã hết hạn hoặc không đủ quyền.")
        if resp.status_code >= 400:
            raise CreatorAPIError(400, "FACEBOOK_PUBLISH_FAILED", f"Meta Graph API trả về lỗi {resp.status_code}.")

        data = resp.json()
        post_id = str(data.get("post_id") or data.get("id") or "")
        return {
            "success": True,
            "simulated": False,
            "page_id": resolved_page,
            "page_name": page_name or f"Page {resolved_page}",
            "post_id": post_id,
            "permalink_url": f"https://www.facebook.com/{post_id}" if post_id else None,
            "published_mode": mode,
            "media_count": media_count,
        }


def _read_asset_bytes(asset: Asset, client: httpx.Client) -> bytes:
    settings = get_settings()
    if asset.storage_url.startswith("/media/"):
        rel = asset.storage_url[len("/media/") :]
        candidate = (settings.media_root_path / rel).resolve()
        if settings.media_root_path in candidate.parents and candidate.is_file():
            return candidate.read_bytes()
    if asset.storage_url.startswith("http://") or asset.storage_url.startswith("https://"):
        r = client.get(asset.storage_url)
        r.raise_for_status()
        return r.content
    return b""
