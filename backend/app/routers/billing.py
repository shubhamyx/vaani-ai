from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import get_current_user
from app.models import User
from app.plans import get_quota
from app.schemas import QuotaOut

router = APIRouter(prefix="/api/billing", tags=["billing"])


@router.get("/quota", response_model=QuotaOut)
async def quota(user: User = Depends(get_current_user), session: AsyncSession = Depends(get_session)):
    q = await get_quota(session, user.org)
    return QuotaOut(**q.__dict__, trial_ends_at=user.org.trial_ends_at)