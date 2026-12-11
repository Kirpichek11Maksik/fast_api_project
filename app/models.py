from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import NUMERIC, CheckConstraint, JSON, Column, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass



class Devices(Base):
    __tablename__ = "Devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    device_type: Mapped[str]
    brand: Mapped[str]
    ip = Column(String(15), unique=True, nullable=False)
    model: Mapped[str] = mapped_column(unique=True)
    capacity_device: Mapped[dict] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="На складе",
        server_default="На складе",
    )
    supply_id: Mapped[int] = mapped_column(ForeignKey("supplies.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"), nullable=False)


class Supply(Base):
    __tablename__ = "supplies"

    id: Mapped[int] = mapped_column(primary_key=True)
    quantity: Mapped[int]
    device_type: Mapped[str]
    brand: Mapped[str]
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    supplier: Mapped[str]
    data_supply: Mapped[datetime] = mapped_column(server_default=func.now())
    status_payment: Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="Не оплачен",
        server_default="Не оплачен",
    )


class UserProfile(Base):
    __tablename__ = "UserProfile"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(nullable=False, unique=True)
    password: Mapped[str] = mapped_column(nullable=True)
    email: Mapped[str] = mapped_column(nullable=False, unique=True)
    yandex_access_token: Mapped[str] = mapped_column(nullable=True, unique=True)


class SupplyIssue(Base):
    __tablename__ = "supply_issues"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_supply_issues_quantity_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    supply_id: Mapped[int] = mapped_column(ForeignKey("supplies.id"), index=True)
    quantity: Mapped[int]
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    fullname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    issued_by: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"))
    issued_at: Mapped[datetime] = mapped_column(server_default=func.now())


class DeviceIssue(Base):
    __tablename__ = "device_issues"
    __table_args__ = (
        UniqueConstraint("device_id", name="uq_device_issues_device_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("Devices.id"), nullable=False)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    fullname: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    issued_by: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"), nullable=False)
    issued_at: Mapped[datetime] = mapped_column(server_default=func.now())


class IssueLocationHistory(Base):
    __tablename__ = "issue_location_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    device_issue_id: Mapped[int | None] = mapped_column(
        ForeignKey("device_issues.id", ondelete="CASCADE"),
        nullable=True,
    )
    supply_issue_id: Mapped[int | None] = mapped_column(
        ForeignKey("supply_issues.id", ondelete="CASCADE"),
        nullable=True,
    )
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    changed_by_id: Mapped[int] = mapped_column(ForeignKey("UserProfile.id"))
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())


class StorageBalance(Base):
    __tablename__ = "storage_balance"

    id: Mapped[int] = mapped_column(primary_key=True)
    balance: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        nullable=False,
        default=Decimal("0"),
    )


class StorageBalanceHistory(Base):
    __tablename__ = "storage_balance_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    supply_id: Mapped[int] = mapped_column(
        ForeignKey("supplies.id"),
        nullable=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("UserProfile.id"),
        nullable=False,
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    balance_before: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    balance_after: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
