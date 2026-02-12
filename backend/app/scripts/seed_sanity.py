import asyncio
from typing import Any

from sqlalchemy import func, select

from app.core.database import AsyncSessionLocal
from app.models.audit import AuditLog
from app.models.guest import Guest
from app.models.incident import Incident
from app.models.invoice import Invoice
from app.models.kiosk import Kiosk
from app.models.plan import Plan
from app.models.room import Room
from app.models.subscription import Subscription
from app.models.tenant import Tenant
from app.models.user import User


async def _count_by_tenant(session, tenant_id) -> dict[str, int]:
    async def count_for(model) -> int:
        stmt = select(func.count()).select_from(model).where(model.tenant_id == tenant_id)
        return int(await session.scalar(stmt) or 0)

    return {
        "users": await count_for(User),
        "guests": await count_for(Guest),
        "rooms": await count_for(Room),
        "incidents": await count_for(Incident),
        "kiosks": await count_for(Kiosk),
        "subscriptions": await count_for(Subscription),
        "invoices": await count_for(Invoice),
        "audit_logs": await count_for(AuditLog),
    }


async def _duplicate_count(session, model, column) -> int:
    subquery = (
        select(column)
        .group_by(column)
        .having(func.count() > 1)
        .subquery()
    )
    stmt = select(func.count()).select_from(subquery)
    return int(await session.scalar(stmt) or 0)


async def main() -> None:
    async with AsyncSessionLocal() as session:
        hotel_rows = await session.execute(
            select(Tenant).where(Tenant.slug.in_(["hotel-a", "hotel-b", "hotel-c", "hotel-d", "hotel-e"]))
        )
        hotels = hotel_rows.scalars().all()

        print("=== Seed Sanity Report ===")
        for hotel in hotels:
            counts = await _count_by_tenant(session, hotel.id)
            print(
                f"{hotel.name} ({hotel.slug}) -> "
                f"users={counts['users']}, guests={counts['guests']}, rooms={counts['rooms']}, "
                f"incidents={counts['incidents']}, kiosks={counts['kiosks']}, "
                f"subscriptions={counts['subscriptions']}, invoices={counts['invoices']}, "
                f"audit_logs={counts['audit_logs']}"
            )

        uniqueness: list[tuple[str, int]] = [
            ("users.email", await _duplicate_count(session, User, User.email)),
            ("tenants.slug", await _duplicate_count(session, Tenant, Tenant.slug)),
            ("plans.code", await _duplicate_count(session, Plan, Plan.code)),
            ("invoices.invoice_number", await _duplicate_count(session, Invoice, Invoice.invoice_number)),
            ("kiosks.device_id", await _duplicate_count(session, Kiosk, Kiosk.device_id)),
        ]

        print("")
        print("=== Uniqueness Violations ===")
        for key, value in uniqueness:
            print(f"{key}: {value}")


if __name__ == "__main__":
    asyncio.run(main())
