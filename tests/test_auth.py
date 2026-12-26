from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import settings
from app.core.security import ALGORITHM


def test_register_and_login(client):
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": "sam@example.com",
            "full_name": "Sam Developer",
            "password": "A-Strong-Password-123",
        },
    )
    assert registration.status_code == 201
    assert registration.json()["email"] == "sam@example.com"
    assert registration.json()["role"] == "user"
    assert "hashed_password" not in registration.json()

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "sam@example.com",
            "password": "A-Strong-Password-123",
        },
    )
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    assert login.json()["access_token"]


def test_register_cannot_escalate_role(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "attacker@example.com",
            "full_name": "Normal User",
            "password": "A-Strong-Password-123",
            "role": "admin",
        },
    )
    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_duplicate_registration_is_rejected(client):
    payload = {
        "email": "sam@example.com",
        "full_name": "Sam Developer",
        "password": "A-Strong-Password-123",
    }
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 409


def test_email_matching_is_case_insensitive(client):
    payload = {
        "email": "CaseUser@Example.COM",
        "full_name": "Case User",
        "password": "A-Strong-Password-123",
    }
    reg = client.post("/api/v1/auth/register", json=payload)
    assert reg.status_code == 201
    assert reg.json()["email"] == "caseuser@example.com"

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "caseuser@example.com", "password": "A-Strong-Password-123"},
    )
    assert login.status_code == 200


def test_invalid_login_is_rejected(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "nobody@example.com",
            "password": "wrong-password",
        },
    )
    assert response.status_code == 401


def test_invalid_and_expired_tokens_are_rejected(client):
    bad = client.get("/api/v1/users/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert bad.status_code == 401

    expired_token = jwt.encode(
        {"sub": "1", "exp": datetime.now(UTC) - timedelta(minutes=5)},
        settings.secret_key,
        algorithm=ALGORITHM,
    )
    expired = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert expired.status_code == 401

    no_exp_token = jwt.encode({"sub": "1"}, settings.secret_key, algorithm=ALGORITHM)
    no_exp = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {no_exp_token}"})
    assert no_exp.status_code == 401


def test_registration_validation_errors(client):
    assert (
        client.post(
            "/api/v1/auth/register",
            json={
                "email": "not-an-email",
                "full_name": "Valid Name",
                "password": "A-Strong-Password",
            },
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/auth/register",
            json={"email": "short@example.com", "full_name": "Valid Name", "password": "short"},
        ).status_code
        == 422
    )
    assert client.post("/api/v1/auth/register", json={"email": "x@example.com"}).status_code == 422
