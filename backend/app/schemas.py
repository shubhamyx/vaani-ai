import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SignupRequest(BaseModel):
    company_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class OrgOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # can be built from a SQLAlchemy object

    id: uuid.UUID
    name: str
    plan: str
    trial_ends_at: datetime | None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    role: str
    email_verified: bool
    org: OrgOut

class ApiKeyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=60)


class ApiKeyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    prefix: str
    created_at: datetime
    last_used_at: datetime | None
    revoked_at: datetime | None


class ApiKeyCreated(ApiKeyOut):
    key: str  # the full key, only ever returned by the create endpoint 



class UsageTotals(BaseModel):
    minutes: float
    turns: int
    p50_latency_ms: int | None
    p95_latency_ms: int | None


class UsageDay(BaseModel):
    day: date
    minutes: float
    turns: int


class UsagePair(BaseModel):
    source_lang: str
    target_lang: str
    minutes: float
    turns: int


class UsageByKey(BaseModel):
    key_id: uuid.UUID | None  # None = dashboard demo calls
    name: str
    prefix: str | None
    minutes: float
    turns: int


class UsageSummary(BaseModel):
    days: int
    month_minutes: float  # calendar month so far, India time; what billing uses
    totals: UsageTotals   # for the selected period
    by_day: list[UsageDay]
    by_pair: list[UsagePair]
    by_key: list[UsageByKey]   

class QuotaOut(BaseModel):
    plan: str
    plan_name: str
    period: str
    used_minutes: float
    included_minutes: float | None
    limit_minutes: float | None
    allowed: bool
    reason: str | None
    trial_ends_at: datetime | None


class PlanOut(BaseModel):
    id: str
    name: str
    price_inr: int
    included_minutes: float


class SubscribeIn(BaseModel):
    plan: Literal["starter", "growth"]  # anything else is rejected with 422


class SubscribeOut(BaseModel):
    subscription_id: str
    key_id: str  # the public Key ID; checkout needs it. Never the secret.
    plan_name: str
    price_inr: int


class VerifyIn(BaseModel):
    razorpay_payment_id: str
    razorpay_subscription_id: str
    razorpay_signature: str
         