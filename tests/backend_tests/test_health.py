"""Tests for the health API."""

from backend import create_app


def test_health():
    app = create_app()
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}
