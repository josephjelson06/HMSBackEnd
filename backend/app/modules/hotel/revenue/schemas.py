from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class RevenueRoomTypeOut(BaseModel):
    id: UUID
    name: str
    rack_rate_cents: int


class RevenueCellOut(BaseModel):
    room_type_id: UUID
    room_type: str
    date: date
    rate_cents: int
    is_blocked: bool


class RevenueMatrixOut(BaseModel):
    start_date: date
    days: int
    room_types: list[RevenueRoomTypeOut]
    cells: list[RevenueCellOut]


class RevenueBulkUpdateRequest(BaseModel):
    room_type_ids: list[UUID] = Field(default_factory=list, min_length=1)
    date_from: date
    date_to: date
    rate_cents: int | None = Field(default=None, ge=0)
    is_blocked: bool | None = None


class RevenueBlockRangeRequest(BaseModel):
    room_type_id: UUID
    date_from: date
    date_to: date
    is_blocked: bool


class RevenueMutationResponse(BaseModel):
    success: bool = True
    updated_at: datetime
