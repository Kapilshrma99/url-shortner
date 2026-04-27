from datetime import datetime

from sqlalchemy import BIGINT, BOOLEAN, SMALLINT, TEXT, TIMESTAMP, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.shared.base import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        Index("idx_users_email_active", "email", "is_active"),
    )

    id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(TEXT, nullable=False)
    plan: Mapped[str] = mapped_column(String(50), default="free", nullable=False)
    is_active: Mapped[bool] = mapped_column(BOOLEAN, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now())


class ShortURL(Base):
    __tablename__ = "urls"
    __table_args__ = (
        Index("idx_urls_user_created", "user_id", "created_at"),
        Index("idx_urls_user_active", "user_id", "is_active"),
        Index("idx_urls_expiration", "expires_at"),
        Index("idx_urls_lookup_covering", "short_code", "is_active", "is_flagged", "expires_at"),
    )

    id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(BIGINT, ForeignKey("users.id"), nullable=True)
    short_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    original_url: Mapped[str] = mapped_column(TEXT, nullable=False)
    normalized_url: Mapped[str] = mapped_column(TEXT, nullable=False)
    title: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    custom_alias: Mapped[bool] = mapped_column(BOOLEAN, default=False, nullable=False)
    redirect_type: Mapped[int] = mapped_column(SMALLINT, default=302, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(BOOLEAN, default=True, nullable=False)
    is_flagged: Mapped[bool] = mapped_column(BOOLEAN, default=False, nullable=False)
    click_count: Mapped[int] = mapped_column(BIGINT, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


class AnalyticsEvent(Base):
    __tablename__ = "url_analytics_events"
    __table_args__ = (
        Index("idx_analytics_short_code_event_time", "short_code", "event_time"),
        Index("idx_analytics_country_event_time", "country_code", "event_time"),
        Index("idx_analytics_device_event_time", "device_type", "event_time"),
    )

    id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    url_id: Mapped[int] = mapped_column(BIGINT, ForeignKey("urls.id"), nullable=False, index=True)
    short_code: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    ip_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    country_code: Mapped[str | None] = mapped_column(String(8), nullable=True)
    region: Mapped[str | None] = mapped_column(String(128), nullable=True)
    city: Mapped[str | None] = mapped_column(String(128), nullable=True)
    referer: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    user_agent: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    device_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    os_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    browser_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    bot_detected: Mapped[bool] = mapped_column(BOOLEAN, default=False, nullable=False)
    event_time: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), server_default=func.now(), index=True)
