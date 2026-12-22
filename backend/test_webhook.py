"""
Simulates a Razorpay webhook. Usage (from backend/, server running):
    python test_webhook.py sub_XXXX subscription.activated
    python test_webhook.py sub_XXXX subscription.cancelled
"""
import hashlib
import hmac
import json
import sys

import httpx

from app import config

URL = "http://localhost:8000/api/billing/webhook"
sub_id = sys.argv[1]
event = sys.argv[2] if len(sys.argv) > 2 else "subscription.activated"

body = json.dumps({
    "event": event,
    "payload": {"subscription": {"entity": {"id": sub_id, "current_end": 1798761600}}},  # 1 Jan 2027
}).encode()
good = hmac.new(config.RAZORPAY_WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()

r = httpx.post(URL, content=body, headers={"content-type": "application/json", "x-razorpay-signature": good})
print("signed:", r.status_code, r.text)

r = httpx.post(URL, content=body, headers={"content-type": "application/json", "x-razorpay-signature": "forged"})
print("forged:", r.status_code, r.text)