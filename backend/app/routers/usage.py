from datetime import datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import get_current_user
from app.models import ApiKey, UsageEvent, User
from app.schemas import UsageByKey, UsageDay, UsagePair, UsageSummary, UsageTotals

router = APIRouter(prefix="/api/usage", tags=["usage"])

# India has no daylight saving, so a fixed +05:30 offset is exact.
IST = timezone(timedelta(hours=5, minutes=30), "IST")

# Reusable SQL expressions
MINUTES = func.coalesce(func.sum(UsageEvent.audio_seconds), 0) / 60.0
TURNS = func.count(UsageEvent.id)


def _r(x) -> float:
    return round(float(x or 0), 2)


@router.get("", response_model=UsageSummary)
async def usage_summary(
    days: int = Query(30, ge=1, le=90),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    today = datetime.now(IST).date()
    first_day = today - timedelta(days=days - 1)
    since = datetime.combine(first_day, time.min, tzinfo=IST)
    month_start = datetime.combine(today.replace(day=1), time.min, tzinfo=IST)

    in_period = (UsageEvent.org_id == user.org_id, UsageEvent.created_at >= since)

    # Totals + latency percentiles for the period
    total = (await session.execute(
        select(
            MINUTES,
            TURNS,
            func.percentile_cont(0.5).within_group(UsageEvent.latency_ms),
            func.percentile_cont(0.95).within_group(UsageEvent.latency_ms),
        ).where(*in_period)
    )).one()

    # Calendar month so far (what billing will count)
    month_minutes = (await session.execute(
        select(MINUTES).where(UsageEvent.org_id == user.org_id, UsageEvent.created_at >= month_start)
    )).scalar_one()

    # Per day, grouped by the India-time date, not the UTC date
    local_day = func.date(func.timezone("Asia/Kolkata", UsageEvent.created_at)).label("day")
    day_rows = (await session.execute(
        select(local_day, MINUTES, TURNS).where(*in_period).group_by(local_day)
    )).all()
    found = {row[0]: row for row in day_rows}
    by_day = []
    for i in range(days):  # fill days with no calls as 0, so the chart has no gaps
        d = first_day + timedelta(days=i)
        row = found.get(d)
        by_day.append(UsageDay(day=d, minutes=_r(row[1]) if row else 0, turns=row[2] if row else 0))

    # Per language pair
    pair_rows = (await session.execute(
        select(UsageEvent.source_lang, UsageEvent.target_lang, MINUTES, TURNS)
        .where(*in_period)
        .group_by(UsageEvent.source_lang, UsageEvent.target_lang)
        .order_by(MINUTES.desc())
    )).all()

    # Per API key (outer join: demo calls have no key)
    key_rows = (await session.execute(
        select(UsageEvent.api_key_id, ApiKey.name, ApiKey.prefix, MINUTES, TURNS)
        .outerjoin(ApiKey, ApiKey.id == UsageEvent.api_key_id)
        .where(*in_period)
        .group_by(UsageEvent.api_key_id, ApiKey.name, ApiKey.prefix)
        .order_by(MINUTES.desc())
    )).all()

    return UsageSummary(
        days=days,
        month_minutes=_r(month_minutes),
        totals=UsageTotals(
            minutes=_r(total[0]),
            turns=total[1],
            p50_latency_ms=round(total[2]) if total[2] is not None else None,
            p95_latency_ms=round(total[3]) if total[3] is not None else None,
        ),
        by_day=by_day,
        by_pair=[UsagePair(source_lang=s, target_lang=t, minutes=_r(m), turns=n) for s, t, m, n in pair_rows],
        by_key=[
            UsageByKey(key_id=k, name=name or "Dashboard demo", prefix=prefix, minutes=_r(m), turns=n)
            for k, name, prefix, m, n in key_rows
        ],
    )