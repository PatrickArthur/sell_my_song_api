# server/tests/test_subscribe.py
SUBSCRIBE_URL = "/api/subscribe"

def test_subscribe_success(client):
    r = client.post(SUBSCRIBE_URL, json={"email": "fan@example.com"})
    assert r.status_code == 200
    data = r.json()
    assert data.get("ok") is True
    assert isinstance(data.get("id"), int)

def test_subscribe_duplicate_idempotent(client):
    first = client.post(SUBSCRIBE_URL, json={"email": "repeat@example.com"})
    assert first.status_code == 200

    second = client.post(SUBSCRIBE_URL, json={"email": "repeat@example.com"})
    assert second.status_code == 200
    assert "already" in second.json().get("message", "").lower()

def test_subscribe_rejects_invalid_email(client):
    r = client.post(SUBSCRIBE_URL, json={"email": "not-an-email"})
    # Pydantic EmailStr should produce 422
    assert r.status_code == 422
