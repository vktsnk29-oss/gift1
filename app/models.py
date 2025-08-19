from __future__ import annotations
from sqlalchemy import BigInteger, String, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class User(Base):
    __tablename__ = "users"
    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[str | None] = mapped_column(String(255))
    first_name: Mapped[str | None] = mapped_column(String(255))
    last_name: Mapped[str | None] = mapped_column(String(255))
    referrer_id: Mapped[int | None] = mapped_column(BigInteger)
    stars_balance: Mapped[int] = mapped_column(BigInteger, default=0)
    created_at: Mapped[int] = mapped_column(BigInteger)

class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[str] = mapped_column(String(128), primary_key=True)  # telegram_payment_charge_id
    user_id: Mapped[int] = mapped_column(BigInteger, index=True, nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False)
    total_amount: Mapped[int] = mapped_column(BigInteger, nullable=False)
    created_at: Mapped[int] = mapped_column(BigInteger, nullable=False)

class Referral(Base):
    __tablename__ = "referrals"
    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    referrer_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    created_at: Mapped[int] = mapped_column(BigInteger, nullable=False)

class Purchase(Base):
    __tablename__ = "purchases"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True, nullable=False)
    gift_id: Mapped[str] = mapped_column(String(128), nullable=False)
    star_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[int] = mapped_column(BigInteger, nullable=False)

class AutobuySettings(Base):
    __tablename__ = "autobuy_settings"
    user_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    price_cap: Mapped[int] = mapped_column(BigInteger, default=0)
    max_per_drop: Mapped[int] = mapped_column(Integer, default=1)
    per_hour_limit: Mapped[int] = mapped_column(Integer, default=10)
    per_day_limit: Mapped[int] = mapped_column(Integer, default=50)

class SeenGift(Base):
    __tablename__ = "seen_gifts"
    gift_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    star_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    first_seen_at: Mapped[int] = mapped_column(BigInteger, nullable=False)

class BusinessSettings(Base):
    __tablename__ = "business_settings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_connection_id: Mapped[str | None] = mapped_column(String(128))
    auto_upgrade_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    max_upgrade_price_stars: Mapped[int] = mapped_column(BigInteger, default=0)
    keep_original_details: Mapped[bool] = mapped_column(Boolean, default=True)
    last_run_at: Mapped[int | None] = mapped_column(BigInteger)
