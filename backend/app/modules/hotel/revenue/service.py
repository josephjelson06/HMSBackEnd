from datetime import date, datetime, timezone, timedelta
from uuid import UUID

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.revenue_rate import RevenueRate
from app.models.room import Room


def _iterate_dates(start: date, end: date) -> list[date]:
    if end < start:
        raise ValueError("date_to must be greater than or equal to date_from")
    days = (end - start).days + 1
    return [start + timedelta(days=offset) for offset in range(days)]


class RevenueService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def _load_room_types(self, tenant_id: UUID) -> dict[str, dict[str, int | UUID]]:
        result = await self.session.execute(
            select(Room.id, Room.room_type, Room.rate_cents)
            .where(Room.tenant_id == tenant_id)
        )
        room_types: dict[str, dict[str, int | UUID]] = {}
        for room_id, room_type, rate_cents in result.all():
            if not room_type:
                continue
            existing = room_types.get(room_type)
            rack_rate = int(rate_cents or 0)
            if existing is None:
                room_types[room_type] = {
                    "id": room_id,
                    "rack_rate_cents": rack_rate,
                }
            else:
                existing["rack_rate_cents"] = max(int(existing["rack_rate_cents"]), rack_rate)
        return room_types

    async def get_matrix(self, tenant_id: UUID, start_date: date, days: int) -> dict:
        days = max(1, min(days, 90))
        end_date = start_date + timedelta(days=days - 1)

        room_types = await self._load_room_types(tenant_id)
        if not room_types:
            return {
                "start_date": start_date,
                "days": days,
                "room_types": [],
                "cells": [],
            }

        dates = _iterate_dates(start_date, end_date)
        type_names = list(room_types.keys())

        rates_result = await self.session.execute(
            select(RevenueRate)
            .where(
                RevenueRate.tenant_id == tenant_id,
                RevenueRate.room_type.in_(type_names),
                RevenueRate.date >= start_date,
                RevenueRate.date <= end_date,
            )
        )
        rate_map = {
            (row.room_type, row.date): row
            for row in rates_result.scalars().all()
        }

        room_type_list = [
            {
                "id": data["id"],
                "name": room_type,
                "rack_rate_cents": int(data["rack_rate_cents"]),
            }
            for room_type, data in room_types.items()
        ]

        cells: list[dict] = []
        for room_type, meta in room_types.items():
            default_rate = int(meta["rack_rate_cents"])
            for matrix_date in dates:
                row = rate_map.get((room_type, matrix_date))
                if row:
                    rate_cents = row.rate_cents
                    is_blocked = row.is_blocked
                else:
                    rate_cents = default_rate
                    is_blocked = False
                cells.append(
                    {
                        "room_type_id": meta["id"],
                        "room_type": room_type,
                        "date": matrix_date,
                        "rate_cents": int(rate_cents),
                        "is_blocked": bool(is_blocked),
                    }
                )

        return {
            "start_date": start_date,
            "days": days,
            "room_types": room_type_list,
            "cells": cells,
        }

    async def bulk_update(
        self,
        tenant_id: UUID,
        room_type_ids: list[UUID],
        date_from: date,
        date_to: date,
        rate_cents: int | None,
        is_blocked: bool | None,
    ) -> dict:
        dates = _iterate_dates(date_from, date_to)
        room_rows = await self.session.execute(
            select(Room.id, Room.room_type, Room.rate_cents)
            .where(Room.tenant_id == tenant_id, Room.id.in_(room_type_ids))
        )
        rows = room_rows.all()
        if len(rows) != len(set(room_type_ids)):
            raise ValueError("One or more room_type_ids are invalid")

        room_type_meta: dict[str, int] = {}
        for _, room_type, rack_rate in rows:
            if room_type:
                room_type_meta[room_type] = max(room_type_meta.get(room_type, 0), int(rack_rate or 0))

        type_names = list(room_type_meta.keys())
        existing_result = await self.session.execute(
            select(RevenueRate)
            .where(
                RevenueRate.tenant_id == tenant_id,
                RevenueRate.room_type.in_(type_names),
                RevenueRate.date >= date_from,
                RevenueRate.date <= date_to,
            )
        )
        existing_map = {
            (row.room_type, row.date): row
            for row in existing_result.scalars().all()
        }

        for room_type, rack_rate in room_type_meta.items():
            for target_date in dates:
                key = (room_type, target_date)
                row = existing_map.get(key)
                if row is None:
                    row = RevenueRate(
                        tenant_id=tenant_id,
                        room_type=room_type,
                        date=target_date,
                        rate_cents=rate_cents if rate_cents is not None else rack_rate,
                        is_blocked=is_blocked if is_blocked is not None else False,
                    )
                    self.session.add(row)
                else:
                    if rate_cents is not None:
                        row.rate_cents = rate_cents
                    if is_blocked is not None:
                        row.is_blocked = is_blocked
                    self.session.add(row)

        await self.session.commit()
        return {"success": True, "updated_at": datetime.now(timezone.utc)}

    async def block_range(
        self,
        tenant_id: UUID,
        room_type_id: UUID,
        date_from: date,
        date_to: date,
        is_blocked: bool,
    ) -> dict:
        dates = _iterate_dates(date_from, date_to)
        room_row = await self.session.execute(
            select(Room.room_type, Room.rate_cents)
            .where(Room.tenant_id == tenant_id, Room.id == room_type_id)
            .limit(1)
        )
        room_type_data = room_row.first()
        if not room_type_data:
            raise ValueError("room_type_id is invalid")

        room_type, rack_rate = room_type_data
        if not room_type:
            raise ValueError("room_type_id has no room type")

        existing_result = await self.session.execute(
            select(RevenueRate)
            .where(
                RevenueRate.tenant_id == tenant_id,
                RevenueRate.room_type == room_type,
                RevenueRate.date >= date_from,
                RevenueRate.date <= date_to,
            )
        )
        existing_map = {row.date: row for row in existing_result.scalars().all()}

        for target_date in dates:
            row = existing_map.get(target_date)
            if row is None:
                row = RevenueRate(
                    tenant_id=tenant_id,
                    room_type=room_type,
                    date=target_date,
                    rate_cents=int(rack_rate or 0),
                    is_blocked=is_blocked,
                )
            else:
                row.is_blocked = is_blocked
            self.session.add(row)

        await self.session.commit()
        return {"success": True, "updated_at": datetime.now(timezone.utc)}
