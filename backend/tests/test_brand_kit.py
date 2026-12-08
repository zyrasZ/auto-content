"""Tests for BrandKit Hex validation and single-default invariant."""


def test_brand_kit_hex_and_default_promotion(client):
    # Invalid hex returns 422
    bad_hex = client.post(
        "/api/v1/brand-kits",
        json={"shop_name": "Test Brand", "bg_color": "not-a-hex"},
    )
    assert bad_hex.status_code == 422

    # Create Kit B as default -> clears previous defaults
    kit_b = client.post(
        "/api/v1/brand-kits",
        json={
            "shop_name": "Studio Mới",
            "bg_color": "#fff",
            "text_color": "#111111",
            "accent_color": "#2563eb",
            "is_default": True,
        },
    )
    assert kit_b.status_code == 201
    kit_b_data = kit_b.json()
    assert kit_b_data["bg_color"] == "#FFF"
    assert kit_b_data["accent_color"] == "#2563EB"
    assert kit_b_data["is_default"] is True

    all_kits = client.get("/api/v1/brand-kits").json()
    defaults = [k for k in all_kits if k["is_default"]]
    assert len(defaults) == 1
    assert defaults[0]["id"] == kit_b_data["id"]

    # Deleting default kit promotes remaining latest kit automatically
    del_res = client.delete(f"/api/v1/brand-kits/{kit_b_data['id']}")
    assert del_res.status_code == 204
    after = client.get("/api/v1/brand-kits").json()
    assert len([k for k in after if k["is_default"]]) == 1
