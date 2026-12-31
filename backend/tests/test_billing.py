import hashlib
import hmac
import json

SECRET = "test_webhook_secret"  # set in conftest.py


def sign(body: bytes) -> str:
    return hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()


async def test_webhook_rejects_forged_signature(client):
    body = json.dumps({"event": "subscription.activated", "payload": {}}).encode()
    r = await client.post(
        "/api/billing/webhook", content=body,
        headers={"x-razorpay-signature": "forged", "Content-Type": "application/json"},
    )
    assert r.status_code == 400


async def test_webhook_accepts_signed_event_it_ignores(client):
    # Razorpay retries anything that isn't 2xx, so unknown events must still return 2xx.
    body = json.dumps({"event": "payment.authorized", "payload": {}}).encode()
    r = await client.post(
        "/api/billing/webhook", content=body,
        headers={"x-razorpay-signature": sign(body), "Content-Type": "application/json"},
    )
    assert 200 <= r.status_code < 300


async def test_new_account_has_trial_quota(client, signup_user):
    await signup_user()
    r = await client.get("/api/billing/quota")
    assert r.status_code == 200