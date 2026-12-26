import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_default_or_short_secret():
    with pytest.raises(ValidationError):
        Settings(environment="production", secret_key="development-only-change-this-secret")

    with pytest.raises(ValidationError):
        Settings(environment="production", secret_key="too-short")


def test_production_rejects_debug_and_wildcard_cors():
    strong_secret = "a" * 40
    with pytest.raises(ValidationError):
        Settings(environment="production", secret_key=strong_secret, debug=True)

    with pytest.raises(ValidationError):
        Settings(environment="production", secret_key=strong_secret, cors_origins=["*"])


def test_production_accepts_valid_configuration():
    strong_secret = "a" * 40
    cfg = Settings(
        environment="production",
        secret_key=strong_secret,
        debug=False,
        cors_origins=["https://api.example.com"],
    )
    assert cfg.environment == "production"
    assert cfg.secret_key == strong_secret


def test_security_headers_present(client):
    health = client.get("/health")
    assert health.status_code == 200
    assert health.headers["X-Content-Type-Options"] == "nosniff"
    assert health.headers["X-Frame-Options"] == "DENY"
    assert health.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"

    api_res = client.get("/api/v1/projects")
    assert api_res.status_code == 401
    assert api_res.headers["Cache-Control"] == "no-store"
