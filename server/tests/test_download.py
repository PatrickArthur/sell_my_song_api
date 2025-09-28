# server/tests/test_download.py
from app.config import settings
from app.services.tokens import TokenService

def test_download_invalid_token(client):
    r = client.get("/api/download", params={"token": "bad-token"})
    assert r.status_code == 403

def test_download_file_not_found(client, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "file_path", str(tmp_path / "missing.mp3"), raising=False)
    ts = TokenService(settings.stripe_secret_key or "testsecret")
    token = ts.sign({"sid": "cs_123"})
    r = client.get("/api/download", params={"token": token})
    assert r.status_code == 404

def test_download_success(client):
    ts = TokenService(settings.stripe_secret_key or "testsecret")
    token = ts.sign({"sid": "cs_123"})
    r = client.get("/api/download", params={"token": token})
    assert r.status_code == 200
    assert r.headers.get("content-type", "").startswith("audio/")