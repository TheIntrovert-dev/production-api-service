from app.models.user import User, UserRole


def register_and_login(client, email: str, full_name: str = "Test User") -> tuple[int, str]:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": full_name,
            "password": "A-Strong-Password-123",
        },
    )
    assert reg.status_code == 201
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "A-Strong-Password-123"},
    )
    assert login.status_code == 200
    return reg.json()["id"], login.json()["access_token"]


def test_read_and_update_current_user(client):
    _, token = register_and_login(client, "me@example.com", "Original Name")
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/v1/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Original Name"
    assert me.json()["role"] == "user"

    updated = client.patch("/api/v1/users/me", headers=headers, json={"full_name": "Updated Name"})
    assert updated.status_code == 200
    assert updated.json()["full_name"] == "Updated Name"


def test_list_users_requires_manager_or_admin(client, db_session):
    _, user_token = register_and_login(client, "normal@example.com")
    _, manager_token = register_and_login(client, "mgr@example.com")

    manager = db_session.query(User).filter_by(email="mgr@example.com").one()
    manager.role = UserRole.manager
    db_session.commit()

    assert (
        client.get("/api/v1/users", headers={"Authorization": f"Bearer {user_token}"}).status_code
        == 403
    )
    mgr_res = client.get("/api/v1/users", headers={"Authorization": f"Bearer {manager_token}"})
    assert mgr_res.status_code == 200
    assert len(mgr_res.json()) == 2


def test_deactivate_user_requires_admin_and_blocks_login(client, db_session):
    target_id, target_token = register_and_login(client, "target@example.com")
    _, admin_token = register_and_login(client, "admin@example.com")

    admin = db_session.query(User).filter_by(email="admin@example.com").one()
    admin.role = UserRole.admin
    db_session.commit()

    # Non-admin cannot deactivate
    forbidden = client.patch(
        f"/api/v1/users/{target_id}/deactivate",
        headers={"Authorization": f"Bearer {target_token}"},
    )
    assert forbidden.status_code == 403

    # Admin can deactivate
    deactivated = client.patch(
        f"/api/v1/users/{target_id}/deactivate",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    # Existing token is rejected
    me_res = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {target_token}"})
    assert me_res.status_code == 401

    # Login is rejected
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "target@example.com", "password": "A-Strong-Password-123"},
    )
    assert login.status_code == 403


def test_update_current_user_rejects_null_full_name(client):
    _, token = register_and_login(client, "nonull@example.com", "Valid Name")
    response = client.patch(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"full_name": None},
    )
    assert response.status_code == 422


def test_deactivate_missing_user_returns_404(client, db_session):
    _, admin_token = register_and_login(client, "admin404@example.com")
    admin = db_session.query(User).filter_by(email="admin404@example.com").one()
    admin.role = UserRole.admin
    db_session.commit()

    response = client.patch(
        "/api/v1/users/999999/deactivate",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 404


def test_users_me_requires_authentication(client):
    assert client.get("/api/v1/users/me").status_code == 401
