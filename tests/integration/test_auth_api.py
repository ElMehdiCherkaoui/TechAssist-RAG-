from sqlalchemy.orm import Session
from app.modules.auth.models import User


def test_register_login_and_me_flow(client):
    reg_res = client.post(
        "/auth/register",
        json={"email": "tech1@company.com", "password": "Password123"},
    )
    assert reg_res.status_code == 201
    assert reg_res.json()["email"] == "tech1@company.com"

    dup_res = client.post(
        "/auth/register",
        json={"email": "tech1@company.com", "password": "Password123"},
    )
    assert dup_res.status_code == 409

    login_res = client.post(
        "/auth/login",
        json={"email": "tech1@company.com", "password": "Password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "tech1@company.com"


def test_protected_routes_return_401_without_token(client):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/history").status_code == 401
    assert client.post("/query", json={"question": "DNS error?"}).status_code == 401


def test_inactive_user_returns_403(client, db_session: Session):
    client.post(
        "/auth/register",
        json={"email": "disabled@company.com", "password": "Password123"},
    )
    login_res = client.post(
        "/auth/login",
        json={"email": "disabled@company.com", "password": "Password123"},
    )
    token = login_res.json()["access_token"]

    # Deactivate user in DB
    user = db_session.query(User).filter(User.email == "disabled@company.com").first()
    user.isactive = False
    db_session.commit()

    res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403