"""Tests for Null-Preserving, Denominator-Explicit Analytics."""


def test_null_safe_analytics_math_and_validation(client):
    proj = client.post(
        "/api/v1/projects", json={"title": "Analytics Math", "platforms": ["tiktok"]}
    ).json()
    pid = proj["id"]
    client.put(
        f"/api/v1/projects/{pid}/brief",
        json={
            "topic": "Video kiểm thử chỉ số xem lại",
            "audience": "Nhà sáng tạo nội dung",
            "objective": "retention",
            "platforms": ["tiktok"],
            "format_by_platform": {"tiktok": "short_video"},
        },
    )
    tt = client.post(
        f"/api/v1/projects/{pid}/variants",
        json={"formula": "storytelling", "overwrite_existing": False},
    ).json()[0]

    # Negative value rejected
    neg = client.post(f"/api/v1/variants/{tt['id']}/metrics", json={"views": -10})
    assert neg.status_code == 422

    # PRD REQ-09 acceptance criteria exact test case
    snap = client.post(
        f"/api/v1/variants/{tt['id']}/metrics",
        json={
            "average_watch_seconds": 45,
            "duration_seconds": 30,
            "completed_views": 200,
            "views": 1000,
            "reach": None,
            "likes": 50,
            "comments": None,
        },
    )
    assert snap.status_code == 201
    data = snap.json()
    assert data["reach"] is None
    assert data["computed"]["average_watch_pct"] == 150.0
    assert data["computed"]["completion_rate_pct"] == 20.0
    assert data["computed"]["er_by_reach_pct"] is None
    assert data["computed"]["engagement"] == 50
    assert "comments" in data["computed"]["missing_engagement_components"]
    assert all(h.startswith("[Giả thuyết]") for h in data["analysis"]["hypotheses"])

    del_res = client.delete(f"/api/v1/variants/{tt['id']}/metrics/{data['id']}")
    assert del_res.status_code == 204
