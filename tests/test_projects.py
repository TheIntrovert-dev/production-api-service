def create_user_and_token(client, email):
    client.post("/api/v1/auth/register", json={
        "email": email,
        "full_name": "Test User",
        "password": "A-Strong-Password-123",
    })
    response = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "A-Strong-Password-123",
    })
    return response.json()["access_token"]


def test_user_can_create_and_list_own_projects(client):
    token = create_user_and_token(client, "owner@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post("/api/v1/projects", headers=headers, json={
        "name": "Portfolio API",
        "description": "A backend engineering project",
    })
    assert created.status_code == 201
    project_id = created.json()["id"]

    listed = client.get("/api/v1/projects", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["id"] == project_id


def test_project_endpoints_require_authentication(client):
    response = client.get("/api/v1/projects")
    assert response.status_code == 401


def test_user_cannot_read_another_users_project(client):
    owner_token = create_user_and_token(client, "first@example.com")
    other_token = create_user_and_token(client, "second@example.com")

    created = client.post(
        "/api/v1/projects",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"name": "Private project"},
    )
    project_id = created.json()["id"]

    response = client.get(
        f"/api/v1/projects/{project_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert response.status_code == 404
