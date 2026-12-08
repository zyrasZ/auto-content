"""Tests for Projects CRUD, Brief validation/normalization, Research, and Ideas."""


def test_project_crud_and_filters(client):
    res = client.post("/api/v1/projects", json={"title": "A", "platforms": ["facebook"]})
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"

    fb_proj = client.post(
        "/api/v1/projects",
        json={"title": "Chiến dịch FB Tháng 12", "platforms": ["facebook", "facebook"]},
    )
    assert fb_proj.status_code == 201
    fb_data = fb_proj.json()
    assert fb_data["platforms"] == ["facebook"]

    tt_proj = client.post(
        "/api/v1/projects",
        json={"title": "Video TikTok Mới", "platforms": ["tiktok"]},
    )
    assert tt_proj.status_code == 201

    only_tt = client.get("/api/v1/projects?platform=tiktok").json()
    ids_tt = {p["id"] for p in only_tt}
    assert tt_proj.json()["id"] in ids_tt
    assert fb_data["id"] not in ids_tt

    del_res = client.delete(f"/api/v1/projects/{fb_data['id']}")
    assert del_res.status_code == 204
    assert client.get(f"/api/v1/projects/{fb_data['id']}").status_code == 404


def test_brief_validation_normalization_and_ideas_preservation(client):
    proj = client.post(
        "/api/v1/projects", json={"title": "Chiến dịch Trà Xanh", "platforms": ["facebook", "tiktok"]}
    ).json()
    pid = proj["id"]

    # Calling research before brief fails with BRIEF_REQUIRED
    no_brief = client.post(f"/api/v1/projects/{pid}/research")
    assert no_brief.status_code == 400
    assert no_brief.json()["error"]["code"] == "BRIEF_REQUIRED"

    # Invalid source URL fails validation
    bad_brief = client.put(
        f"/api/v1/projects/{pid}/brief",
        json={
            "topic": "Trà xanh matcha nguyên chất",
            "audience": "Nhân viên văn phòng 22-35 tuổi",
            "objective": "education",
            "platforms": ["tiktok"],
            "format_by_platform": {"tiktok": "image_post"},
            "source_urls": ["ftp://invalid-url.com"],
        },
    )
    assert bad_brief.status_code == 422

    # Valid brief normalizes tiktok image_post -> carousel
    good_brief = client.put(
        f"/api/v1/projects/{pid}/brief",
        json={
            "topic": "Trà xanh matcha nguyên chất",
            "audience": "Nhân viên văn phòng 22-35 tuổi",
            "objective": "education",
            "platforms": ["facebook", "tiktok"],
            "format_by_platform": {"facebook": "image_post", "tiktok": "image_post"},
            "facts": ["Thu hái vụ xuân", "Không đường tinh luyện"],
            "source_urls": ["https://example.com/matcha"],
            "target_duration_seconds": 30,
        },
    )
    assert good_brief.status_code == 200
    assert good_brief.json()["format_by_platform"]["tiktok"] == "carousel"

    res_summary = client.post(f"/api/v1/projects/{pid}/research")
    assert res_summary.status_code == 200
    assert "audienceSummary" in res_summary.json()["research_summary"]

    ideas_1 = client.post(f"/api/v1/projects/{pid}/ideas").json()
    assert 3 <= len(ideas_1) <= 5
    second_id = ideas_1[1]["id"]

    selected = client.post(f"/api/v1/projects/{pid}/ideas/{second_id}/select").json()
    assert any(i["id"] == second_id and i["is_selected"] for i in selected)

    # Regenerating ideas preserves the user's selected idea
    ideas_2 = client.post(f"/api/v1/projects/{pid}/ideas").json()
    assert any(i["id"] == second_id and i["is_selected"] for i in ideas_2)
