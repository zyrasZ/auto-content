"""Tests for Public Demo isolation, /demo/reset, quota fallback, and security gates."""

from fastapi.testclient import TestClient

from app.core.database import get_db
from app.main import create_app


def test_guest_session_isolation_reset_and_security_gates(db_session_factory):
    app = create_app()

    def _override_get_db():
        db = db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db

    with TestClient(app) as client_a, TestClient(app) as client_b:
        tok_a = client_a.post("/api/v1/demo/session").json()["session_token"]
        tok_b = client_b.post("/api/v1/demo/session").json()["session_token"]
        assert tok_a != tok_b

        client_a.headers.update({"X-Demo-Session": tok_a})
        client_b.headers.update({"X-Demo-Session": tok_b})

        # Both sessions start with 2 fictional Brand Kits & 2 showcase projects
        assert len(client_a.get("/api/v1/brand-kits").json()) == 2
        assert len(client_a.get("/api/v1/projects").json()) == 2

        # Create private project in Session A
        proj_a = client_a.post(
            "/api/v1/projects", json={"title": "Bí mật Session A", "platforms": ["facebook"]}
        ).json()

        # SEC-02: Session B cannot access Session A's project
        cross = client_b.get(f"/api/v1/projects/{proj_a['id']}")
        assert cross.status_code == 404

        # Reset Demo in Session A restores clean 2-kit, 2-project state
        reset_res = client_a.post("/api/v1/demo/reset")
        assert reset_res.status_code == 200
        assert reset_res.json() == {"ok": True, "projects_seeded": 2, "brand_kits_seeded": 2}
        assert client_a.get(f"/api/v1/projects/{proj_a['id']}").status_code == 404

        # SEC-03: Live Meta routes blocked in DEMO_MODE=true
        assert client_a.post("/api/v1/facebook/test-env").status_code == 403
        assert (
            client_a.post(
                "/api/v1/facebook/pages/connect-token",
                json={"page_id": "123", "access_token": "abc"},
            ).status_code
            == 403
        )
        assert client_a.get("/api/v1/facebook/auth-url").status_code == 403

        # SEC-01: Health never leaks secret keys
        health = client_a.get("/api/v1/health").json()
        assert "gemini_api_key" not in health
        assert "database_url" not in health
        assert health["demo_mode"] is True
