from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID


class GuestCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    status: str = Field(default="active", max_length=30)
    check_in_at: datetime | None = None
    check_out_at: datetime | None = None
    notes: str | None = None
    booking_id: str | None = Field(default=None, max_length=100)
    room_number: str | None = Field(default=None, max_length=20)
    room_type: str | None = Field(default=None, max_length=50)
    nationality: str | None = Field(default=None, max_length=100)
    passport_number: str | None = Field(default=None, max_length=50)
    dob: date | None = None
    address: str | None = None
    balance: int = 0
    room_rate: int | None = None
    total_charges: int = 0
    total_paid: int = 0
    payment_method_last4: str | None = Field(default=None, max_length=4)
    source: str | None = Field(default=None, max_length=50)
    loyalty_tier: str | None = Field(default=None, max_length=50)
    marketing_opt_in: bool = False
    actual_check_in: datetime | None = None
    actual_check_out: datetime | None = None
    created_by_name: str | None = Field(default=None, max_length=255)
    currency: str = Field(default="USD", min_length=3, max_length=3)


class GuestUpdate(BaseModel):
    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    status: str | None = Field(default=None, max_length=30)
    check_in_at: datetime | None = None
    check_out_at: datetime | None = None
    notes: str | None = None
    booking_id: str | None = Field(default=None, max_length=100)
    room_number: str | None = Field(default=None, max_length=20)
    room_type: str | None = Field(default=None, max_length=50)
    nationality: str | None = Field(default=None, max_length=100)
    passport_number: str | None = Field(default=None, max_length=50)
    dob: date | None = None
    address: str | None = None
    balance: int | None = None
    room_rate: int | None = None
    total_charges: int | None = None
    total_paid: int | None = None
    payment_method_last4: str | None = Field(default=None, max_length=4)
    source: str | None = Field(default=None, max_length=50)
    loyalty_tier: str | None = Field(default=None, max_length=50)
    marketing_opt_in: bool | None = None
    actual_check_in: datetime | None = None
    actual_check_out: datetime | None = None
    created_by_name: str | None = Field(default=None, max_length=255)
    currency: str | None = Field(default=None, min_length=3, max_length=3)


class GuestOut(BaseModel):
    id: UUID
    tenant_id: UUID
    first_name: str
    last_name: str
    email: str | None = None
    phone: str | None = None
    status: str
    check_in_at: datetime | None = None
    check_out_at: datetime | None = None
    notes: str | None = None
    booking_id: str | None = None
    room_number: str | None = None
    room_type: str | None = None
    nationality: str | None = None
    passport_number: str | None = None
    dob: date | None = None
    address: str | None = None
    balance: int = 0
    room_rate: int | None = None
    total_charges: int = 0
    total_paid: int = 0
    payment_method_last4: str | None = None
    source: str | None = None
    loyalty_tier: str | None = None
    marketing_opt_in: bool = False
    actual_check_in: datetime | None = None
    actual_check_out: datetime | None = None
    created_by_name: str | None = None
    currency: str = "USD"
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class Pagination(BaseModel):
    page: int
    limit: int
    total: int


class GuestListResponse(BaseModel):
    items: list[GuestOut]
    pagination: Pagination
