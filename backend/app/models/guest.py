import datetime
import uuid

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Guest(Base, TimestampMixin):
    __tablename__ = "guests"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), index=True)
    phone: Mapped[str | None] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")
    check_in_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    check_out_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    notes: Mapped[str | None] = mapped_column(Text)
    booking_id: Mapped[str | None] = mapped_column(String(100))
    room_number: Mapped[str | None] = mapped_column(String(20))
    room_type: Mapped[str | None] = mapped_column(String(50))
    nationality: Mapped[str | None] = mapped_column(String(100))
    passport_number: Mapped[str | None] = mapped_column(String(50))
    dob: Mapped[datetime.date | None] = mapped_column(Date)
    address: Mapped[str | None] = mapped_column(Text)
    balance: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    room_rate: Mapped[int | None] = mapped_column(Integer)
    total_charges: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_paid: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    payment_method_last4: Mapped[str | None] = mapped_column(String(4))
    source: Mapped[str | None] = mapped_column(String(50))
    loyalty_tier: Mapped[str | None] = mapped_column(String(50))
    marketing_opt_in: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    actual_check_in: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    actual_check_out: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    created_by_name: Mapped[str | None] = mapped_column(String(255))
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
