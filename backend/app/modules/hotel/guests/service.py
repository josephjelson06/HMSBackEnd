from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.models.guest import Guest


class GuestService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(
        self,
        tenant_id: UUID,
        page: int,
        limit: int,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Guest], int]:
        page = max(page, 1)
        limit = max(min(limit, 100), 1)

        total_stmt = select(func.count()).select_from(Guest).where(Guest.tenant_id == tenant_id)
        stmt = select(Guest).where(Guest.tenant_id == tenant_id)

        if search:
            like = f"%{search.strip()}%"
            search_filter = or_(
                Guest.first_name.ilike(like),
                Guest.last_name.ilike(like),
                Guest.email.ilike(like),
                Guest.booking_id.ilike(like),
                Guest.room_number.ilike(like),
                Guest.passport_number.ilike(like),
            )
            total_stmt = total_stmt.where(search_filter)
            stmt = stmt.where(search_filter)

        if status:
            total_stmt = total_stmt.where(Guest.status == status)
            stmt = stmt.where(Guest.status == status)

        total = await self.session.scalar(total_stmt)
        stmt = stmt.order_by(Guest.created_at.desc()).offset((page - 1) * limit).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all(), int(total or 0)

    async def get(self, tenant_id: UUID, guest_id: UUID) -> Guest | None:
        stmt = select(Guest).where(Guest.id == guest_id, Guest.tenant_id == tenant_id)
        return await self.session.scalar(stmt)

    async def create(self, tenant_id: UUID, payload) -> Guest:
        if payload.email:
            existing = await self.session.scalar(
                select(Guest).where(Guest.tenant_id == tenant_id, Guest.email == payload.email)
            )
            if existing:
                raise ValueError("Guest email already exists")

        guest = Guest(
            tenant_id=tenant_id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            phone=payload.phone,
            status=payload.status,
            check_in_at=payload.check_in_at,
            check_out_at=payload.check_out_at,
            notes=payload.notes,
            booking_id=payload.booking_id,
            room_number=payload.room_number,
            room_type=payload.room_type,
            nationality=payload.nationality,
            passport_number=payload.passport_number,
            dob=payload.dob,
            address=payload.address,
            balance=payload.balance,
            room_rate=payload.room_rate,
            total_charges=payload.total_charges,
            total_paid=payload.total_paid,
            payment_method_last4=payload.payment_method_last4,
            source=payload.source,
            loyalty_tier=payload.loyalty_tier,
            marketing_opt_in=payload.marketing_opt_in,
            actual_check_in=payload.actual_check_in,
            actual_check_out=payload.actual_check_out,
            created_by_name=payload.created_by_name,
            currency=(payload.currency or "USD").upper(),
        )
        self.session.add(guest)
        await self.session.commit()
        await self.session.refresh(guest)
        return guest

    async def update(self, guest: Guest, payload) -> Guest:
        if payload.first_name is not None:
            guest.first_name = payload.first_name
        if payload.last_name is not None:
            guest.last_name = payload.last_name
        if payload.email is not None:
            if payload.email:
                existing = await self.session.scalar(
                    select(Guest).where(
                        Guest.tenant_id == guest.tenant_id,
                        Guest.email == payload.email,
                        Guest.id != guest.id,
                    )
                )
                if existing:
                    raise ValueError("Guest email already exists")
            guest.email = payload.email
        if payload.phone is not None:
            guest.phone = payload.phone
        if payload.status is not None:
            guest.status = payload.status
        if payload.check_in_at is not None:
            guest.check_in_at = payload.check_in_at
        if payload.check_out_at is not None:
            guest.check_out_at = payload.check_out_at
        if payload.notes is not None:
            guest.notes = payload.notes
        if payload.booking_id is not None:
            guest.booking_id = payload.booking_id
        if payload.room_number is not None:
            guest.room_number = payload.room_number
        if payload.room_type is not None:
            guest.room_type = payload.room_type
        if payload.nationality is not None:
            guest.nationality = payload.nationality
        if payload.passport_number is not None:
            guest.passport_number = payload.passport_number
        if payload.dob is not None:
            guest.dob = payload.dob
        if payload.address is not None:
            guest.address = payload.address
        if payload.balance is not None:
            guest.balance = payload.balance
        if payload.room_rate is not None:
            guest.room_rate = payload.room_rate
        if payload.total_charges is not None:
            guest.total_charges = payload.total_charges
        if payload.total_paid is not None:
            guest.total_paid = payload.total_paid
        if payload.payment_method_last4 is not None:
            guest.payment_method_last4 = payload.payment_method_last4
        if payload.source is not None:
            guest.source = payload.source
        if payload.loyalty_tier is not None:
            guest.loyalty_tier = payload.loyalty_tier
        if payload.marketing_opt_in is not None:
            guest.marketing_opt_in = payload.marketing_opt_in
        if payload.actual_check_in is not None:
            guest.actual_check_in = payload.actual_check_in
        if payload.actual_check_out is not None:
            guest.actual_check_out = payload.actual_check_out
        if payload.created_by_name is not None:
            guest.created_by_name = payload.created_by_name
        if payload.currency is not None:
            guest.currency = payload.currency.upper()

        self.session.add(guest)
        await self.session.commit()
        await self.session.refresh(guest)
        return guest

    async def delete(self, guest: Guest) -> None:
        await self.session.delete(guest)
        await self.session.commit()
