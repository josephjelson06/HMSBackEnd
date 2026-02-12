import re

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.kiosk import Kiosk
from app.models.plan import Plan
from app.models.subscription import Subscription
from app.models.tenant import Tenant


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value)
    return value.strip("-")


class HotelService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_hotels(
        self,
        page: int,
        limit: int,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[tuple[Tenant, str | None, int, int]], int]:
        page = max(page, 1)
        limit = max(min(limit, 100), 1)

        total_stmt = select(func.count()).select_from(Tenant)
        stmt = select(Tenant)

        if search:
            like = f"%{search.strip()}%"
            search_filter = or_(
                Tenant.name.ilike(like),
                Tenant.slug.ilike(like),
                Tenant.owner_name.ilike(like),
                Tenant.email.ilike(like),
                Tenant.mobile.ilike(like),
            )
            total_stmt = total_stmt.where(search_filter)
            stmt = stmt.where(search_filter)

        if status:
            total_stmt = total_stmt.where(Tenant.status == status)
            stmt = stmt.where(Tenant.status == status)

        total = await self.session.scalar(total_stmt)
        result = await self.session.execute(
            stmt
            .order_by(Tenant.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        tenants = result.scalars().all()

        enriched: list[tuple[Tenant, str | None, int, int]] = []
        for tenant in tenants:
            plan_name, kiosks_count, mrr_cents = await self.get_enrichment(tenant.id)
            enriched.append((tenant, plan_name, kiosks_count, mrr_cents))
        return enriched, int(total or 0)

    async def get(self, tenant_id) -> Tenant | None:
        return await self.session.get(Tenant, tenant_id)

    async def get_enrichment(self, tenant_id) -> tuple[str | None, int, int]:
        kiosks_count = await self.session.scalar(
            select(func.count()).select_from(Kiosk).where(Kiosk.tenant_id == tenant_id)
        )

        result = await self.session.execute(
            select(Subscription, Plan)
            .join(Plan, Plan.id == Subscription.plan_id)
            .where(
                Subscription.tenant_id == tenant_id,
                Subscription.status == "active",
            )
            .order_by(Subscription.created_at.desc())
            .limit(1)
        )
        row = result.first()

        plan_name = None
        mrr_cents = 0
        if row:
            _, plan = row
            plan_name = plan.name
            interval = (plan.billing_interval or "").lower()
            if interval in {"yearly", "annual", "year"}:
                mrr_cents = int(plan.price_cents / 12)
            else:
                mrr_cents = int(plan.price_cents)

        return plan_name, int(kiosks_count or 0), int(mrr_cents)

    async def create(self, payload) -> Tenant:
        raw_slug = payload.slug if payload.slug else payload.name
        slug = slugify(raw_slug)
        if not slug:
            raise ValueError("Invalid slug")

        existing = await self.session.scalar(select(Tenant).where(Tenant.slug == slug))
        if existing:
            raise ValueError("Slug already exists")

        tenant = Tenant(
            name=payload.name,
            slug=slug,
            status=payload.status,
            subscription_tier=payload.subscription_tier,
            owner_name=payload.owner_name,
            email=payload.email,
            mobile=payload.mobile,
            address=payload.address,
            gstin=payload.gstin,
        )
        self.session.add(tenant)
        await self.session.commit()
        await self.session.refresh(tenant)
        return tenant

    async def update(self, tenant: Tenant, payload) -> Tenant:
        if payload.name is not None:
            tenant.name = payload.name
        if payload.status is not None:
            tenant.status = payload.status
        if payload.subscription_tier is not None:
            tenant.subscription_tier = payload.subscription_tier
        if payload.owner_name is not None:
            tenant.owner_name = payload.owner_name
        if payload.email is not None:
            tenant.email = payload.email
        if payload.mobile is not None:
            tenant.mobile = payload.mobile
        if payload.address is not None:
            tenant.address = payload.address
        if payload.gstin is not None:
            tenant.gstin = payload.gstin
        if payload.slug is not None:
            slug = slugify(payload.slug)
            if not slug:
                raise ValueError("Invalid slug")
            existing = await self.session.scalar(
                select(Tenant).where(Tenant.slug == slug, Tenant.id != tenant.id)
            )
            if existing:
                raise ValueError("Slug already exists")
            tenant.slug = slug

        self.session.add(tenant)
        await self.session.commit()
        await self.session.refresh(tenant)
        return tenant

    async def delete(self, tenant: Tenant) -> None:
        await self.session.delete(tenant)
        await self.session.commit()
