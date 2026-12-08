"""Tests for Simulated Facebook Publishing, TikTok rejection, and non-secret status."""

from app.services.creator.rubric import DEFAULT_CHECKLIST_ITEMS


def test_facebook_status_and_simulated_publish(client):
    status_res = client.get("/api/v1/facebook/status")
    assert status_res.status_code == 200
    body = status_res.json()
    assert body["has_app_credentials"] is False
    assert body["has_env_token"] is False
    assert len(body["pages"]) == 1

    proj = client.post(
        "/api/v1/projects", json={"title": "Publish Test", "platforms": ["facebook", "tiktok"]}
    ).json()
    pid = proj["id"]
    client.put(
        f"/api/v1/projects/{pid}/brief",
        json={
            "topic": "Kiểm thử đăng bài giả lập",
            "audience": "Nhà tuyển dụng & khách hàng",
            "objective": "awareness",
            "platforms": ["facebook", "tiktok"],
            "format_by_platform": {"facebook": "image_post", "tiktok": "short_video"},
        },
    )
    variants = client.post(
        f"/api/v1/projects/{pid}/variants",
        json={"formula": "aida", "overwrite_existing": False},
    ).json()
    fb = next(v for v in variants if v["platform"] == "facebook")
    tt = next(v for v in variants if v["platform"] == "tiktok")

    # TikTok rejected
    tt_pub = client.post(f"/api/v1/variants/{tt['id']}/publish-facebook", json={})
    assert tt_pub.status_code == 422
    assert tt_pub.json()["error"]["code"] == "UNSUPPORTED_PUBLISH_PLATFORM"

    # Checklist gate enforced
    fb_blocked = client.post(f"/api/v1/variants/{fb['id']}/publish-facebook", json={})
    assert fb_blocked.status_code == 422
    assert fb_blocked.json()["error"]["code"] == "CHECKLIST_INCOMPLETE"

    # Complete checklist -> simulated publish succeeds
    all_true = {item["key"]: True for item in DEFAULT_CHECKLIST_ITEMS}
    client.put(f"/api/v1/variants/{fb['id']}/checklist", json={"checklist_state": all_true})
    pub_ok = client.post(f"/api/v1/variants/{fb['id']}/publish-facebook", json={})
    assert pub_ok.status_code == 200
    pub_data = pub_ok.json()
    assert pub_data["simulated"] is True
    assert pub_data["post_id"].startswith("demo_")
    assert pub_data["permalink_url"] is None
    assert pub_data["variant"]["status"] == "published_manual"
