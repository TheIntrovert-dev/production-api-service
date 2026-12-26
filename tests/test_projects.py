from app.models.user import User, UserRole


def create_user_and_token(client, email):
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "Test User",
            "password": "A-Strong-Password-123",
        },
    )
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "A-Strong-Password-123",
        },
    )
    return response.json()["access_token"]


def test_user_can_create_and_list_own_projects(client):
    token = create_user_and_token(client, "owner@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Portfolio API",
            "description": "A backend engineering project",
        },
    )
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


def test_manager_can_read_but_not_delete_others_project(client, db_session):
    owner_token = create_user_and_token(client, "owner@example.com")
    manager_token = create_user_and_token(client, "manager@example.com")

    manager = db_session.query(User).filter_by(email="manager@example.com").one()
    manager.role = UserRole.manager
    db_session.commit()

    created = client.post(
        "/api/v1/projects",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={"name": "Team project"},
    )
    project_id = created.json()["id"]
    manager_headers = {"Authorization": f"Bearer {manager_token}"}

    assert client.get(f"/api/v1/projects/{project_id}", headers=manager_headers).status_code == 200
    assert (
        client.delete(f"/api/v1/projects/{project_id}", headers=manager_headers).status_code == 404
    )


def test_owner_and_admin_can_delete_project(client, db_session):
    owner_token = create_user_and_token(client, "owner2@example.com")
    admin_token = create_user_and_token(client, "admin@example.com")

    admin = db_session.query(User).filter_by(email="admin@example.com").one()
    admin.role = UserRole.admin
    db_session.commit()

    owner_headers = {"Authorization": f"Bearer {owner_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    first = client.post("/api/v1/projects", headers=owner_headers, json={"name": "First"})
    second = client.post("/api/v1/projects", headers=owner_headers, json={"name": "Second"})

    first_id = first.json()["id"]
    second_id = second.json()["id"]

    assert client.delete(f"/api/v1/projects/{first_id}", headers=owner_headers).status_code == 204
    assert client.delete(f"/api/v1/projects/{second_id}", headers=admin_headers).status_code == 204


def test_project_pagination_and_validation(client):
    token = create_user_and_token(client, "pager@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    for idx in range(3):
        res = client.post("/api/v1/projects", headers=headers, json={"name": f"Project {idx}"})
        assert res.status_code == 201

    page = client.get("/api/v1/projects?skip=1&limit=1", headers=headers)
    assert page.status_code == 200
    assert len(page.json()) == 1
    assert page.json()[0]["name"] == "Project 1"

    assert client.get("/api/v1/projects?limit=101", headers=headers).status_code == 422
    assert client.get("/api/v1/projects?skip=-1", headers=headers).status_code == 422
    assert client.get("/api/v1/projects/999999", headers=headers).status_code == 404
    assert client.post("/api/v1/projects", headers=headers, json={"name": "x"}).status_code == 422
