"""Tests for Batch Media Studio Pillow processing, target_kb, and ZIP streaming."""

import io
import zipfile
from PIL import Image


def _make_sample_jpeg(w=1600, h=1200) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (w, h), color=(180, 140, 110)).save(buf, format="JPEG", quality=95)
    return buf.getvalue()


def test_batch_image_tools_json_and_zip(client):
    img1 = _make_sample_jpeg()
    img2 = _make_sample_jpeg(1200, 900)

    logo_buf = io.BytesIO()
    Image.new("RGBA", (200, 80), color=(37, 99, 235, 200)).save(logo_buf, format="PNG")

    res = client.post(
        "/api/v1/image-tools/process-batch",
        data={
            "watermark_text": "Luna Botanical",
            "watermark_mode": "tiled",
            "max_width": "800",
            "output_format": "webp",
            "target_kb": "40",
            "return_zip": "false",
        },
        files=[
            ("files", ("photo1.jpg", img1, "image/jpeg")),
            ("files", ("photo1.jpg", img2, "image/jpeg")),
            ("logo", ("logo.png", logo_buf.getvalue(), "image/png")),
        ],
    )
    assert res.status_code == 200
    payload = res.json()
    assert payload["count"] == 2
    assert payload["items"][0]["output_width"] == 800
    assert payload["items"][0]["output_height"] == 600
    assert payload["items"][0]["data_url"].startswith("data:image/webp;base64,")

    zip_res = client.post(
        "/api/v1/image-tools/process-batch",
        data={
            "watermark_text": "Demo",
            "watermark_mode": "corner",
            "max_width": "640",
            "output_format": "jpeg",
            "return_zip": "true",
        },
        files=[
            ("files", ("dup.jpg", img1, "image/jpeg")),
            ("files", ("dup.jpg", img2, "image/jpeg")),
        ],
    )
    assert zip_res.status_code == 200
    assert zip_res.headers["content-type"] == "application/zip"
    zf = zipfile.ZipFile(io.BytesIO(zip_res.content))
    assert len(zf.namelist()) == 2
