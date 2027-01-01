def _register_and_get_headers(client, email: str) -> dict[str, str]:
    client.post("/auth/register", json={"email": email, "password": "Password123"})
    res = client.post("/auth/login", json={"email": email, "password": "Password123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_query_persistence_pagination_and_user_isolation(client):
    headers_user_a = _register_and_get_headers(client, "alice@company.com")
    headers_user_b = _register_and_get_headers(client, "bob@company.com")

    q_ids = []
    for i in range(1, 4):
        res = client.post(
            "/query",
            json={"question": f"How to fix VPN error {i}?"},
            headers=headers_user_a,
        )
        assert res.status_code == 200
        body = res.json()
        assert body["sources"][0]["page"] == 42
        q_ids.append(body["id"])

    hist_res = client.get("/history?page=1&size=2", headers=headers_user_a)
    assert hist_res.status_code == 200
    hist_data = hist_res.json()
    assert hist_data["total"] == 3
    assert hist_data["pages"] == 2
    assert len(hist_data["items"]) == 2

    detail_a = client.get(f"/history/{q_ids[0]}", headers=headers_user_a)
    assert detail_a.status_code == 200
    assert detail_a.json()["id"] == q_ids[0]

    hist_b = client.get("/history", headers=headers_user_b)
    assert hist_b.status_code == 200
    assert hist_b.json()["total"] == 0

    forbidden_detail = client.get(f"/history/{q_ids[0]}", headers=headers_user_b)
    assert forbidden_detail.status_code == 404