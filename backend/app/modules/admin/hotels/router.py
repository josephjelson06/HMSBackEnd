from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.database import get_session
from app.modules.admin.hotels.schemas import (
    HotelCreate,
    HotelListResponse,
    HotelOut,
    HotelUpdate,
    Pagination,
)
from app.modules.admin.hotels.service import HotelService
from app.modules.auth.dependencies import require_permission


router = APIRouter()


def build_out(
    tenant,
    plan_name: str | None = None,
    kiosks_count: int = 0,
    mrr_cents: int = 0,
) -> HotelOut:
    return HotelOut.model_validate(tenant).model_copy(
        update={
            "plan_name": plan_name,
            "kiosks_count": kiosks_count,
            "mrr_cents": mrr_cents,
        }
    )


@router.get(
    "/",
    response_model=HotelListResponse,
    dependencies=[Depends(require_permission("admin:hotels:read"))],
)
async def list_hotels(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: str | None = Query(None),
    status_filter: str | None = Query(None, alias="status"),
    session: AsyncSession = Depends(get_session),
) -> HotelListResponse:
    service = HotelService(session)
    items, total = await service.list_hotels(page, limit, search=search, status=status_filter)
    return HotelListResponse(
        items=[build_out(item, plan_name, kiosks_count, mrr_cents) for item, plan_name, kiosks_count, mrr_cents in items],
        pagination=Pagination(page=page, limit=limit, total=total),
    )


@router.get(
    "/{tenant_id}",
    response_model=HotelOut,
    dependencies=[Depends(require_permission("admin:hotels:read"))],
)
async def get_hotel(
    tenant_id: str,
    session: AsyncSession = Depends(get_session),
) -> HotelOut:
    service = HotelService(session)
    try:
        tenant_uuid = UUID(tenant_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid hotel id"
        ) from exc

    tenant = await service.get(tenant_uuid)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found"
        )
    plan_name, kiosks_count, mrr_cents = await service.get_enrichment(tenant.id)
    return build_out(tenant, plan_name, kiosks_count, mrr_cents)


@router.post(
    "/",
    response_model=HotelOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permission("admin:hotels:create"))],
)
async def create_hotel(
    payload: HotelCreate,
    session: AsyncSession = Depends(get_session),
) -> HotelOut:
    service = HotelService(session)
    try:
        tenant = await service.create(payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    plan_name, kiosks_count, mrr_cents = await service.get_enrichment(tenant.id)
    return build_out(tenant, plan_name, kiosks_count, mrr_cents)


@router.put(
    "/{tenant_id}",
    response_model=HotelOut,
    dependencies=[Depends(require_permission("admin:hotels:update"))],
)
async def update_hotel(
    tenant_id: str,
    payload: HotelUpdate,
    session: AsyncSession = Depends(get_session),
) -> HotelOut:
    service = HotelService(session)
    try:
        tenant_uuid = UUID(tenant_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid hotel id"
        ) from exc

    tenant = await service.get(tenant_uuid)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found"
        )
    try:
        updated = await service.update(tenant, payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc
    plan_name, kiosks_count, mrr_cents = await service.get_enrichment(updated.id)
    return build_out(updated, plan_name, kiosks_count, mrr_cents)


@router.delete(
    "/{tenant_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permission("admin:hotels:delete"))],
)
async def delete_hotel(
    tenant_id: str,
    session: AsyncSession = Depends(get_session),
) -> None:
    service = HotelService(session)
    try:
        tenant_uuid = UUID(tenant_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid hotel id"
        ) from exc

    tenant = await service.get(tenant_uuid)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found"
        )
    await service.delete(tenant)
    return None
