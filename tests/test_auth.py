def test_register_and_login(client):
    registration = client.post("/api/v1/auth/register", json={
        "email": "sam@example.com",
        "full_name": "Sam Developer",
        "password": "A-Strong-Password-123",
    })
    assert registration.status_code == 201
    assert registration.json()["email"] == "sam@example.com"
    assert "hashed_password" not in registration.json()

    login = client.post("/api/v1/auth/login", json={
        "email": "sam@example.com",
        "password": "A-Strong-Password-123",
    })
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    assert login.json()["access_token"]


def test_duplicate_registration_is_rejected(client):
    payload = {
        "email": "sam@example.com",
        "full_name": "Sam Developer",
        "password": "A-Strong-Password-123",
    }
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 409


def test_invalid_login_is_rejected(client):
    response = client.post("/api/v1/auth/login", json={
        "email": "nobody@example.com",
        "password": "wrong-password",
    })
    assert response.status_code == 401
