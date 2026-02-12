from datetime import datetime, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.models.helpdesk_ticket import HelpdeskTicket
from app.models.user import User


class HotelHelpdeskService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(
        self,
        tenant_id: UUID,
        page: int,
        limit: int,
        search: str | None = None,
        status: str | None = None,
        priority: str | None = None,
    ) -> tuple[list[HelpdeskTicket], int]:
        page = max(page, 1)
        limit = max(min(limit, 100), 1)

        total_stmt = select(func.count()).select_from(HelpdeskTicket).where(HelpdeskTicket.tenant_id == tenant_id)
        stmt = select(HelpdeskTicket).where(HelpdeskTicket.tenant_id == tenant_id)

        if search:
            like = f"%{search.strip()}%"
            search_filter = or_(
                HelpdeskTicket.subject.ilike(like),
                HelpdeskTicket.description.ilike(like),
                HelpdeskTicket.requester_name.ilike(like),
                HelpdeskTicket.requester_email.ilike(like),
            )
            total_stmt = total_stmt.where(search_filter)
            stmt = stmt.where(search_filter)

        if status:
            total_stmt = total_stmt.where(HelpdeskTicket.status == status)
            stmt = stmt.where(HelpdeskTicket.status == status)

        if priority:
            total_stmt = total_stmt.where(HelpdeskTicket.priority == priority)
            stmt = stmt.where(HelpdeskTicket.priority == priority)

        total = await self.session.scalar(total_stmt)
        result = await self.session.execute(
            stmt
            .order_by(HelpdeskTicket.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        return result.scalars().all(), int(total or 0)

    async def get(self, tenant_id: UUID, ticket_id: UUID) -> HelpdeskTicket | None:
        stmt = select(HelpdeskTicket).where(
            HelpdeskTicket.id == ticket_id,
            HelpdeskTicket.tenant_id == tenant_id,
        )
        return await self.session.scalar(stmt)

    async def create(self, tenant_id: UUID, payload) -> HelpdeskTicket:
        ticket = HelpdeskTicket(
            tenant_id=tenant_id,
            requester_name=payload.requester_name,
            requester_email=payload.requester_email,
            subject=payload.subject,
            description=payload.description,
            status="open",
            priority=payload.priority,
        )
        self.session.add(ticket)
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    async def update(self, tenant_id: UUID, ticket: HelpdeskTicket, payload) -> HelpdeskTicket:
        if payload.subject is not None:
            ticket.subject = payload.subject
        if payload.description is not None:
            ticket.description = payload.description
        if payload.priority is not None:
            ticket.priority = payload.priority
        if payload.assigned_to is not None:
            if payload.assigned_to:
                assignee = await self.session.get(User, payload.assigned_to)
                if not assignee or assignee.tenant_id != tenant_id:
                    raise ValueError("Assigned user not found")
            ticket.assigned_to = payload.assigned_to
        if payload.status is not None:
            ticket.status = payload.status
            if payload.status.lower() == "closed" and ticket.closed_at is None:
                ticket.closed_at = datetime.now(timezone.utc)
        if payload.closed_at is not None:
            ticket.closed_at = payload.closed_at

        self.session.add(ticket)
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    async def delete(self, ticket: HelpdeskTicket) -> None:
        await self.session.delete(ticket)
        await self.session.commit()
