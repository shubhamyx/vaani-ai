import uuid
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Organization(Base):
    """A customer company, e.g. a delivery startup using our API."""
    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120))
    plan: Mapped[str] = mapped_column(String(30), default="trial")  # trial | starter | growth | enterprise
    trial_ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    users: Mapped[list["User"]] = relationship(back_populates="org")
    api_keys: Mapped[list["ApiKey"]] = relationship(back_populates="org")


class User(Base):
    """A person who logs into the dashboard. Belongs to one organization."""
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))  # never the real password
    role: Mapped[str] = mapped_column(String(20), default="owner")  # owner | member
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    org: Mapped[Organization] = relationship(back_populates="users")


class ApiKey(Base):
    """
    A secret key a company's servers use to call our API.
    We store only a hash. `prefix` (e.g. "vk_live_ab12") is shown in the
    dashboard so people can tell their keys apart.
    """
    __tablename__ = "api_keys"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(60))
    prefix: Mapped[str] = mapped_column(String(20), index=True)
    key_hash: Mapped[str] = mapped_column(String(64), unique=True)  # sha256 hex
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    org: Mapped[Organization] = relationship(back_populates="api_keys")


class UsageEvent(Base):
    """One delivered translation. Billing = sum of audio_seconds per month."""
    __tablename__ = "usage_events"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)  # auto-increment; this table gets big
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    api_key_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("api_keys.id", ondelete="SET NULL"))
    audio_seconds: Mapped[float] = mapped_column(Float)         # translated speech delivered (billable)
    chars_translated: Mapped[int] = mapped_column(Integer, default=0)
    chars_spoken: Mapped[int] = mapped_column(Integer, default=0)
    source_lang: Mapped[str] = mapped_column(String(10))       # e.g. "kn-IN"
    target_lang: Mapped[str] = mapped_column(String(10))       # e.g. "hi-IN"
    latency_ms: Mapped[int] = mapped_column(Integer)           # STT + translate + TTS
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

class Subscription(Base):
    """A Razorpay subscription. Its status (kept current by webhooks) decides org.plan."""
    __tablename__ = "subscriptions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    razorpay_subscription_id: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    plan: Mapped[str] = mapped_column(String(30))  # "starter" | "growth"
    status: Mapped[str] = mapped_column(String(20), default="created")  # created|active|halted|cancelled|completed
    current_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # end of the paid period
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())   
    
class RefreshToken(Base):
    """One row per login session. We store only a hash, never the token itself."""
    __tablename__ = "refresh_tokens"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    # Every token issued from one login shares a family. If a used token comes back,
    # we revoke the whole family: that login chain is compromised.
    family_id: Mapped[uuid.UUID] = mapped_column(index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
