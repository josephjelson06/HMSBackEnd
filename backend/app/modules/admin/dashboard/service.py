from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.helpdesk_ticket import HelpdeskTicket
from app.models.invoice import Invoice
from app.models.kiosk import Kiosk
from app.models.subscription import Subscription
from app.models.tenant import Tenant


def _month_start(dt: datetime) -> datetime:
    return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def _shift_month(dt: datetime, months: int) -> datetime:
    year = dt.year
    month = dt.month + months
    while month > 12:
        month -= 12
        year += 1
    while month < 1:
        month += 12
        year -= 1
    return dt.replace(year=year, month=month)


class AdminDashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def _build_onboarding_trend(self, now: datetime) -> list[dict[str, Any]]:
        current_month = _month_start(now)
        months = [_shift_month(current_month, -offset) for offset in range(5, -1, -1)]
        month_keys = [month.strftime("%Y-%m") for month in months]
        counts = {key: 0 for key in month_keys}

        earliest = months[0]
        result = await self.session.execute(
            select(Tenant.created_at).where(Tenant.created_at >= earliest)
        )
        for (created_at,) in result.all():
            if not created_at:
                continue
            key = created_at.strftime("%Y-%m")
            if key in counts:
                counts[key] += 1

        return [{"month": key, "count": counts[key]} for key in month_keys]

    async def _build_critical_alerts(self, now: datetime) -> list[dict[str, Any]]:
        alerts: list[dict[str, Any]] = []

        overdue_result = await self.session.execute(
            select(Invoice, Tenant.name)
            .join(Tenant, Tenant.id == Invoice.tenant_id)
            .where(
                Invoice.due_at.is_not(None),
                Invoice.due_at < now,
                Invoice.status != "paid",
            )
            .order_by(Invoice.due_at.asc())
            .limit(10)
        )
        for invoice, tenant_name in overdue_result.all():
            alerts.append(
                {
                    "type": "overdue_invoice",
                    "severity": "high",
                    "message": f"Overdue invoice {invoice.invoice_number}",
                    "tenant_id": invoice.tenant_id,
                    "tenant_name": tenant_name,
                    "reference_id": invoice.id,
                    "created_at": invoice.due_at,
                }
            )

        threshold = now - timedelta(hours=24)
        kiosk_result = await self.session.execute(
            select(Kiosk, Tenant.name)
            .join(Tenant, Tenant.id == Kiosk.tenant_id)
            .where(
                (Kiosk.last_seen_at.is_(None)) | (Kiosk.last_seen_at < threshold)
            )
            .order_by(Kiosk.last_seen_at.asc())
            .limit(10)
        )
        for kiosk, tenant_name in kiosk_result.all():
            alerts.append(
                {
                    "type": "offline_kiosk",
                    "severity": "medium",
                    "message": f"Offline kiosk {kiosk.name}",
                    "tenant_id": kiosk.tenant_id,
                    "tenant_name": tenant_name,
                    "reference_id": kiosk.id,
                    "created_at": kiosk.last_seen_at,
                }
            )

        expired_result = await self.session.execute(
            select(Subscription, Tenant.name)
            .join(Tenant, Tenant.id == Subscription.tenant_id)
            .where(
                Subscription.status == "active",
                Subscription.current_period_end.is_not(None),
                Subscription.current_period_end < now,
            )
            .order_by(Subscription.current_period_end.asc())
            .limit(10)
        )
        for subscription, tenant_name in expired_result.all():
            alerts.append(
                {
                    "type": "expired_subscription",
                    "severity": "high",
                    "message": "Expired active subscription",
                    "tenant_id": subscription.tenant_id,
                    "tenant_name": tenant_name,
                    "reference_id": subscription.id,
                    "created_at": subscription.current_period_end,
                }
            )

        return alerts[:10]

    async def get_summary(self) -> dict[str, Any]:
        total_hotels = await self.session.scalar(select(func.count()).select_from(Tenant))
        active_hotels = await self.session.scalar(
            select(func.count()).select_from(Tenant).where(Tenant.status == "active")
        )
        active_subscriptions = await self.session.scalar(
            select(func.count()).select_from(Subscription).where(Subscription.status == "active")
        )

        open_helpdesk = await self.session.scalar(
            select(func.count()).select_from(HelpdeskTicket).where(
                HelpdeskTicket.status.in_(["open", "in_progress"])
            )
        )

        now = datetime.now(timezone.utc)
        month_start = _month_start(now)
        monthly_revenue = await self.session.scalar(
            select(func.coalesce(func.sum(Invoice.amount_cents), 0))
            .select_from(Invoice)
            .where(
                Invoice.status == "paid",
                Invoice.paid_at.is_not(None),
                Invoice.paid_at >= month_start,
            )
        )
        outstanding_balance = await self.session.scalar(
            select(func.coalesce(func.sum(Invoice.amount_cents), 0))
            .select_from(Invoice)
            .where(Invoice.status != "paid")
        )
        new_hotels = await self.session.scalar(
            select(func.count())
            .select_from(Tenant)
            .where(Tenant.created_at >= now - timedelta(days=30))
        )

        recent_hotels_result = await self.session.execute(
            select(Tenant).order_by(Tenant.created_at.desc()).limit(5)
        )
        recent_hotels = recent_hotels_result.scalars().all()

        onboarding_trend = await self._build_onboarding_trend(now)
        critical_alerts = await self._build_critical_alerts(now)

        return {
            "total_hotels": int(total_hotels or 0),
            "active_hotels": int(active_hotels or 0),
            "active_subscriptions": int(active_subscriptions or 0),
            "open_helpdesk_tickets": int(open_helpdesk or 0),
            "monthly_revenue_cents": int(monthly_revenue or 0),
            "outstanding_balance_cents": int(outstanding_balance or 0),
            "new_hotels_last_30_days": int(new_hotels or 0),
            "recent_hotels": [
                {
                    "id": hotel.id,
                    "name": hotel.name,
                    "status": hotel.status,
                    "created_at": hotel.created_at,
                }
                for hotel in recent_hotels
            ],
            "onboarding_trend": onboarding_trend,
            "critical_alerts": critical_alerts,
        }

