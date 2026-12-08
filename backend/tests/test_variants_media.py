"""Tests for Variants, Rewrite, Revisions, Video Timeline Validation, and Media Uploads."""

import io
from PIL import Image


def _create_project_with_variants(client):
    proj = client.post(
        "/api/v1/projects", json={"title": "Test Variant Media", "platforms": ["facebook", "tiktok"]}
    ).json()
    pid = proj["id"]
    client.put(
        f"/api/v1/projects/{pid}/brief",
        json={
            "topic": "Kem chống nắng phổ rộng SPF50+",
            "audience": "Sinh viên & nhân viên văn phòng",
            "objective": "trust",
            "platforms": ["facebook", "tiktok"],
            "format_by_platform": {"facebook": "image_post", "tiktok": "short_video"},
            "facts": ["SPF50+ PA++++", "Không nâng tone quá trắng"],
            "target_duration_seconds": 30,
        },
    )
    variants = client.post(
        f"/api/v1/projects/{pid}/variants",
        json={"formula": "pas", "overwrite_existing": False},
    ).json()
    return pid, variants


def test_variant_rewrite_revisions_and_timeline_validation(client):
    pid, variants = _create_project_with_variants(client)
    fb = next(v for v in variants if v["platform"] == "facebook")
    tt = next(v for v in variants if v["platform"] == "tiktok")

    # Non-overwrite preserves existing manual edits
    client.patch(f"/api/v1/variants/{fb['id']}", json={"hook": "Hook tự viết của tôi", "note": "Edit v2"})
    again = client.post(
        f"/api/v1/projects/{pid}/variants",
        json={"formula": "aida", "overwrite_existing": False},
    ).json()
    fb_after = next(v for v in again if v["platform"] == "facebook")
    assert fb_after["hook"] == "Hook tự viết của tôi"

    # Rewrite 3_hooks returns 3 proposals without mutating DB
    rw = client.post(
        f"/api/v1/variants/{fb['id']}/rewrite",
        json={"target": "hook", "action": "3_hooks"},
    )
    assert rw.status_code == 200
    assert len(rw.json()["proposals"]) == 3
    assert client.get(f"/api/v1/variants/{fb['id']}").json()["hook"] == "Hook tự viết của tôi"

    # Hashtags auto-prepend #
    patched = client.patch(
        f"/api/v1/variants/{fb['id']}",
        json={"hashtags": ["KemChongNang", "#SPF50"], "note": "Fix tags"},
    ).json()
    assert patched["hashtags"] == ["#KemChongNang", "#SPF50"]

    # Revision history & restore increments version_number
    revs = client.get(f"/api/v1/variants/{fb['id']}/revisions").json()
    assert len(revs) >= 3
    v1 = min(revs, key=lambda r: r["version_number"])
    restored = client.post(f"/api/v1/variants/{fb['id']}/revisions/{v1['id']}/restore")
    assert restored.status_code == 200
    revs_after = client.get(f"/api/v1/variants/{fb['id']}/revisions").json()
    assert revs_after[0]["version_number"] == revs[0]["version_number"] + 1
    assert revs_after[0]["source"] == "restore"

    # Invalid video timeline (gap between 5s and 7s) rejected with INVALID_TIMELINE
    bad_tl = client.patch(
        f"/api/v1/variants/{tt['id']}",
        json={
            "video_plan": {
                "title": "Bad Timeline",
                "duration": 20,
                "scenes": [
                    {"start": 0, "end": 5, "purpose": "Hook", "narration": "A", "visual": "B"},
                    {"start": 7, "end": 20, "purpose": "Body", "narration": "C", "visual": "D"},
                ],
            }
        },
    )
    assert bad_tl.status_code == 422
    assert bad_tl.json()["error"]["code"] == "INVALID_TIMELINE"


def test_asset_upload_guards(client):
    _, variants = _create_project_with_variants(client)
    fb = next(v for v in variants if v["platform"] == "facebook")

    # Unsupported MIME rejected
    bad_mime = client.post(
        f"/api/v1/variants/{fb['id']}/assets",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert bad_mime.status_code == 400
    assert bad_mime.json()["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"

    # Disguised executable as JPEG rejected by Pillow
    fake_jpg = client.post(
        f"/api/v1/variants/{fb['id']}/assets",
        files={"file": ("malware.jpg", b"MZnotanimage", "image/jpeg")},
    )
    assert fake_jpg.status_code == 400
    assert fake_jpg.json()["error"]["code"] == "INVALID_IMAGE"

    # Valid PNG accepted & dimensions extracted
    buf = io.BytesIO()
    Image.new("RGB", (320, 240), color=(94, 116, 97)).save(buf, format="PNG")
    good_img = client.post(
        f"/api/v1/variants/{fb['id']}/assets",
        files={"file": ("product.png", buf.getvalue(), "image/png")},
    )
    assert good_img.status_code == 201
    asset = good_img.json()
    assert asset["width"] == 320
    assert asset["height"] == 240

    del_asset = client.delete(f"/api/v1/variants/{fb['id']}/assets/{asset['id']}")
    assert del_asset.status_code == 204
