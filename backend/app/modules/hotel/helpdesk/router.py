from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.database import get_session
from app.modules.auth.dependencies import CurrentUser, get_current_user, require_permission
from app.modules.hotel.helpdesk.schemas import (
    HelpdeskCreate,
    HelpdeskListResponse,
    HelpdeskOut,
    HelpdeskUpdate,
    Pagination,
)
from app.modules.hotel.helpdesk.service import HotelHelpdeskService


router = APIRouter()


@router.get(
    "/",
    response_model=HelpdeskListResponse,
    dependencies=[Depends(require_permission("hotel:support:read"))],
)
async def list_tickets(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = Query(None),
    status_filter: str | None = Query(None, alias="status"),
    priority: str | None = Query(None),
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> HelpdeskListResponse:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")
    service = HotelHelpdeskService(session)
    items, total = await service.list(
        current_user.tenant_id,
        page,
        limit,
        search=search,
        status=status_filter,
        priority=priority,
    )
    return HelpdeskListResponse(
        items=[HelpdeskOut.model_validate(ticket) for ticket in items],
        pagination=Pagination(page=page, limit=limit, total=total),
    )


@router.get(
    "/{ticket_id}",
    response_model=HelpdeskOut,
    dependencies=[Depends(require_permission("hotel:support:read"))],
)
async def get_ticket(
    ticket_id: str,
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> HelpdeskOut:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")
    service = HotelHelpdeskService(session)
    try:
        ticket_uuid = UUID(ticket_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ticket id") from exc

    ticket = await service.get(current_user.tenant_id, ticket_uuid)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return HelpdeskOut.model_validate(ticket)


@router.post(
    "/",
    response_model=HelpdeskOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permission("hotel:support:create"))],
)
async def create_ticket(
    payload: HelpdeskCreate,
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> HelpdeskOut:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")
    service = HotelHelpdeskService(session)
    ticket = await service.create(current_user.tenant_id, payload)
    return HelpdeskOut.model_validate(ticket)


@router.put(
    "/{ticket_id}",
    response_model=HelpdeskOut,
    dependencies=[Depends(require_permission("hotel:support:create"))],
)
async def update_ticket(
    ticket_id: str,
    payload: HelpdeskUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> HelpdeskOut:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")
    service = HotelHelpdeskService(session)
    try:
        ticket_uuid = UUID(ticket_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ticket id") from exc

    ticket = await service.get(current_user.tenant_id, ticket_uuid)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")

    try:
        updated = await service.update(current_user.tenant_id, ticket, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return HelpdeskOut.model_validate(updated)


@router.delete(
    "/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permission("hotel:support:create"))],
)
async def delete_ticket(
    ticket_id: str,
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")
    service = HotelHelpdeskService(session)
    try:
        ticket_uuid = UUID(ticket_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ticket id") from exc

    ticket = await service.get(current_user.tenant_id, ticket_uuid)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")

    await service.delete(ticket)
    return None
