from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HotelCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    slug: str | None = Field(default=None, max_length=100)
    status: str = Field(default="active", max_length=50)
    subscription_tier: str | None = Field(default=None, max_length=50)
    owner_name: str | None = Field(default=None, max_length=255)
    email: str | None = Field(default=None, max_length=255)
    mobile: str | None = Field(default=None, max_length=50)
    address: str | None = None
    gstin: str | None = Field(default=None, max_length=20)


class HotelUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    slug: str | None = Field(default=None, max_length=100)
    status: str | None = Field(default=None, max_length=50)
    subscription_tier: str | None = Field(default=None, max_length=50)
    owner_name: str | None = Field(default=None, max_length=255)
    email: str | None = Field(default=None, max_length=255)
    mobile: str | None = Field(default=None, max_length=50)
    address: str | None = None
    gstin: str | None = Field(default=None, max_length=20)


class HotelOut(BaseModel):
    id: UUID
    name: str
    slug: str
    status: str
    subscription_tier: str | None = None
    owner_name: str | None = None
    email: str | None = None
    mobile: str | None = None
    address: str | None = None
    gstin: str | None = None
    plan_name: str | None = None
    kiosks_count: int = 0
    mrr_cents: int = 0
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class Pagination(BaseModel):
    page: int
    limit: int
    total: int


class HotelListResponse(BaseModel):
    items: list[HotelOut]
    pagination: Pagination
