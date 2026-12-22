import hashlib
import hmac

import httpx

from app import config

BASE_URL = "https://api.razorpay.com/v1"


class PaymentError(Exception):
    pass


def _auth() -> tuple[str, str]:
    if not config.RAZORPAY_KEY_ID or not config.RAZORPAY_KEY_SECRET:
        raise PaymentError("Razorpay keys are missing in backend/.env")
    return (config.RAZORPAY_KEY_ID, config.RAZORPAY_KEY_SECRET)  # HTTP Basic auth


async def create_subscription(plan_id: str, notes: dict) -> dict:
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(
            f"{BASE_URL}/subscriptions",
            auth=_auth(),
            json={
                "plan_id": plan_id,
                "total_count": 120,   # bill monthly for up to 10 years, until cancelled
                "customer_notify": 1,
                "notes": notes,       # shows in the Razorpay dashboard; handy for support
            },
        )
    if resp.status_code >= 400:
        raise PaymentError(f"Razorpay: create subscription failed ({resp.status_code}): {resp.text}")
    return resp.json()


def _sign(secret: str, message: bytes) -> str:
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def verify_checkout(payment_id: str, subscription_id: str, signature: str) -> bool:
    """Proves the checkout result really came from Razorpay."""
    expected = _sign(config.RAZORPAY_KEY_SECRET, f"{payment_id}|{subscription_id}".encode())
    return hmac.compare_digest(expected, signature)


def verify_webhook(raw_body: bytes, signature: str) -> bool:
    """Proves a webhook request really came from Razorpay. Must use the RAW body bytes."""
    if not config.RAZORPAY_WEBHOOK_SECRET:
        return False
    return hmac.compare_digest(_sign(config.RAZORPAY_WEBHOOK_SECRET, raw_body), signature or "")