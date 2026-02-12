import secrets

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_token
from app.models.kiosk import Kiosk
from app.models.tenant import Tenant


class KioskService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(
        self,
        page: int,
        limit: int,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[tuple[Kiosk, str | None]], int]:
        page = max(page, 1)
        limit = max(min(limit, 100), 1)

        total_stmt = select(func.count()).select_from(Kiosk).join(Tenant, Tenant.id == Kiosk.tenant_id)
        stmt = (
            select(Kiosk, Tenant.name)
            .join(Tenant, Tenant.id == Kiosk.tenant_id)
            .order_by(Kiosk.created_at.desc())
        )

        if search:
            like = f"%{search.strip()}%"
            search_filter = or_(
                Kiosk.name.ilike(like),
                Kiosk.location.ilike(like),
                Kiosk.device_id.ilike(like),
                Tenant.name.ilike(like),
            )
            total_stmt = total_stmt.where(search_filter)
            stmt = stmt.where(search_filter)

        if status:
            total_stmt = total_stmt.where(Kiosk.status == status)
            stmt = stmt.where(Kiosk.status == status)

        total = await self.session.scalar(total_stmt)
        result = await self.session.execute(
            stmt.offset((page - 1) * limit).limit(limit)
        )
        return result.all(), int(total or 0)

    async def get(self, kiosk_id) -> Kiosk | None:
        return await self.session.get(Kiosk, kiosk_id)

    async def create(self, payload) -> tuple[Kiosk, str]:
        tenant = await self.session.get(Tenant, payload.tenant_id)
        if not tenant:
            raise ValueError("Tenant not found")

        if payload.device_id:
            existing = await self.session.scalar(
                select(Kiosk).where(Kiosk.device_id == payload.device_id)
            )
            if existing:
                raise ValueError("Device ID already exists")

        token = secrets.token_urlsafe(32)
        token_hash = hash_token(token)
        token_last4 = token[-4:] if len(token) >= 4 else token

        kiosk = Kiosk(
            tenant_id=tenant.id,
            name=payload.name,
            location=payload.location,
            status=payload.status,
            device_id=payload.device_id,
            signal=payload.signal,
            battery=payload.battery,
            paper=payload.paper,
            firmware=payload.firmware,
            update_available=payload.update_available,
            token_hash=token_hash,
            token_last4=token_last4,
        )
        self.session.add(kiosk)
        await self.session.commit()
        await self.session.refresh(kiosk)
        return kiosk, token

    async def update(self, kiosk: Kiosk, payload) -> tuple[Kiosk, str | None]:
        if payload.name is not None:
            kiosk.name = payload.name
        if payload.location is not None:
            kiosk.location = payload.location
        if payload.status is not None:
            kiosk.status = payload.status
        if payload.signal is not None:
            kiosk.signal = payload.signal
        if payload.battery is not None:
            kiosk.battery = payload.battery
        if payload.paper is not None:
            kiosk.paper = payload.paper
        if payload.firmware is not None:
            kiosk.firmware = payload.firmware
        if payload.update_available is not None:
            kiosk.update_available = payload.update_available
        if payload.device_id is not None:
            if payload.device_id:
                existing = await self.session.scalar(
                    select(Kiosk).where(Kiosk.device_id == payload.device_id, Kiosk.id != kiosk.id)
                )
                if existing:
                    raise ValueError("Device ID already exists")
            kiosk.device_id = payload.device_id

        issued_token = None
        if payload.rotate_token:
            token = secrets.token_urlsafe(32)
            kiosk.token_hash = hash_token(token)
            kiosk.token_last4 = token[-4:] if len(token) >= 4 else token
            issued_token = token

        self.session.add(kiosk)
        await self.session.commit()
        await self.session.refresh(kiosk)
        return kiosk, issued_token

    async def delete(self, kiosk: Kiosk) -> None:
        await self.session.delete(kiosk)
        await self.session.commit()
