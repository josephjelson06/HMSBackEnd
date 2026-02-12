from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import hash_password
from app.models.audit import AuditLog, ImpersonationSession
from app.models.guest import Guest
from app.models.helpdesk_ticket import HelpdeskTicket
from app.models.incident import Incident
from app.models.invoice import Invoice
from app.models.kiosk import Kiosk
from app.models.plan import Plan
from app.models.rbac import Permission, Role, RolePermission, UserRole
from app.models.report_export import ReportExport
from app.models.room import Room
from app.models.subscription import Subscription
from app.models.tenant import Tenant
from app.models.token import RefreshToken, RefreshTokenFamily
from app.models.user import User


ADMIN_PERMISSION_SEEDS = [
    ("admin:*:*", "Admin Wildcard", "All admin permissions", "*", "*"),
    ("admin:dashboard:read", "View Dashboard", "Read admin dashboard", "dashboard", "read"),
    ("admin:roles:read", "View Roles", "Read admin roles", "roles", "read"),
    ("admin:roles:create", "Create Roles", "Create admin roles", "roles", "create"),
    ("admin:roles:update", "Update Roles", "Update admin roles", "roles", "update"),
    ("admin:roles:delete", "Delete Roles", "Delete admin roles", "roles", "delete"),
    ("admin:users:read", "View Admin Users", "Read admin users", "users", "read"),
    ("admin:users:create", "Create Admin Users", "Create admin users", "users", "create"),
    ("admin:users:update", "Update Admin Users", "Update admin users", "users", "update"),
    ("admin:users:delete", "Delete Admin Users", "Delete admin users", "users", "delete"),
    ("admin:hotels:read", "View Hotels", "Read hotel registry", "hotels", "read"),
    ("admin:hotels:create", "Create Hotels", "Create hotel tenants", "hotels", "create"),
    ("admin:hotels:update", "Update Hotels", "Update hotel tenants", "hotels", "update"),
    ("admin:hotels:delete", "Delete Hotels", "Delete hotel tenants", "hotels", "delete"),
    ("admin:plans:read", "View Plans", "Read plans", "plans", "read"),
    ("admin:plans:create", "Create Plans", "Create plans", "plans", "create"),
    ("admin:plans:update", "Update Plans", "Update plans", "plans", "update"),
    ("admin:plans:delete", "Delete Plans", "Delete plans", "plans", "delete"),
    ("admin:subscriptions:read", "View Subscriptions", "Read subscriptions", "subscriptions", "read"),
    ("admin:subscriptions:create", "Create Subscriptions", "Create subscriptions", "subscriptions", "create"),
    ("admin:subscriptions:update", "Update Subscriptions", "Update subscriptions", "subscriptions", "update"),
    ("admin:subscriptions:delete", "Delete Subscriptions", "Delete subscriptions", "subscriptions", "delete"),
    ("admin:invoices:read", "View Invoices", "Read invoices", "invoices", "read"),
    ("admin:invoices:create", "Create Invoices", "Create invoices", "invoices", "create"),
    ("admin:invoices:update", "Update Invoices", "Update invoices", "invoices", "update"),
    ("admin:invoices:delete", "Delete Invoices", "Delete invoices", "invoices", "delete"),
    ("admin:reports:read", "View Reports", "Read admin reports", "reports", "read"),
    ("admin:reports:export", "Export Reports", "Export admin reports", "reports", "export"),
    ("admin:kiosks:read", "View Kiosks", "Read kiosk fleet", "kiosks", "read"),
    ("admin:kiosks:create", "Create Kiosks", "Create kiosks", "kiosks", "create"),
    ("admin:kiosks:update", "Update Kiosks", "Update kiosks", "kiosks", "update"),
    ("admin:kiosks:delete", "Delete Kiosks", "Delete kiosks", "kiosks", "delete"),
    ("admin:helpdesk:read", "View Helpdesk", "Read helpdesk tickets", "helpdesk", "read"),
    ("admin:helpdesk:create", "Create Helpdesk", "Create helpdesk tickets", "helpdesk", "create"),
    ("admin:helpdesk:update", "Update Helpdesk", "Update helpdesk tickets", "helpdesk", "update"),
    ("admin:helpdesk:delete", "Delete Helpdesk", "Delete helpdesk tickets", "helpdesk", "delete"),
    ("admin:profile:read", "View Profile", "Read admin profile", "profile", "read"),
    ("admin:profile:update", "Update Profile", "Update admin profile", "profile", "update"),
    ("admin:settings:read", "View Settings", "Read platform settings", "settings", "read"),
    ("admin:settings:create", "Create Settings", "Create platform settings", "settings", "create"),
    ("admin:settings:update", "Update Settings", "Update platform settings", "settings", "update"),
    ("admin:settings:delete", "Delete Settings", "Delete platform settings", "settings", "delete"),
    ("admin:impersonation:start", "Start Impersonation", "Start hotel impersonation sessions", "impersonation", "start"),
    ("admin:impersonation:stop", "Stop Impersonation", "Stop hotel impersonation sessions", "impersonation", "stop"),
    ("admin:audit:read", "View Audit Logs", "Read audit logs", "audit", "read"),
]

HOTEL_PERMISSION_SEEDS = [
    ("hotel:*:*", "Hotel Wildcard", "All hotel permissions", "*", "*"),
    ("hotel:dashboard:read", "View Dashboard", "Read hotel dashboard", "dashboard", "read"),
    ("hotel:guests:read", "View Guests", "Read guest registry", "guests", "read"),
    ("hotel:guests:create", "Create Guests", "Create guest entries", "guests", "create"),
    ("hotel:guests:update", "Update Guests", "Update guest entries", "guests", "update"),
    ("hotel:guests:delete", "Delete Guests", "Delete guest entries", "guests", "delete"),
    ("hotel:rooms:read", "View Rooms", "Read room management", "rooms", "read"),
    ("hotel:rooms:create", "Create Rooms", "Create rooms", "rooms", "create"),
    ("hotel:rooms:update", "Update Rooms", "Update rooms", "rooms", "update"),
    ("hotel:rooms:delete", "Delete Rooms", "Delete rooms", "rooms", "delete"),
    ("hotel:incidents:read", "View Incidents", "Read incident records", "incidents", "read"),
    ("hotel:incidents:create", "Create Incidents", "Create incident records", "incidents", "create"),
    ("hotel:incidents:update", "Update Incidents", "Update incident records", "incidents", "update"),
    ("hotel:incidents:delete", "Delete Incidents", "Delete incident records", "incidents", "delete"),
    ("hotel:users:read", "View Users", "Read hotel users", "users", "read"),
    ("hotel:users:create", "Create Users", "Create hotel users", "users", "create"),
    ("hotel:users:update", "Update Users", "Update hotel users", "users", "update"),
    ("hotel:users:delete", "Delete Users", "Delete hotel users", "users", "delete"),
    ("hotel:roles:read", "View Roles", "Read hotel roles", "roles", "read"),
    ("hotel:roles:create", "Create Roles", "Create hotel roles", "roles", "create"),
    ("hotel:roles:update", "Update Roles", "Update hotel roles", "roles", "update"),
    ("hotel:roles:delete", "Delete Roles", "Delete hotel roles", "roles", "delete"),
    ("hotel:kiosks:read", "View Kiosks", "Read hotel kiosks", "kiosks", "read"),
    ("hotel:kiosks:create", "Create Kiosks", "Create hotel kiosks", "kiosks", "create"),
    ("hotel:kiosks:update", "Update Kiosks", "Update hotel kiosks", "kiosks", "update"),
    ("hotel:kiosks:delete", "Delete Kiosks", "Delete hotel kiosks", "kiosks", "delete"),
    ("hotel:billing:read", "View Billing", "Read subscription & billing", "billing", "read"),
    ("hotel:support:read", "View Helpdesk", "Read helpdesk tickets", "support", "read"),
    ("hotel:support:create", "Create Helpdesk", "Create helpdesk tickets", "support", "create"),
    ("hotel:audit:read", "View Audit Logs", "Read hotel audit logs", "audit", "read"),
    ("hotel:reports:read", "View Reports", "Read hotel reports", "reports", "read"),
    ("hotel:reports:export", "Export Reports", "Export hotel reports", "reports", "export"),
    ("hotel:profile:read", "View Profile", "Read hotel profile", "profile", "read"),
    ("hotel:profile:update", "Update Profile", "Update hotel profile", "profile", "update"),
    ("hotel:settings:read", "View Settings", "Read hotel settings", "settings", "read"),
    ("hotel:settings:create", "Create Settings", "Create hotel settings", "settings", "create"),
    ("hotel:settings:update", "Update Settings", "Update hotel settings", "settings", "update"),
    ("hotel:settings:delete", "Delete Settings", "Delete hotel settings", "settings", "delete"),
]


HOTEL_FINANCE_PERMISSION_CODES = [
    "hotel:dashboard:read",
    "hotel:billing:read",
    "hotel:support:read",
    "hotel:support:create",
    "hotel:reports:read",
    "hotel:reports:export",
    "hotel:audit:read",
    "hotel:profile:read",
    "hotel:profile:update",
]

HOTEL_OPERATIONS_PERMISSION_CODES = [
    "hotel:dashboard:read",
    "hotel:guests:read",
    "hotel:guests:create",
    "hotel:guests:update",
    "hotel:rooms:read",
    "hotel:rooms:create",
    "hotel:rooms:update",
    "hotel:incidents:read",
    "hotel:incidents:create",
    "hotel:incidents:update",
    "hotel:kiosks:read",
    "hotel:kiosks:update",
    "hotel:support:read",
    "hotel:support:create",
    "hotel:audit:read",
    "hotel:profile:read",
    "hotel:profile:update",
]

HOTEL_FRONTDESK_PERMISSION_CODES = [
    "hotel:dashboard:read",
    "hotel:guests:read",
    "hotel:guests:create",
    "hotel:guests:update",
    "hotel:rooms:read",
    "hotel:rooms:update",
    "hotel:incidents:read",
    "hotel:reports:read",
    "hotel:profile:read",
    "hotel:profile:update",
]

HOTEL_AUDITOR_PERMISSION_CODES = [
    "hotel:dashboard:read",
    "hotel:audit:read",
    "hotel:reports:read",
    "hotel:reports:export",
    "hotel:profile:read",
]

ADMIN_FINANCE_PERMISSION_CODES = [
    "admin:dashboard:read",
    "admin:subscriptions:read",
    "admin:invoices:read",
    "admin:reports:read",
    "admin:audit:read",
    "admin:profile:read",
    "admin:profile:update",
]

ADMIN_AUDITOR_PERMISSION_CODES = [
    "admin:dashboard:read",
    "admin:reports:read",
    "admin:audit:read",
    "admin:hotels:read",
    "admin:subscriptions:read",
    "admin:invoices:read",
    "admin:profile:read",
]

ADMIN_SUPPORT_PERMISSION_CODES = [
    "admin:dashboard:read",
    "admin:helpdesk:read",
    "admin:helpdesk:update",
    "admin:users:read",
    "admin:hotels:read",
    "admin:reports:read",
    "admin:profile:read",
]


@dataclass(frozen=True)
class HotelSeedSpec:
    slug: str
    name: str
    user_count: int
    guest_count: int | tuple[int, int]


@dataclass(frozen=True)
class UserSeedSpec:
    label: str
    email: str
    username: str
    password: str
    user_type: str
    tenant_slug: str | None
    role_key: str
    first_name: str
    last_name: str


DEMO_HOTELS: tuple[HotelSeedSpec, ...] = (
    HotelSeedSpec(slug="hotel-a", name="Hotel A", user_count=3, guest_count=15),
    HotelSeedSpec(slug="hotel-b", name="Hotel B", user_count=3, guest_count=20),
    HotelSeedSpec(slug="hotel-c", name="Hotel C", user_count=5, guest_count=(25, 80)),
    HotelSeedSpec(slug="hotel-d", name="Hotel D", user_count=5, guest_count=(25, 80)),
    HotelSeedSpec(slug="hotel-e", name="Hotel E", user_count=5, guest_count=(25, 80)),
)

LEGACY_DEMO_SLUGS = {"demo-hotel", "demo-hotel-b", "hotel-c"}

SEED_PLATFORM_EMAILS = {
    "admin@demo.com",
    "finance@demo.com",
    "auditor@demo.com",
    "support@demo.com",
}

SEED_PLAN_CODES = (
    "SEED-STARTER-M",
    "SEED-BUSINESS-M",
    "SEED-ENTERPRISE-M",
    "SEED-STARTER-Y",
    "SEED-BUSINESS-Y",
    "SEED-ENTERPRISE-Y",
)

REPORT_CODES_ADMIN = (
    "platform_overview",
    "tenant_growth",
    "subscription_health",
    "revenue_snapshot",
    "invoice_aging",
)

REPORT_CODES_HOTEL = (
    "guest_activity",
    "room_status",
    "incident_overview",
    "kiosk_health",
    "billing_snapshot",
)

FIRST_NAMES = [
    "Aarav",
    "Aisha",
    "Anika",
    "Arjun",
    "Ishaan",
    "Kavya",
    "Meera",
    "Neel",
    "Nia",
    "Noah",
    "Riya",
    "Ryan",
    "Sam",
    "Sara",
    "Sofia",
    "Tara",
    "Vikram",
    "Zara",
]

LAST_NAMES = [
    "Patel",
    "Sharma",
    "Gupta",
    "Singh",
    "Khan",
    "Rao",
    "Nair",
    "Kapoor",
    "Mehta",
    "Shah",
    "Verma",
    "Reddy",
]

ROOM_TYPES = ["Deluxe", "Suite", "Studio", "Executive", "Standard", "Family"]
INCIDENT_CATEGORIES = ["safety", "maintenance", "billing", "service", "security"]
INCIDENT_SEVERITIES = ["low", "medium", "high"]
INCIDENT_STATUSES = ["open", "in_progress", "resolved"]
GUEST_STATUSES = ["active", "checked_out", "pending"]
INVOICE_STATUSES = ["issued", "paid", "overdue", "void"]
SUBSCRIPTION_STATUSES = ["active", "trialing", "past_due", "canceled"]
HELPDESK_PRIORITIES = ["low", "normal", "high", "urgent"]
HELPDESK_STATUSES = ["open", "in_progress", "resolved", "closed"]
KIOSK_STATUSES = ["active", "active", "active", "offline", "maintenance"]


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _rng_from_run_id(run_id: str) -> random.Random:
    digest = hashlib.sha256(run_id.encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def _resolve_run_id(explicit: str | None) -> str:
    if explicit:
        return explicit
    if settings.seed_run_id:
        return settings.seed_run_id
    return _utc_now().strftime("seed-%Y%m%d-%H%M%S")


def _random_datetime(rng: random.Random, start: datetime, end: datetime) -> datetime:
    if end <= start:
        return start
    delta_seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randint(0, delta_seconds))


def _random_phone(rng: random.Random) -> str:
    return f"+1-555-{rng.randint(100, 999)}-{rng.randint(1000, 9999)}"


def _random_ip(rng: random.Random, internal: bool) -> str:
    if internal:
        return f"10.{rng.randint(1, 254)}.{rng.randint(1, 254)}.{rng.randint(1, 254)}"
    return f"172.{rng.randint(16, 31)}.{rng.randint(1, 254)}.{rng.randint(1, 254)}"


def _plan_catalog() -> list[dict[str, Any]]:
    return [
        {
            "name": "Starter Monthly",
            "code": "SEED-STARTER-M",
            "description": "Starter monthly plan for small hotels",
            "price_cents": 6900,
            "currency": "USD",
            "billing_interval": "monthly",
            "is_active": True,
        },
        {
            "name": "Business Monthly",
            "code": "SEED-BUSINESS-M",
            "description": "Business monthly plan",
            "price_cents": 14900,
            "currency": "USD",
            "billing_interval": "monthly",
            "is_active": True,
        },
        {
            "name": "Enterprise Monthly",
            "code": "SEED-ENTERPRISE-M",
            "description": "Enterprise monthly plan",
            "price_cents": 29900,
            "currency": "USD",
            "billing_interval": "monthly",
            "is_active": True,
        },
        {
            "name": "Starter Annual",
            "code": "SEED-STARTER-Y",
            "description": "Starter annual plan",
            "price_cents": 69000,
            "currency": "USD",
            "billing_interval": "yearly",
            "is_active": True,
        },
        {
            "name": "Business Annual",
            "code": "SEED-BUSINESS-Y",
            "description": "Business annual plan",
            "price_cents": 149000,
            "currency": "USD",
            "billing_interval": "yearly",
            "is_active": True,
        },
        {
            "name": "Enterprise Annual",
            "code": "SEED-ENTERPRISE-Y",
            "description": "Enterprise annual plan",
            "price_cents": 299000,
            "currency": "USD",
            "billing_interval": "yearly",
            "is_active": True,
        },
    ]


def _user_specs() -> list[UserSeedSpec]:
    return [
        UserSeedSpec(
            label="Platform Super Admin",
            email=settings.admin_seed_email,
            username="admin",
            password=settings.admin_seed_password,
            user_type="platform",
            tenant_slug=None,
            role_key="platform_super_admin",
            first_name="Platform",
            last_name="Admin",
        ),
        UserSeedSpec(
            label="Platform Finance",
            email="finance@demo.com",
            username="finance",
            password="Finance123!",
            user_type="platform",
            tenant_slug=None,
            role_key="platform_finance",
            first_name="Platform",
            last_name="Finance",
        ),
        UserSeedSpec(
            label="Platform Auditor",
            email="auditor@demo.com",
            username="auditor",
            password="Auditor123!",
            user_type="platform",
            tenant_slug=None,
            role_key="platform_auditor",
            first_name="Platform",
            last_name="Auditor",
        ),
        UserSeedSpec(
            label="Platform Support",
            email="support@demo.com",
            username="support",
            password="Support123!",
            user_type="platform",
            tenant_slug=None,
            role_key="platform_support",
            first_name="Platform",
            last_name="Support",
        ),
        UserSeedSpec(
            label="Hotel A Admin",
            email=settings.hotel_seed_email,
            username="manager",
            password=settings.hotel_seed_password,
            user_type="hotel",
            tenant_slug="hotel-a",
            role_key="hotel_manager",
            first_name="HotelA",
            last_name="Admin",
        ),
        UserSeedSpec(
            label="Hotel A Finance",
            email="hotela.finance@demo.com",
            username="finance",
            password="HotelAFinance123!",
            user_type="hotel",
            tenant_slug="hotel-a",
            role_key="hotel_finance",
            first_name="HotelA",
            last_name="Finance",
        ),
        UserSeedSpec(
            label="Hotel A Operations",
            email="hotela.operations@demo.com",
            username="operations",
            password="HotelAOps123!",
            user_type="hotel",
            tenant_slug="hotel-a",
            role_key="hotel_operations",
            first_name="HotelA",
            last_name="Operations",
        ),
        UserSeedSpec(
            label="Hotel B Admin",
            email="hotelb.admin@demo.com",
            username="admin",
            password="HotelBAdmin123!",
            user_type="hotel",
            tenant_slug="hotel-b",
            role_key="hotel_manager",
            first_name="HotelB",
            last_name="Admin",
        ),
        UserSeedSpec(
            label="Hotel B Finance",
            email="hotelb.finance@demo.com",
            username="finance",
            password="HotelBFinance123!",
            user_type="hotel",
            tenant_slug="hotel-b",
            role_key="hotel_finance",
            first_name="HotelB",
            last_name="Finance",
        ),
        UserSeedSpec(
            label="Hotel B Operations",
            email="hotelb.operations@demo.com",
            username="operations",
            password="HotelBOps123!",
            user_type="hotel",
            tenant_slug="hotel-b",
            role_key="hotel_operations",
            first_name="HotelB",
            last_name="Operations",
        ),
        UserSeedSpec(
            label="Hotel C Admin",
            email="hotelc.admin@demo.com",
            username="admin",
            password="HotelCAdmin123!",
            user_type="hotel",
            tenant_slug="hotel-c",
            role_key="hotel_manager",
            first_name="HotelC",
            last_name="Admin",
        ),
        UserSeedSpec(
            label="Hotel C Finance",
            email="hotelc.finance@demo.com",
            username="finance",
            password="HotelCFinance123!",
            user_type="hotel",
            tenant_slug="hotel-c",
            role_key="hotel_finance",
            first_name="HotelC",
            last_name="Finance",
        ),
        UserSeedSpec(
            label="Hotel C Operations",
            email="hotelc.operations@demo.com",
            username="operations",
            password="HotelCOps123!",
            user_type="hotel",
            tenant_slug="hotel-c",
            role_key="hotel_operations",
            first_name="HotelC",
            last_name="Operations",
        ),
        UserSeedSpec(
            label="Hotel C Frontdesk",
            email="hotelc.frontdesk@demo.com",
            username="frontdesk",
            password="HotelCFrontdesk123!",
            user_type="hotel",
            tenant_slug="hotel-c",
            role_key="hotel_frontdesk",
            first_name="HotelC",
            last_name="Frontdesk",
        ),
        UserSeedSpec(
            label="Hotel C Auditor",
            email="hotelc.auditor@demo.com",
            username="auditor",
            password="HotelCAuditor123!",
            user_type="hotel",
            tenant_slug="hotel-c",
            role_key="hotel_auditor",
            first_name="HotelC",
            last_name="Auditor",
        ),
        UserSeedSpec(
            label="Hotel D Admin",
            email="hoteld.admin@demo.com",
            username="admin",
            password="HotelDAdmin123!",
            user_type="hotel",
            tenant_slug="hotel-d",
            role_key="hotel_manager",
            first_name="HotelD",
            last_name="Admin",
        ),
        UserSeedSpec(
            label="Hotel D Finance",
            email="hoteld.finance@demo.com",
            username="finance",
            password="HotelDFinance123!",
            user_type="hotel",
            tenant_slug="hotel-d",
            role_key="hotel_finance",
            first_name="HotelD",
            last_name="Finance",
        ),
        UserSeedSpec(
            label="Hotel D Operations",
            email="hoteld.operations@demo.com",
            username="operations",
            password="HotelDOps123!",
            user_type="hotel",
            tenant_slug="hotel-d",
            role_key="hotel_operations",
            first_name="HotelD",
            last_name="Operations",
        ),
        UserSeedSpec(
            label="Hotel D Frontdesk",
            email="hoteld.frontdesk@demo.com",
            username="frontdesk",
            password="HotelDFrontdesk123!",
            user_type="hotel",
            tenant_slug="hotel-d",
            role_key="hotel_frontdesk",
            first_name="HotelD",
            last_name="Frontdesk",
        ),
        UserSeedSpec(
            label="Hotel D Auditor",
            email="hoteld.auditor@demo.com",
            username="auditor",
            password="HotelDAuditor123!",
            user_type="hotel",
            tenant_slug="hotel-d",
            role_key="hotel_auditor",
            first_name="HotelD",
            last_name="Auditor",
        ),
        UserSeedSpec(
            label="Hotel E Admin",
            email="hotele.admin@demo.com",
            username="admin",
            password="HotelEAdmin123!",
            user_type="hotel",
            tenant_slug="hotel-e",
            role_key="hotel_manager",
            first_name="HotelE",
            last_name="Admin",
        ),
        UserSeedSpec(
            label="Hotel E Finance",
            email="hotele.finance@demo.com",
            username="finance",
            password="HotelEFinance123!",
            user_type="hotel",
            tenant_slug="hotel-e",
            role_key="hotel_finance",
            first_name="HotelE",
            last_name="Finance",
        ),
        UserSeedSpec(
            label="Hotel E Operations",
            email="hotele.operations@demo.com",
            username="operations",
            password="HotelEOps123!",
            user_type="hotel",
            tenant_slug="hotel-e",
            role_key="hotel_operations",
            first_name="HotelE",
            last_name="Operations",
        ),
        UserSeedSpec(
            label="Hotel E Frontdesk",
            email="hotele.frontdesk@demo.com",
            username="frontdesk",
            password="HotelEFrontdesk123!",
            user_type="hotel",
            tenant_slug="hotel-e",
            role_key="hotel_frontdesk",
            first_name="HotelE",
            last_name="Frontdesk",
        ),
        UserSeedSpec(
            label="Hotel E Auditor",
            email="hotele.auditor@demo.com",
            username="auditor",
            password="HotelEAuditor123!",
            user_type="hotel",
            tenant_slug="hotel-e",
            role_key="hotel_auditor",
            first_name="HotelE",
            last_name="Auditor",
        ),
    ]


async def ensure_permission(
    session: AsyncSession,
    code: str,
    name: str,
    description: str,
    scope: str,
    resource: str,
    action: str,
) -> Permission:
    existing = await session.scalar(select(Permission).where(Permission.code == code))
    if existing:
        return existing

    permission = Permission(
        code=code,
        name=name,
        description=description,
        scope=scope,
        resource=resource,
        action=action,
    )
    session.add(permission)
    await session.flush()
    return permission


async def ensure_role(
    session: AsyncSession,
    name: str,
    display_name: str,
    description: str,
    role_type: str,
    is_system: bool,
    tenant_id=None,
) -> Role:
    existing = await session.scalar(
        select(Role).where(
            Role.name == name, Role.role_type == role_type, Role.tenant_id == tenant_id
        )
    )
    if existing:
        return existing

    role = Role(
        name=name,
        display_name=display_name,
        description=description,
        role_type=role_type,
        is_system=is_system,
        tenant_id=tenant_id,
    )
    session.add(role)
    await session.flush()
    return role


async def ensure_role_permission(
    session: AsyncSession, role_id, permission_id
) -> None:
    existing = await session.scalar(
        select(RolePermission).where(
            RolePermission.role_id == role_id,
            RolePermission.permission_id == permission_id,
        )
    )
    if existing:
        return

    session.add(RolePermission(role_id=role_id, permission_id=permission_id))
    await session.flush()


async def ensure_user_role(session: AsyncSession, user_id, role_id) -> None:
    existing = await session.scalar(
        select(UserRole).where(UserRole.user_id == user_id, UserRole.role_id == role_id)
    )
    if existing:
        return
    session.add(UserRole(user_id=user_id, role_id=role_id))
    await session.flush()


async def set_user_roles(session: AsyncSession, user_id, role_ids: set[Any]) -> None:
    result = await session.execute(select(UserRole).where(UserRole.user_id == user_id))
    existing_rows = result.scalars().all()
    for row in existing_rows:
        if row.role_id not in role_ids:
            await session.delete(row)
    for role_id in role_ids:
        await ensure_user_role(session, user_id, role_id)


async def prune_cross_tenant_roles(session: AsyncSession, user: User) -> None:
    rows = await session.execute(
        select(UserRole, Role).join(Role, Role.id == UserRole.role_id).where(UserRole.user_id == user.id)
    )
    changed = False
    for user_role, role in rows.all():
        if user.user_type == "hotel":
            if role.role_type != "hotel":
                await session.delete(user_role)
                changed = True
                continue
            if role.tenant_id is not None and role.tenant_id != user.tenant_id:
                await session.delete(user_role)
                changed = True
                continue
        elif user.user_type == "platform":
            if role.role_type != "admin" or role.tenant_id is not None:
                await session.delete(user_role)
                changed = True
                continue
    if changed:
        await session.flush()


async def _seed_permissions(session: AsyncSession) -> tuple[dict[str, Permission], dict[str, Permission]]:
    admin_permissions = []
    for code, name, description, resource, action in ADMIN_PERMISSION_SEEDS:
        admin_permissions.append(
            await ensure_permission(session, code, name, description, "admin", resource, action)
        )
    admin_by_code = {perm.code: perm for perm in admin_permissions}

    hotel_permissions = []
    for code, name, description, resource, action in HOTEL_PERMISSION_SEEDS:
        hotel_permissions.append(
            await ensure_permission(session, code, name, description, "hotel", resource, action)
        )
    hotel_by_code = {perm.code: perm for perm in hotel_permissions}

    return admin_by_code, hotel_by_code


async def _seed_base_roles(
    session: AsyncSession,
    admin_permissions: dict[str, Permission],
    hotel_permissions: dict[str, Permission],
) -> dict[str, Role]:
    role_map: dict[str, Role] = {}

    role_map["platform_super_admin"] = await ensure_role(
        session,
        name="SuperAdmin",
        display_name="Super Admin",
        description="Platform super admin",
        role_type="admin",
        is_system=True,
        tenant_id=None,
    )
    role_map["hotel_manager"] = await ensure_role(
        session,
        name="HotelManager",
        display_name="Hotel Manager",
        description="Hotel manager role",
        role_type="hotel",
        is_system=True,
        tenant_id=None,
    )
    role_map["platform_finance"] = await ensure_role(
        session,
        name="PlatformFinance",
        display_name="Platform Finance",
        description="Platform finance role",
        role_type="admin",
        is_system=False,
        tenant_id=None,
    )
    role_map["platform_auditor"] = await ensure_role(
        session,
        name="PlatformAuditor",
        display_name="Platform Auditor",
        description="Platform audit role",
        role_type="admin",
        is_system=False,
        tenant_id=None,
    )
    role_map["platform_support"] = await ensure_role(
        session,
        name="PlatformSupport",
        display_name="Platform Support",
        description="Platform support role",
        role_type="admin",
        is_system=False,
        tenant_id=None,
    )

    admin_wildcard = admin_permissions.get("admin:*:*")
    hotel_wildcard = hotel_permissions.get("hotel:*:*")
    if admin_wildcard:
        await ensure_role_permission(session, role_map["platform_super_admin"].id, admin_wildcard.id)
    if hotel_wildcard:
        await ensure_role_permission(session, role_map["hotel_manager"].id, hotel_wildcard.id)

    for code in ADMIN_FINANCE_PERMISSION_CODES:
        perm = admin_permissions.get(code)
        if perm:
            await ensure_role_permission(session, role_map["platform_finance"].id, perm.id)
    for code in ADMIN_AUDITOR_PERMISSION_CODES:
        perm = admin_permissions.get(code)
        if perm:
            await ensure_role_permission(session, role_map["platform_auditor"].id, perm.id)
    for code in ADMIN_SUPPORT_PERMISSION_CODES:
        perm = admin_permissions.get(code)
        if perm:
            await ensure_role_permission(session, role_map["platform_support"].id, perm.id)

    return role_map


async def _replace_target_dataset(session: AsyncSession) -> None:
    demo_slugs = {spec.slug for spec in DEMO_HOTELS} | LEGACY_DEMO_SLUGS
    existing_tenants = await session.execute(
        select(Tenant).where(Tenant.slug.in_(demo_slugs) | Tenant.slug.like("registry-seed-%"))
    )
    tenants = existing_tenants.scalars().all()
    tenant_ids = [tenant.id for tenant in tenants]

    if tenant_ids:
        await session.execute(delete(RefreshToken).where(RefreshToken.tenant_id.in_(tenant_ids)))
        await session.execute(delete(ImpersonationSession).where(ImpersonationSession.tenant_id.in_(tenant_ids)))
        await session.execute(delete(RefreshTokenFamily).where(RefreshTokenFamily.tenant_id.in_(tenant_ids)))
        await session.execute(delete(User).where(User.tenant_id.in_(tenant_ids)))
        await session.execute(delete(Tenant).where(Tenant.id.in_(tenant_ids)))

    await session.execute(delete(User).where(User.email.in_(SEED_PLATFORM_EMAILS)))
    await session.execute(
        delete(Role).where(Role.name.in_(["PlatformFinance", "PlatformAuditor", "PlatformSupport"]))
    )
    await session.execute(delete(Plan).where(Plan.code.in_(SEED_PLAN_CODES)))
    await session.flush()


async def _seed_tenants(session: AsyncSession, rng: random.Random) -> tuple[dict[str, Tenant], list[Tenant]]:
    demo_tenants: dict[str, Tenant] = {}
    for spec in DEMO_HOTELS:
        tenant = Tenant(
            name=spec.name,
            slug=spec.slug,
            status=rng.choice(["active", "active", "active", "paused"]),
            subscription_tier=rng.choice(["starter", "business", "enterprise"]),
        )
        session.add(tenant)
        await session.flush()
        demo_tenants[spec.slug] = tenant

    registry_only_tenants: list[Tenant] = []
    for index in range(1, 46):
        tenant = Tenant(
            name=f"Registry Seed Hotel {index:02d}",
            slug=f"registry-seed-{index:02d}",
            status=rng.choice(["active", "active", "paused", "suspended"]),
            subscription_tier=rng.choice(["starter", "business", "enterprise"]),
        )
        session.add(tenant)
        registry_only_tenants.append(tenant)
    await session.flush()
    return demo_tenants, registry_only_tenants


async def _seed_tenant_roles(
    session: AsyncSession,
    hotel_permissions: dict[str, Permission],
    demo_tenants: dict[str, Tenant],
) -> dict[tuple[str, str], Role]:
    role_map: dict[tuple[str, str], Role] = {}

    for tenant_slug, tenant in demo_tenants.items():
        finance_role = await ensure_role(
            session,
            name="HotelFinance",
            display_name="Hotel Finance",
            description="Tenant finance role",
            role_type="hotel",
            is_system=False,
            tenant_id=tenant.id,
        )
        operations_role = await ensure_role(
            session,
            name="HotelOperations",
            display_name="Hotel Operations",
            description="Tenant operations role",
            role_type="hotel",
            is_system=False,
            tenant_id=tenant.id,
        )
        frontdesk_role = await ensure_role(
            session,
            name="HotelFrontdesk",
            display_name="Hotel Frontdesk",
            description="Tenant frontdesk role",
            role_type="hotel",
            is_system=False,
            tenant_id=tenant.id,
        )
        auditor_role = await ensure_role(
            session,
            name="HotelAuditor",
            display_name="Hotel Auditor",
            description="Tenant audit review role",
            role_type="hotel",
            is_system=False,
            tenant_id=tenant.id,
        )

        for code in HOTEL_FINANCE_PERMISSION_CODES:
            perm = hotel_permissions.get(code)
            if perm:
                await ensure_role_permission(session, finance_role.id, perm.id)
        for code in HOTEL_OPERATIONS_PERMISSION_CODES:
            perm = hotel_permissions.get(code)
            if perm:
                await ensure_role_permission(session, operations_role.id, perm.id)
        for code in HOTEL_FRONTDESK_PERMISSION_CODES:
            perm = hotel_permissions.get(code)
            if perm:
                await ensure_role_permission(session, frontdesk_role.id, perm.id)
        for code in HOTEL_AUDITOR_PERMISSION_CODES:
            perm = hotel_permissions.get(code)
            if perm:
                await ensure_role_permission(session, auditor_role.id, perm.id)

        role_map[(tenant_slug, "hotel_finance")] = finance_role
        role_map[(tenant_slug, "hotel_operations")] = operations_role
        role_map[(tenant_slug, "hotel_frontdesk")] = frontdesk_role
        role_map[(tenant_slug, "hotel_auditor")] = auditor_role

    return role_map


async def _seed_users(
    session: AsyncSession,
    base_roles: dict[str, Role],
    tenant_roles: dict[tuple[str, str], Role],
    demo_tenants: dict[str, Tenant],
) -> tuple[dict[str, User], list[dict[str, str]]]:
    users_by_email: dict[str, User] = {}
    credentials: list[dict[str, str]] = []

    for spec in _user_specs():
        tenant = demo_tenants.get(spec.tenant_slug) if spec.tenant_slug else None
        user = await session.scalar(select(User).where(User.email == spec.email))
        if not user:
            user = User(
                email=spec.email,
                username=spec.username,
                password_hash=hash_password(spec.password),
                first_name=spec.first_name,
                last_name=spec.last_name,
                user_type=spec.user_type,
                tenant_id=tenant.id if tenant else None,
                is_active=True,
            )
            session.add(user)
            await session.flush()
        else:
            user.username = spec.username
            user.password_hash = hash_password(spec.password)
            user.first_name = spec.first_name
            user.last_name = spec.last_name
            user.user_type = spec.user_type
            user.tenant_id = tenant.id if tenant else None
            user.domain = tenant.slug if tenant else "platform"
            user.is_active = True
            user.must_reset_password = False
            await session.flush()

        role = base_roles.get(spec.role_key) or tenant_roles[(spec.tenant_slug or "", spec.role_key)]
        await set_user_roles(session, user.id, {role.id})
        await prune_cross_tenant_roles(session, user)

        users_by_email[spec.email] = user
        credentials.append(
            {
                "label": spec.label,
                "email": spec.email,
                "password": spec.password,
                "scope": "platform" if spec.tenant_slug is None else spec.tenant_slug,
                "role": spec.role_key,
            }
        )
    return users_by_email, credentials


async def _seed_rooms(session: AsyncSession, rng: random.Random, tenant: Tenant, room_count: int) -> int:
    for index in range(room_count):
        floor = str((index // 12) + 1)
        number = f"{int(floor):01d}{(index % 12) + 1:02d}"
        room_type = rng.choice(ROOM_TYPES)
        session.add(
            Room(
                tenant_id=tenant.id,
                number=number,
                room_type=room_type,
                floor=floor,
                status=rng.choice(["available", "available", "occupied", "maintenance"]),
                capacity=rng.choice([1, 2, 2, 3, 4, 5]),
                rate_cents=rng.choice([7900, 9900, 12900, 15900, 19900, 24900]),
                currency="USD",
                description=f"{room_type} room at {tenant.name}",
            )
        )
    await session.flush()
    return room_count


async def _seed_guests(session: AsyncSession, rng: random.Random, tenant: Tenant, guest_count: int) -> int:
    now = _utc_now()
    for index in range(guest_count):
        status = rng.choice(GUEST_STATUSES)
        check_in = _random_datetime(rng, now - timedelta(days=120), now + timedelta(days=30))
        if status == "pending":
            check_in = _random_datetime(rng, now + timedelta(days=1), now + timedelta(days=30))
        check_out = check_in + timedelta(days=rng.randint(1, 12))
        if status == "checked_out" and check_out > now:
            check_out = now - timedelta(days=rng.randint(1, 10))
        session.add(
            Guest(
                tenant_id=tenant.id,
                first_name=rng.choice(FIRST_NAMES),
                last_name=rng.choice(LAST_NAMES),
                email=f"guest.{tenant.slug}.{index + 1:03d}@demo-seed.local",
                phone=_random_phone(rng),
                status=status,
                check_in_at=check_in,
                check_out_at=check_out,
                notes=f"Seeded guest profile for {tenant.name}",
            )
        )
    await session.flush()
    return guest_count


async def _seed_incidents(
    session: AsyncSession,
    rng: random.Random,
    tenant: Tenant,
    tenant_users: list[User],
    incident_count: int,
) -> int:
    now = _utc_now()
    for index in range(incident_count):
        status = rng.choice(INCIDENT_STATUSES)
        occurred = _random_datetime(rng, now - timedelta(days=180), now)
        resolved_at = None
        if status == "resolved":
            resolved_at = occurred + timedelta(hours=rng.randint(1, 120))

        session.add(
            Incident(
                tenant_id=tenant.id,
                title=f"{tenant.name} Incident #{index + 1:03d}",
                description=f"Seeded incident for {rng.choice(INCIDENT_CATEGORIES)} workflow validation",
                status=status,
                severity=rng.choice(INCIDENT_SEVERITIES),
                category=rng.choice(INCIDENT_CATEGORIES),
                occurred_at=occurred,
                resolved_at=resolved_at,
                reported_by=rng.choice(tenant_users).id if tenant_users else None,
            )
        )
    await session.flush()
    return incident_count


async def _seed_kiosks(session: AsyncSession, rng: random.Random, tenant: Tenant, kiosk_count: int) -> int:
    now = _utc_now()
    for index in range(kiosk_count):
        status = rng.choice(KIOSK_STATUSES)
        device_id = f"{tenant.slug}-kiosk-{index + 1:03d}-{rng.randint(100, 999)}"
        last_seen = _random_datetime(rng, now - timedelta(days=5), now)
        if status != "active":
            last_seen = _random_datetime(rng, now - timedelta(days=60), now - timedelta(days=2))
        token_seed = f"{tenant.slug}:{device_id}:{rng.random()}".encode("utf-8")
        session.add(
            Kiosk(
                tenant_id=tenant.id,
                name=f"{tenant.name} Kiosk {index + 1:02d}",
                location=f"Floor {rng.randint(1, 8)} - Zone {rng.choice(['A', 'B', 'C'])}",
                status=status,
                device_id=device_id,
                token_hash=hashlib.sha256(token_seed).hexdigest(),
                token_last4=f"{rng.randint(0, 9999):04d}",
                last_seen_at=last_seen,
            )
        )
    await session.flush()
    return kiosk_count


async def _seed_plans(session: AsyncSession) -> list[Plan]:
    plans: list[Plan] = []
    for plan_def in _plan_catalog():
        plan = Plan(
            name=plan_def["name"],
            code=plan_def["code"],
            description=plan_def["description"],
            price_cents=plan_def["price_cents"],
            currency=plan_def["currency"],
            billing_interval=plan_def["billing_interval"],
            is_active=plan_def["is_active"],
        )
        session.add(plan)
        plans.append(plan)
    await session.flush()
    return plans


async def _seed_subscriptions_and_invoices(
    session: AsyncSession,
    rng: random.Random,
    demo_tenants: dict[str, Tenant],
    plans: list[Plan],
) -> tuple[int, int]:
    now = _utc_now()
    subscriptions_total = 0
    invoices_total = 0
    invoice_counter = 1
    run_key = hashlib.sha256(str(now.timestamp()).encode("utf-8")).hexdigest()[:6].upper()

    for tenant in demo_tenants.values():
        for _ in range(12):
            plan = rng.choice(plans)
            status = rng.choice(SUBSCRIPTION_STATUSES)
            start_date = _random_datetime(rng, now - timedelta(days=720), now - timedelta(days=5))
            period_start = _random_datetime(rng, start_date, now)
            period_end = period_start + timedelta(days=30 if "M" in plan.code else 365)
            canceled_at = None
            cancel_at = None
            if status == "canceled":
                canceled_at = period_start + timedelta(days=rng.randint(1, 10))
                cancel_at = canceled_at
            elif status == "past_due":
                cancel_at = period_end + timedelta(days=rng.randint(1, 20))

            subscription = Subscription(
                tenant_id=tenant.id,
                plan_id=plan.id,
                status=status,
                start_date=start_date,
                current_period_start=period_start,
                current_period_end=period_end,
                cancel_at=cancel_at,
                canceled_at=canceled_at,
            )
            session.add(subscription)
            await session.flush()
            subscriptions_total += 1

            invoice_batch = 1 + rng.randint(0, 2)
            for batch_index in range(invoice_batch):
                issued_at = period_start + timedelta(days=min(27, batch_index * 12 + rng.randint(0, 5)))
                due_at = issued_at + timedelta(days=15)
                invoice_status = rng.choice(INVOICE_STATUSES)
                paid_at = None
                if invoice_status == "paid":
                    paid_at = issued_at + timedelta(days=rng.randint(1, 10))
                session.add(
                    Invoice(
                        tenant_id=tenant.id,
                        subscription_id=subscription.id,
                        invoice_number=f"INV-{run_key}-{invoice_counter:06d}",
                        status=invoice_status,
                        amount_cents=max(3000, plan.price_cents + rng.randint(-1200, 4200)),
                        currency="USD",
                        issued_at=issued_at,
                        due_at=due_at,
                        paid_at=paid_at,
                        notes=f"Seeded invoice for {tenant.name}",
                    )
                )
                invoice_counter += 1
                invoices_total += 1

    await session.flush()
    return subscriptions_total, invoices_total


async def _seed_helpdesk(
    session: AsyncSession,
    rng: random.Random,
    demo_tenants: dict[str, Tenant],
    users_by_email: dict[str, User],
) -> int:
    now = _utc_now()
    total = 0

    platform_assignees = [
        users_by_email[email]
        for email in ("support@demo.com", "auditor@demo.com", "admin@demo.com")
        if email in users_by_email
    ]

    for index in range(20):
        status = rng.choice(HELPDESK_STATUSES)
        closed_at = None
        if status in {"closed", "resolved"}:
            closed_at = _random_datetime(rng, now - timedelta(days=40), now)
        session.add(
            HelpdeskTicket(
                tenant_id=None,
                requester_name=f"Platform Requester {index + 1:02d}",
                requester_email=f"platform.requester{index + 1:02d}@demo-seed.local",
                subject=f"Platform Helpdesk Ticket #{index + 1:02d}",
                description="Seeded platform support ticket for admin helpdesk workflows.",
                status=status,
                priority=rng.choice(HELPDESK_PRIORITIES),
                assigned_to=rng.choice(platform_assignees).id if platform_assignees else None,
                closed_at=closed_at,
            )
        )
        total += 1

    for tenant in demo_tenants.values():
        tenant_users = [user for user in users_by_email.values() if user.tenant_id == tenant.id]
        for index in range(10):
            status = rng.choice(HELPDESK_STATUSES)
            closed_at = None
            if status in {"closed", "resolved"}:
                closed_at = _random_datetime(rng, now - timedelta(days=30), now)
            session.add(
                HelpdeskTicket(
                    tenant_id=tenant.id,
                    requester_name=f"{tenant.name} Requester {index + 1:02d}",
                    requester_email=f"{tenant.slug}.requester{index + 1:02d}@demo-seed.local",
                    subject=f"{tenant.name} Ticket #{index + 1:02d}",
                    description=f"Seeded tenant ticket for {tenant.slug} workflows.",
                    status=status,
                    priority=rng.choice(HELPDESK_PRIORITIES),
                    assigned_to=rng.choice(tenant_users).id if tenant_users else None,
                    closed_at=closed_at,
                )
            )
            total += 1

    await session.flush()
    return total


async def _seed_audit_logs(
    session: AsyncSession,
    rng: random.Random,
    demo_tenants: dict[str, Tenant],
    users_by_email: dict[str, User],
) -> int:
    total = 0
    now = _utc_now()

    platform_users = [users_by_email[email] for email in SEED_PLATFORM_EMAILS if email in users_by_email]
    platform_actions = [
        "admin.hotels.list",
        "admin.subscriptions.list",
        "admin.reports.export",
        "admin.audit.read",
        "admin.users.update",
    ]
    for _ in range(40):
        actor = rng.choice(platform_users) if platform_users else None
        session.add(
            AuditLog(
                tenant_id=None,
                actor_user_id=actor.id if actor else None,
                acting_as_user_id=None,
                action=rng.choice(platform_actions),
                resource_type=rng.choice(["hotels", "subscriptions", "reports", "users", "audit"]),
                metadata_json={"source": "seed", "scope": "platform"},
                ip_address=_random_ip(rng, internal=False),
                user_agent="seed-script/platform",
                created_at=_random_datetime(rng, now - timedelta(days=90), now),
            )
        )
        total += 1

    tenant_actions = [
        "hotel.rooms.create",
        "hotel.rooms.update",
        "hotel.guests.checkin",
        "hotel.incidents.create",
        "hotel.reports.read",
        "hotel.audit.read",
    ]
    for tenant in demo_tenants.values():
        tenant_users = [user for user in users_by_email.values() if user.tenant_id == tenant.id]
        for _ in range(35):
            actor = rng.choice(tenant_users) if tenant_users else None
            session.add(
                AuditLog(
                    tenant_id=tenant.id,
                    actor_user_id=actor.id if actor else None,
                    acting_as_user_id=None,
                    action=rng.choice(tenant_actions),
                    resource_type=rng.choice(["rooms", "guests", "incidents", "reports"]),
                    metadata_json={"source": "seed", "tenant_slug": tenant.slug},
                    ip_address=_random_ip(rng, internal=True),
                    user_agent=f"seed-script/{tenant.slug}",
                    created_at=_random_datetime(rng, now - timedelta(days=90), now),
                )
            )
            total += 1

    await session.flush()
    return total


async def _seed_report_exports(
    session: AsyncSession,
    rng: random.Random,
    demo_tenants: dict[str, Tenant],
    users_by_email: dict[str, User],
) -> int:
    total = 0
    now = _utc_now()

    platform_user = users_by_email.get("admin@demo.com")
    for report_code in REPORT_CODES_ADMIN:
        session.add(
            ReportExport(
                report_code=report_code,
                scope="admin",
                export_format=rng.choice(["csv", "excel", "pdf"]),
                status="pending",
                requested_by=platform_user.id if platform_user else None,
                tenant_id=None,
                filters={
                    "date_from": (now - timedelta(days=30)).isoformat(),
                    "date_to": now.isoformat(),
                    "status": None,
                    "sort_by": "created_at",
                    "sort_order": "desc",
                },
            )
        )
        total += 1

    for tenant_slug in ("hotel-a", "hotel-b"):
        tenant = demo_tenants[tenant_slug]
        tenant_user = next((user for user in users_by_email.values() if user.tenant_id == tenant.id), None)
        for report_code in REPORT_CODES_HOTEL:
            is_failed = rng.random() < 0.2
            session.add(
                ReportExport(
                    report_code=report_code,
                    scope="hotel",
                    export_format=rng.choice(["csv", "excel", "pdf"]),
                    status="failed" if is_failed else rng.choice(["pending", "processing"]),
                    requested_by=tenant_user.id if tenant_user else None,
                    tenant_id=tenant.id,
                    filters={
                        "date_from": (now - timedelta(days=45)).isoformat(),
                        "date_to": now.isoformat(),
                        "status": None,
                        "sort_by": "status",
                        "sort_order": "asc",
                    },
                    error_message="Simulated export failure" if is_failed else None,
                    completed_at=now if is_failed else None,
                )
            )
            total += 1

    await session.flush()
    return total


async def _count_by_tenant(session: AsyncSession, model, tenant_id) -> int:
    stmt = select(func.count()).select_from(model).where(model.tenant_id == tenant_id)
    return int(await session.scalar(stmt) or 0)


async def _build_summary(
    session: AsyncSession,
    run_id: str,
    profile: str,
    demo_tenants: dict[str, Tenant],
    credentials: list[dict[str, str]],
) -> dict[str, Any]:
    hotel_counts: dict[str, dict[str, int | str]] = {}
    for slug, tenant in demo_tenants.items():
        hotel_counts[slug] = {
            "tenant_name": tenant.name,
            "users": await _count_by_tenant(session, User, tenant.id),
            "rooms": await _count_by_tenant(session, Room, tenant.id),
            "guests": await _count_by_tenant(session, Guest, tenant.id),
            "incidents": await _count_by_tenant(session, Incident, tenant.id),
            "kiosks": await _count_by_tenant(session, Kiosk, tenant.id),
            "subscriptions": await _count_by_tenant(session, Subscription, tenant.id),
            "invoices": await _count_by_tenant(session, Invoice, tenant.id),
            "helpdesk": await _count_by_tenant(session, HelpdeskTicket, tenant.id),
            "audit_logs": await _count_by_tenant(session, AuditLog, tenant.id),
        }

    platform_users = int(
        await session.scalar(select(func.count()).select_from(User).where(User.user_type == "platform")) or 0
    )
    registry_hotels = int(
        await session.scalar(select(func.count()).select_from(Tenant).where(Tenant.slug.like("registry-seed-%"))) or 0
    )

    return {
        "run_id": run_id,
        "profile": profile,
        "platform_users": platform_users,
        "registry_hotels": registry_hotels,
        "hotels": hotel_counts,
        "credentials": credentials,
    }


async def seed_initial_data(
    session: AsyncSession,
    *,
    seed_profile: str | None = None,
    run_id: str | None = None,
    replace_target: bool | None = None,
) -> dict[str, Any]:
    profile = seed_profile or settings.seed_profile
    active_run_id = _resolve_run_id(run_id)
    rng = _rng_from_run_id(active_run_id)
    should_replace = settings.seed_replace_target if replace_target is None else replace_target

    admin_permissions, hotel_permissions = await _seed_permissions(session)
    if should_replace:
        await _replace_target_dataset(session)

    base_roles = await _seed_base_roles(session, admin_permissions, hotel_permissions)
    demo_tenants, _registry_only = await _seed_tenants(session, rng)
    tenant_roles = await _seed_tenant_roles(session, hotel_permissions, demo_tenants)
    users_by_email, credentials = await _seed_users(session, base_roles, tenant_roles, demo_tenants)

    users_by_tenant_slug = {
        slug: [user for user in users_by_email.values() if user.tenant_id == tenant.id]
        for slug, tenant in demo_tenants.items()
    }

    for spec in DEMO_HOTELS:
        tenant = demo_tenants[spec.slug]
        room_count = rng.randint(24, 72)
        guest_count = spec.guest_count if isinstance(spec.guest_count, int) else rng.randint(*spec.guest_count)
        incident_count = rng.randint(16, 56)
        kiosk_count = rng.randint(8, 16)

        await _seed_rooms(session, rng, tenant, room_count)
        await _seed_guests(session, rng, tenant, guest_count)
        await _seed_incidents(session, rng, tenant, users_by_tenant_slug[spec.slug], incident_count)
        await _seed_kiosks(session, rng, tenant, kiosk_count)

    plans = await _seed_plans(session)
    await _seed_subscriptions_and_invoices(session, rng, demo_tenants, plans)
    await _seed_helpdesk(session, rng, demo_tenants, users_by_email)
    await _seed_audit_logs(session, rng, demo_tenants, users_by_email)
    await _seed_report_exports(session, rng, demo_tenants, users_by_email)

    await session.commit()
    summary = await _build_summary(session, active_run_id, profile, demo_tenants, credentials)
    await session.commit()
    return summary

