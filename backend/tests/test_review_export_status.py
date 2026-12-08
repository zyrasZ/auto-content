"""Tests for 7-criterion Rubric, 6-item Checklist Gate, and UTF-8 Export."""

from app.services.creator.rubric import DEFAULT_CHECKLIST_ITEMS


def test_review_checklist_gate_and_utf8_export(client):
    proj = client.post(
        "/api/v1/projects", json={"title": "Xuất khẩu UTF-8 Tiếng Việt", "platforms": ["facebook"]}
    ).json()
    pid = proj["id"]
    client.put(
        f"/api/v1/projects/{pid}/brief",
        json={
            "topic": "Mật ong hoa nhãn Hưng Yên nguyên chất",
            "audience": "Gia đình quan tâm thực phẩm sạch",
            "objective": "sales",
            "platforms": ["facebook"],
            "format_by_platform": {"facebook": "image_post"},
        },
    )
    fb = client.post(
        f"/api/v1/projects/{pid}/variants",
        json={"formula": "aida", "overwrite_existing": False},
    ).json()[0]

    # Empty hook yields total_score = None
    client.patch(f"/api/v1/variants/{fb['id']}", json={"hook": ""})
    rev_incomplete = client.post(f"/api/v1/variants/{fb['id']}/review").json()
    assert rev_incomplete["total_score"] is None

    # Restore hook and clear hashtags -> no hashtag penalty
    client.patch(f"/api/v1/variants/{fb['id']}", json={"hook": "Mật ong thu hoạch đúng vụ hoa nhãn", "hashtags": []})
    rev_ok = client.post(f"/api/v1/variants/{fb['id']}/review").json()
    assert 0 <= rev_ok["total_score"] <= 100
    kw_score = next(c for c in rev_ok["criteria_scores"] if c["key"] == "keywords_hashtags")
    assert kw_score["score"] == 5

    # Incomplete checklist blocks status=ready
    blocked = client.post(f"/api/v1/variants/{fb['id']}/status", json={"status": "ready"})
    assert blocked.status_code == 422
    assert blocked.json()["error"]["code"] == "CHECKLIST_INCOMPLETE"

    # Tick all 6 checklist items
    all_true = {item["key"]: True for item in DEFAULT_CHECKLIST_ITEMS}
    client.put(f"/api/v1/variants/{fb['id']}/checklist", json={"checklist_state": all_true})
    ready_res = client.post(f"/api/v1/variants/{fb['id']}/status", json={"status": "ready"})
    assert ready_res.status_code == 200
    assert ready_res.json()["status"] == "ready"

    # UTF-8 Markdown and JSON exports preserve Vietnamese diacritics
    md_res = client.get(f"/api/v1/variants/{fb['id']}/export?format=md")
    assert md_res.status_code == 200
    assert "Mật ong hoa nhãn Hưng Yên" in md_res.content.decode("utf-8")

    json_res = client.get(f"/api/v1/variants/{fb['id']}/export?format=json")
    assert json_res.status_code == 200
    assert json_res.json()["variant"]["id"] == fb["id"]
