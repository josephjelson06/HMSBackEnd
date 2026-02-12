from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.modules.auth.dependencies import CurrentUser, get_current_user, require_permission
from app.modules.hotel.revenue.schemas import (
    RevenueBlockRangeRequest,
    RevenueBulkUpdateRequest,
    RevenueMatrixOut,
    RevenueMutationResponse,
)
from app.modules.hotel.revenue.service import RevenueService


router = APIRouter()


@router.get(
    "/matrix",
    response_model=RevenueMatrixOut,
    dependencies=[Depends(require_permission("hotel:rooms:read"))],
)
async def get_revenue_matrix(
    start_date: date,
    days: int = Query(14, ge=1, le=90),
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> RevenueMatrixOut:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")

    service = RevenueService(session)
    payload = await service.get_matrix(current_user.tenant_id, start_date, days)
    return RevenueMatrixOut.model_validate(payload)


@router.post(
    "/bulk-update",
    response_model=RevenueMutationResponse,
    dependencies=[Depends(require_permission("hotel:rooms:update"))],
)
async def bulk_update_revenue(
    payload: RevenueBulkUpdateRequest,
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> RevenueMutationResponse:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")

    service = RevenueService(session)
    try:
        result = await service.bulk_update(
            current_user.tenant_id,
            payload.room_type_ids,
            payload.date_from,
            payload.date_to,
            payload.rate_cents,
            payload.is_blocked,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return RevenueMutationResponse.model_validate(result)


@router.post(
    "/block-range",
    response_model=RevenueMutationResponse,
    dependencies=[Depends(require_permission("hotel:rooms:update"))],
)
async def block_revenue_range(
    payload: RevenueBlockRangeRequest,
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> RevenueMutationResponse:
    if current_user.tenant_id is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tenant context missing")

    service = RevenueService(session)
    try:
        result = await service.block_range(
            current_user.tenant_id,
            payload.room_type_id,
            payload.date_from,
            payload.date_to,
            payload.is_blocked,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return RevenueMutationResponse.model_validate(result)
