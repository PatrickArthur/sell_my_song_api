# server/tests/test_checkout.py
from app.main import app
import app.routers.checkout as checkout
from app.services.stripe_svc import StripeService

class DummySession:
    def __init__(self, id="cs_test_123", url="https://stripe.test/checkout", payment_status="paid"):
        self.id = id
        self.url = url
        self.payment_status = payment_status

class DummyStripe:
    def __init__(self):
        self.created_with = None
        self.retrieved = {}

    def create_checkout_session(self, price_id, success_url, cancel_url):
        self.created_with = {
            "price_id": price_id,
            "success_url": success_url,
            "cancel_url": cancel_url,
        }
        return DummySession()

    def retrieve_session(self, session_id):
        return self.retrieved.get(session_id, DummySession(id=session_id, payment_status="paid"))

def test_create_checkout_session_success(client):
    dummy = DummyStripe()
    app.dependency_overrides[checkout.get_stripe] = lambda: dummy
    try:
        r = client.post("/api/create-checkout-session")
        assert r.status_code == 200
        data = r.json()
        assert "id" in data and "url" in data
        assert dummy.created_with is not None
    finally:
        app.dependency_overrides.clear()

def test_create_checkout_session_error(client, monkeypatch):
    # Bulletproof: even if DI slips, force the method to raise
    def _raise(*_, **__):
        raise RuntimeError("boom")
    monkeypatch.setattr(StripeService, "create_checkout_session", _raise, raising=True)

    r = client.post("/api/create-checkout-session")
    assert r.status_code == 400
    assert "boom" in r.text

def test_claim_requires_paid(client):
    dummy = DummyStripe()
    dummy.retrieved["cs_unpaid"] = DummySession(id="cs_unpaid", payment_status="unpaid")
    app.dependency_overrides[checkout.get_stripe] = lambda: dummy
    try:
        r = client.get("/api/claim", params={"session_id": "cs_unpaid"})
        assert r.status_code == 402
        assert "Payment not settled" in r.text
    finally:
        app.dependency_overrides.clear()

def test_claim_returns_token(client):
    dummy = DummyStripe()
    app.dependency_overrides[checkout.get_stripe] = lambda: dummy
    try:
        r = client.get("/api/claim", params={"session_id": "cs_paid"})
        assert r.status_code == 200
        data = r.json()
        assert "token" in data and isinstance(data["token"], str) and len(data["token"]) > 10
    finally:
        app.dependency_overrides.clear()