import uuid
from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app import config
from app.db import SessionLocal
from app.models import Organization, UsageEvent

# India has no daylight saving, so a fixed +05:30 offset is exact.
IST = timezone(timedelta(hours=5, minutes=30), "IST")


@dataclass(frozen=True)
class Plan:
    name: str
    included_minutes: float | None  # None = unlimited
    hard_cap_minutes: float | None  # calls stop here; None = never (safety cap)
    price_inr: int | None = None    # monthly price; None = not sold online


PLANS: dict[str, Plan] = {
    "trial": Plan("Free trial", config.TRIAL_MINUTES, config.TRIAL_MINUTES),
    "starter": Plan("Starter", 1000, 3000, 1999),
    "growth": Plan("Growth", 6000, 18000, 9999),
    "enterprise": Plan("Enterprise", None, None),
    "inactive": Plan("No active plan", 0, 0),  # subscription cancelled, halted or ended
}


def month_start(now: datetime | None = None) -> datetime:
    """Midnight on the 1st of the current month, India time."""
    now = (now or datetime.now(IST)).astimezone(IST)
    return datetime.combine(now.date().replace(day=1), time.min, tzinfo=IST)


@dataclass
class Quota:
    plan: str                    # key in PLANS, e.g. "trial"
    plan_name: str
    period: str                  # "trial" or "month"
    used_minutes: float
    included_minutes: float | None
    limit_minutes: float | None  # where calls stop
    allowed: bool
    reason: str | None           # shown to the user when not allowed


async def get_quota(session: AsyncSession, org: Organization) -> Quota:
    plan = PLANS.get(org.plan, PLANS["trial"])
    is_trial = org.plan == "trial"

    query = select(func.coalesce(func.sum(UsageEvent.audio_seconds), 0)).where(UsageEvent.org_id == org.id)
    if not is_trial:
        query = query.where(UsageEvent.created_at >= month_start())  # trial counts everything since signup
    used = float(await session.scalar(query)) / 60

    def result(allowed: bool, reason: str | None = None) -> Quota:
        return Quota(
            plan=org.plan, plan_name=plan.name, period="trial" if is_trial else "month",
            used_minutes=round(used, 2), included_minutes=plan.included_minutes,
            limit_minutes=plan.hard_cap_minutes, allowed=allowed, reason=reason,
        )

    if org.plan == "inactive":
        return result(False, "Your subscription isn't active. Choose a plan to continue.")
    if is_trial and org.trial_ends_at and org.trial_ends_at < datetime.now(timezone.utc):
        return result(False, "Your free trial has ended. Choose a plan to continue.")
    if plan.hard_cap_minutes is not None and used >= plan.hard_cap_minutes:
        if is_trial:
            return result(False, "You've used all your free trial minutes. Choose a plan to continue.")
        return result(False, f"Monthly safety limit of {plan.hard_cap_minutes:.0f} minutes reached. Contact us to raise it.")
    return result(True)


async def check_quota(org_id: uuid.UUID) -> Quota:
    """Same as get_quota, with its own short session (for use inside a live call)."""
    async with SessionLocal() as session:
        org = await session.get(Organization, org_id)
        return await get_quota(session, org)