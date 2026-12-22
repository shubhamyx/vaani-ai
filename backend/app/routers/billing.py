import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import config, payments
from app.db import get_session
from app.deps import get_current_user
from app.models import Organization, Subscription, User
from app.plans import PLANS, get_quota
from app.schemas import PlanOut, QuotaOut, SubscribeIn, SubscribeOut, VerifyIn

router = APIRouter(prefix="/api/billing", tags=["billing"])


def _quota_out(q, org: Organization) -> QuotaOut:
    return QuotaOut(**q.__dict__, trial_ends_at=org.trial_ends_at)


@router.get("/quota", response_model=QuotaOut)
async def quota(user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    return _quota_out(await get_quota(session, user.org), user.org)


@router.get("/plans", response_model=list[PlanOut])
async def plans():
    """Plans that can be bought online, straight from plans.py."""
    return [PlanOut(id=k, name=p.name, price_inr=p.price_inr, included_minutes=p.included_minutes)
            for k, p in PLANS.items() if p.price_inr]


@router.post("/subscribe", response_model=SubscribeOut)
async def subscribe(body: SubscribeIn, user: User = Depends(get_current_user),
                    session: AsyncSession = Depends(get_session)):
    if user.role != "owner":
        if user.org.plan in ("starter", "growth", "enterprise"):
            raise HTTPException(status.HTTP_409_CONFLICT, "You already have an active plan. Contact us to change it.")
    plan_id = config.RAZORPAY_PLAN_IDS.get(body.plan)
    if not plan_id:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Razorpay plan id for '{body.plan}' is missing in .env")

    try:
        sub = await payments.create_subscription(plan_id, notes={"org_id": str(user.org_id), "plan": body.plan})
    except payments.PaymentError as e:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(e))

    session.add(Subscription(org_id=user.org_id, razorpay_subscription_id=sub["id"], plan=body.plan))
    await session.commit()

    p = PLANS[body.plan]
    return SubscribeOut(subscription_id=sub["id"], key_id=config.RAZORPAY_KEY_ID,
                        plan_name=p.name, price_inr=p.price_inr)


@router.post("/verify", response_model=QuotaOut)
async def verify(body: VerifyIn, user: User = Depends(get_current_user),
                 session: AsyncSession = Depends(get_session)):
    # Look up OUR record, scoped to this org: never trust ids from the browser alone.
    sub = await session.scalar(select(Subscription).where(
        Subscription.razorpay_subscription_id == body.razorpay_subscription_id,
        Subscription.org_id == user.org_id,
    ))
    if sub is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Subscription not found")
    if not payments.verify_checkout(body.razorpay_payment_id, sub.razorpay_subscription_id, body.razorpay_signature):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Payment could not be verified")

    sub.status = "active"
    user.org.plan = sub.plan
    await session.commit()
    return _quota_out(await get_quota(session, user.org), user.org)


@router.post("/webhook")
async def webhook(request: Request, session: AsyncSession = Depends(get_session)):
    """
    Called by Razorpay, not by users: no login, the signature is the authentication.
    Always answer 2xx for events we choose to ignore, or Razorpay keeps retrying them.
    """
    raw = await request.body()  # the exact bytes Razorpay signed; parse only AFTER verifying
    if not payments.verify_webhook(raw, request.headers.get("x-razorpay-signature", "")):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid signature")

    event = json.loads(raw)
    name = event.get("event", "")
    entity = event.get("payload", {}).get("subscription", {}).get("entity", {})

    sub = await session.scalar(select(Subscription).where(Subscription.razorpay_subscription_id == entity.get("id")))
    if sub is None:
        return {"ok": True, "ignored": "unknown subscription"}
    org = await session.get(Organization, sub.org_id)

    if name in ("subscription.activated", "subscription.charged"):
        sub.status = "active"
        org.plan = sub.plan
    elif name in ("subscription.halted", "subscription.cancelled", "subscription.completed"):
        sub.status = name.split(".", 1)[1]
        if org.plan == sub.plan:
            org.plan = "inactive"
    else:
        return {"ok": True, "ignored": name}

    if entity.get("current_end"):
        sub.current_end = datetime.fromtimestamp(entity["current_end"], tz=timezone.utc)
    await session.commit()
    return {"ok": True}