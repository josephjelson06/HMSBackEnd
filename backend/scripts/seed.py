import asyncio
import hashlib
import random
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.audit import AuditLog, ImpersonationSession
from app.models.guest import Guest
from app.models.helpdesk_ticket import HelpdeskTicket
from app.models.hotel_setting import HotelSetting
from app.models.incident import Incident
from app.models.invoice import Invoice
from app.models.kiosk import Kiosk
from app.models.plan import Plan
from app.models.platform_setting import PlatformSetting
from app.models.rbac import Permission, Role, RolePermission, UserRole
from app.models.report_export import ReportExport
from app.models.revenue_rate import RevenueRate
from app.models.room import Room
from app.models.subscription import Subscription
from app.models.tenant import Tenant
from app.models.token import RefreshToken, RefreshTokenFamily
from app.models.user import User


TENANTS = [
    {"name": "Grand Hotel", "slug": "grand-hotel", "tier": "enterprise"},
    {"name": "Seaside Resort", "slug": "seaside-resort", "tier": "professional"},
    {"name": "Mountain Lodge", "slug": "mountain-lodge", "tier": "basic"},
]

ROOM_TYPES = ["single", "double", "suite", "deluxe"]
ROOM_RATE_CENTS = {
    "single": 9900,
    "double": 12900,
    "suite": 19900,
    "deluxe": 24900,
}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _token_hash(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


async def _reset_seed_targets(session: AsyncSession) -> None:
    # Child tables first to avoid FK violations.
    for model in (
        UserRole,
        RolePermission,
        RefreshToken,
        ImpersonationSession,
        RefreshTokenFamily,
        ReportExport,
        RevenueRate,
        AuditLog,
        Invoice,
        Subscription,
        HelpdeskTicket,
        Incident,
        Guest,
        Room,
        Kiosk,
        HotelSetting,
        PlatformSetting,
        User,
        Role,
        Permission,
        Plan,
        Tenant,
    ):
        await session.execute(delete(model))
    await session.commit()


def _permission_seed() -> list[dict[str, str]]:
    return [
        {
            "code": "admin:*:*",
            "name": "Admin Wildcard",
            "description": "All admin permissions",
            "scope": "admin",
            "resource": "*",
            "action": "*",
        },
        {
            "code": "hotel:*:*",
            "name": "Hotel Wildcard",
            "description": "All hotel permissions",
            "scope": "hotel",
            "resource": "*",
            "action": "*",
        },
        {
            "code": "hotel:dashboard:read",
            "name": "Hotel Dashboard Read",
            "description": "Read hotel dashboard",
            "scope": "hotel",
            "resource": "dashboard",
            "action": "read",
        },
        {
            "code": "hotel:guests:read",
            "name": "Hotel Guests Read",
            "description": "Read guests",
            "scope": "hotel",
            "resource": "guests",
            "action": "read",
        },
        {
            "code": "hotel:guests:create",
            "name": "Hotel Guests Create",
            "description": "Create guests",
            "scope": "hotel",
            "resource": "guests",
            "action": "create",
        },
        {
            "code": "hotel:guests:update",
            "name": "Hotel Guests Update",
            "description": "Update guests",
            "scope": "hotel",
            "resource": "guests",
            "action": "update",
        },
        {
            "code": "hotel:rooms:read",
            "name": "Hotel Rooms Read",
            "description": "Read rooms",
            "scope": "hotel",
            "resource": "rooms",
            "action": "read",
        },
        {
            "code": "hotel:rooms:update",
            "name": "Hotel Rooms Update",
            "description": "Update rooms",
            "scope": "hotel",
            "resource": "rooms",
            "action": "update",
        },
        {
            "code": "hotel:support:read",
            "name": "Hotel Support Read",
            "description": "Read support tickets",
            "scope": "hotel",
            "resource": "support",
            "action": "read",
        },
        {
            "code": "hotel:support:create",
            "name": "Hotel Support Create",
            "description": "Create support tickets",
            "scope": "hotel",
            "resource": "support",
            "action": "create",
        },
        {
            "code": "hotel:profile:read",
            "name": "Hotel Profile Read",
            "description": "Read hotel profile",
            "scope": "hotel",
            "resource": "profile",
            "action": "read",
        },
        {
            "code": "hotel:profile:update",
            "name": "Hotel Profile Update",
            "description": "Update hotel profile",
            "scope": "hotel",
            "resource": "profile",
            "action": "update",
        },
    ]


async def _seed_permissions(session: AsyncSession) -> dict[str, Permission]:
    permissions: dict[str, Permission] = {}
    for item in _permission_seed():
        permission = Permission(**item)
        session.add(permission)
        permissions[permission.code] = permission
    await session.flush()
    return permissions


async def _seed_roles(
    session: AsyncSession,
    permissions: dict[str, Permission],
    tenants: list[Tenant],
) -> dict[str, Role]:
    role_map: dict[str, Role] = {}

    platform_admin = Role(
        name="SuperAdmin",
        display_name="Super Admin",
        description="Platform super admin",
        role_type="admin",
        is_system=True,
        tenant_id=None,
    )
    session.add(platform_admin)
    await session.flush()
    role_map["platform:super_admin"] = platform_admin
    session.add(RolePermission(role_id=platform_admin.id, permission_id=permissions["admin:*:*"].id))

    for tenant in tenants:
        admin_role = Role(
            name="HotelAdmin",
            display_name="Hotel Admin",
            description=f"Admin role for {tenant.name}",
            role_type="hotel",
            is_system=False,
            tenant_id=tenant.id,
        )
        manager_role = Role(
            name="HotelManager",
            display_name="Hotel Manager",
            description=f"Manager role for {tenant.name}",
            role_type="hotel",
            is_system=False,
            tenant_id=tenant.id,
        )
        front_desk_role = Role(
            name="FrontDesk",
            display_name="Front Desk",
            description=f"Front desk role for {tenant.name}",
            role_type="hotel",
            is_system=False,
            tenant_id=tenant.id,
        )
        session.add_all([admin_role, manager_role, front_desk_role])
        await session.flush()

        role_map[f"{tenant.slug}:admin"] = admin_role
        role_map[f"{tenant.slug}:manager"] = manager_role
        role_map[f"{tenant.slug}:front_desk"] = front_desk_role

        session.add(RolePermission(role_id=admin_role.id, permission_id=permissions["hotel:*:*"].id))
        session.add(RolePermission(role_id=manager_role.id, permission_id=permissions["hotel:*:*"].id))
        for code in (
            "hotel:dashboard:read",
            "hotel:guests:read",
            "hotel:guests:create",
            "hotel:guests:update",
            "hotel:rooms:read",
            "hotel:rooms:update",
            "hotel:support:read",
            "hotel:support:create",
            "hotel:profile:read",
            "hotel:profile:update",
        ):
            session.add(
                RolePermission(role_id=front_desk_role.id, permission_id=permissions[code].id)
            )

    await session.flush()
    return role_map


async def _seed_users(
    session: AsyncSession,
    tenants: list[Tenant],
    roles: dict[str, Role],
) -> dict[str, User]:
    users: dict[str, User] = {}

    admin_user = User(
        email="admin@example.com",
        username="admin",
        password_hash=hash_password("admin123"),
        first_name="System",
        last_name="Admin",
        user_type="platform",
        domain="platform",
        tenant_id=None,
        is_active=True,
    )
    session.add(admin_user)
    await session.flush()
    session.add(UserRole(user_id=admin_user.id, role_id=roles["platform:super_admin"].id))
    users["admin@example.com"] = admin_user

    for tenant in tenants:
        tenant_prefix = tenant.slug.replace("-", ".")
        manager = User(
            email=f"{tenant_prefix}.manager@example.com",
            username="manager",
            password_hash=hash_password("manager123"),
            first_name=tenant.name.split()[0],
            last_name="Manager",
            user_type="hotel",
            domain=tenant.slug,
            tenant_id=tenant.id,
            is_active=True,
        )
        front_desk = User(
            email=f"{tenant_prefix}.frontdesk@example.com",
            username="frontdesk",
            password_hash=hash_password("frontdesk123"),
            first_name=tenant.name.split()[0],
            last_name="Frontdesk",
            user_type="hotel",
            domain=tenant.slug,
            tenant_id=tenant.id,
            is_active=True,
        )
        session.add_all([manager, front_desk])
        await session.flush()

        session.add(
            UserRole(
                user_id=manager.id,
                role_id=roles[f"{tenant.slug}:manager"].id,
                assigned_by=admin_user.id,
            )
        )
        session.add(
            UserRole(
                user_id=front_desk.id,
                role_id=roles[f"{tenant.slug}:front_desk"].id,
                assigned_by=admin_user.id,
            )
        )

        users[manager.email] = manager
        users[front_desk.email] = front_desk

    await session.flush()
    return users


async def _seed_rooms(session: AsyncSession, tenant: Tenant) -> list[Room]:
    rooms: list[Room] = []
    for index in range(15):
        room_type = ROOM_TYPES[index % len(ROOM_TYPES)]
        room_number = f"{(index // 5) + 1}{(index % 5) + 1:02d}"
        room = Room(
            tenant_id=tenant.id,
            number=room_number,
            room_type=room_type,
            floor=str((index // 5) + 1),
            status="available" if index % 4 else "occupied",
            capacity=2 if room_type in {"single", "double"} else 4,
            rate_cents=ROOM_RATE_CENTS[room_type],
            currency="USD",
            description=f"{room_type.title()} room",
            building="Main",
            is_dnd=False,
            has_incident=False,
            housekeeper=f"HK-{tenant.slug[:2].upper()}-{index + 1:02d}",
        )
        session.add(room)
        rooms.append(room)
    await session.flush()
    return rooms


async def _seed_guests(
    session: AsyncSession,
    rng: random.Random,
    tenant: Tenant,
    rooms: list[Room],
) -> None:
    now = _utc_now()
    for index in range(25):
        room = rooms[index % len(rooms)]
        status = ["active", "checked_out", "pending"][index % 3]
        check_in_at = now - timedelta(days=rng.randint(0, 12))
        check_out_at = check_in_at + timedelta(days=rng.randint(1, 5))
        guest = Guest(
            tenant_id=tenant.id,
            first_name=f"Guest{index + 1:02d}",
            last_name=tenant.slug.split("-")[0].title(),
            email=f"{tenant.slug}.guest{index + 1:02d}@example.com",
            phone=f"+1-555-01{index:02d}",
            status=status,
            check_in_at=check_in_at if status != "pending" else None,
            check_out_at=check_out_at if status == "checked_out" else None,
            notes="Seed guest profile",
            booking_id=f"BK-{tenant.slug[:3].upper()}-{index + 1:04d}",
            room_number=room.number,
            room_type=room.room_type,
            nationality="US",
            passport_number=f"P{tenant.slug[:2].upper()}{index + 1:06d}",
            dob=date(1985 + (index % 20), (index % 12) + 1, ((index % 27) + 1)),
            address=f"{index + 1} Seed Street",
            balance=0 if status == "checked_out" else rng.randint(0, 50000),
            room_rate=room.rate_cents,
            total_charges=rng.randint(15000, 120000),
            total_paid=rng.randint(10000, 100000),
            payment_method_last4=f"{rng.randint(1000, 9999)}",
            source=["walk-in", "booking.com", "expedia"][index % 3],
            loyalty_tier=["bronze", "silver", "gold"][index % 3],
            marketing_opt_in=(index % 2 == 0),
            actual_check_in=check_in_at if status != "pending" else None,
            actual_check_out=check_out_at if status == "checked_out" else None,
            created_by_name="Front Desk",
            currency="USD",
        )
        session.add(guest)
    await session.flush()


async def _seed_incidents(
    session: AsyncSession,
    tenant: Tenant,
    manager: User,
) -> None:
    now = _utc_now()
    for index in range(5):
        occurred = now - timedelta(days=7 - index, hours=index * 2)
        incident = Incident(
            tenant_id=tenant.id,
            title=f"Incident {index + 1}",
            description="Seed incident entry",
            status=["open", "in_progress", "resolved", "open", "resolved"][index],
            severity=["low", "medium", "high", "medium", "high"][index],
            category=["maintenance", "safety", "security", "billing", "service"][index],
            occurred_at=occurred,
            resolved_at=occurred + timedelta(hours=6) if index in {2, 4} else None,
            reported_by=manager.id,
        )
        session.add(incident)
    await session.flush()


async def _seed_helpdesk(
    session: AsyncSession,
    tenant: Tenant,
    manager: User,
) -> None:
    now = _utc_now()
    for index in range(5):
        status_value = ["open", "in_progress", "resolved", "closed", "open"][index]
        ticket = HelpdeskTicket(
            tenant_id=tenant.id,
            requester_name=f"{tenant.name} Staff {index + 1}",
            requester_email=f"{tenant.slug}.support{index + 1}@example.com",
            subject=f"{tenant.name} Ticket {index + 1}",
            description="Seed helpdesk ticket",
            status=status_value,
            priority=["normal", "high", "urgent", "low", "normal"][index],
            assigned_to=manager.id,
            closed_at=(now - timedelta(days=index)) if status_value == "closed" else None,
        )
        session.add(ticket)
    await session.flush()


async def _seed_kiosks(session: AsyncSession, tenants: list[Tenant]) -> None:
    distribution = [4, 3, 3]
    now = _utc_now()
    for tenant, count in zip(tenants, distribution, strict=True):
        for index in range(count):
            token = f"{tenant.slug}-kiosk-{index + 1:02d}"
            kiosk = Kiosk(
                tenant_id=tenant.id,
                name=f"{tenant.name} Kiosk {index + 1}",
                location=f"Lobby {index + 1}",
                status="active" if index % 3 else "offline",
                device_id=f"{tenant.slug}-device-{index + 1:02d}",
                token_hash=_token_hash(token),
                token_last4=token[-4:],
                last_seen_at=now - timedelta(hours=(index + 1) * 3),
                signal=max(10, 95 - index * 8),
                battery=max(15, 90 - index * 9),
                paper=max(20, 85 - index * 6),
                firmware=f"1.0.{index}",
                update_available=(index % 2 == 0),
            )
            session.add(kiosk)
    await session.flush()


async def _seed_plans(session: AsyncSession) -> list[Plan]:
    plans = [
        Plan(
            name="Basic",
            code="BASIC",
            description="Basic plan",
            price_cents=9900,
            currency="USD",
            billing_interval="monthly",
            is_active=True,
        ),
        Plan(
            name="Professional",
            code="PROFESSIONAL",
            description="Professional plan",
            price_cents=19900,
            currency="USD",
            billing_interval="monthly",
            is_active=True,
        ),
        Plan(
            name="Enterprise",
            code="ENTERPRISE",
            description="Enterprise plan",
            price_cents=39900,
            currency="USD",
            billing_interval="monthly",
            is_active=True,
        ),
    ]
    session.add_all(plans)
    await session.flush()
    return plans


async def _seed_subscriptions_and_invoices(
    session: AsyncSession,
    tenants: list[Tenant],
    plans: list[Plan],
) -> None:
    now = _utc_now()
    for idx, tenant in enumerate(tenants):
        plan = plans[idx % len(plans)]
        subscription = Subscription(
            tenant_id=tenant.id,
            plan_id=plan.id,
            status="active",
            start_date=now - timedelta(days=30),
            current_period_start=now - timedelta(days=2),
            current_period_end=now + timedelta(days=28),
            auto_renew=True,
        )
        session.add(subscription)
        await session.flush()

        for invoice_index in range(3):
            status_value = ["paid", "issued", "overdue"][invoice_index]
            issued_at = now - timedelta(days=(invoice_index + 1) * 10)
            due_at = issued_at + timedelta(days=7)
            paid_at = issued_at + timedelta(days=2) if status_value == "paid" else None
            invoice = Invoice(
                tenant_id=tenant.id,
                subscription_id=subscription.id,
                invoice_number=f"INV-{tenant.slug.replace('-', '').upper()}-{invoice_index + 1:03d}",
                status=status_value,
                amount_cents=plan.price_cents,
                currency="USD",
                issued_at=issued_at,
                due_at=due_at,
                paid_at=paid_at,
                notes=f"Seed invoice {invoice_index + 1}",
            )
            session.add(invoice)
    await session.flush()


async def _seed_revenue_rates(
    session: AsyncSession,
    rng: random.Random,
    tenants: list[Tenant],
) -> None:
    start = date.today()
    for tenant in tenants:
        for day_offset in range(30):
            target_date = start + timedelta(days=day_offset)
            weekend = target_date.weekday() in (4, 5)
            for room_type in ROOM_TYPES:
                base = ROOM_RATE_CENTS[room_type]
                adjustment = rng.randint(-700, 900)
                weekend_boost = 1200 if weekend else 0
                rate = max(5000, base + adjustment + weekend_boost)
                session.add(
                    RevenueRate(
                        tenant_id=tenant.id,
                        room_type=room_type,
                        date=target_date,
                        rate_cents=rate,
                        is_blocked=False,
                    )
                )
    await session.flush()


async def _seed_settings(
    session: AsyncSession,
    tenants: list[Tenant],
    admin_user: User,
    managers_by_tenant: dict[uuid.UUID, User],
) -> None:
    platform_settings = [
        ("platform_name", "PartByPart HMS", "Platform display name"),
        ("support_email", "support@example.com", "Support mailbox"),
        ("default_currency", "USD", "Default money currency"),
        ("maintenance_mode", False, "Maintenance flag"),
        ("onboarding_enabled", True, "Enable onboarding flows"),
    ]
    for key, value, description in platform_settings:
        session.add(
            PlatformSetting(
                key=key,
                value=value,
                description=description,
                updated_by=admin_user.id,
            )
        )

    for tenant in tenants:
        manager = managers_by_tenant[tenant.id]
        session.add(
            HotelSetting(
                tenant_id=tenant.id,
                key="timezone",
                value="America/New_York",
                description="Hotel timezone",
                updated_by=manager.id,
            )
        )
        session.add(
            HotelSetting(
                tenant_id=tenant.id,
                key="check_in_time",
                value="15:00",
                description="Default check-in time",
                updated_by=manager.id,
            )
        )
        session.add(
            HotelSetting(
                tenant_id=tenant.id,
                key="check_out_time",
                value="11:00",
                description="Default check-out time",
                updated_by=manager.id,
            )
        )
    await session.flush()


async def _seed_audit_logs(
    session: AsyncSession,
    rng: random.Random,
    tenants: list[Tenant],
    users: list[User],
) -> None:
    now = _utc_now()
    actions = [
        "auth.login",
        "hotel.rooms.update",
        "hotel.guests.create",
        "hotel.incidents.create",
        "hotel.helpdesk.update",
        "admin.reports.export",
        "admin.settings.update",
        "hotel.revenue.bulk_update",
    ]
    resource_types = ["users", "rooms", "guests", "incidents", "helpdesk", "reports", "settings", "revenue"]

    for index in range(50):
        tenant = tenants[index % len(tenants)] if index % 4 else None
        eligible_users = [u for u in users if tenant is None or u.tenant_id == tenant.id] or users
        actor = rng.choice(eligible_users)
        action = actions[index % len(actions)]
        session.add(
            AuditLog(
                tenant_id=tenant.id if tenant else None,
                actor_user_id=actor.id,
                acting_as_user_id=None,
                action=action,
                resource_type=resource_types[index % len(resource_types)],
                resource_id=uuid.uuid4(),
                metadata_json={"source": "scripts/seed.py", "index": index + 1},
                ip_address=f"10.0.{(index % 20) + 1}.{(index % 200) + 1}",
                user_agent="seed-script",
                created_at=now - timedelta(hours=index),
            )
        )
    await session.flush()


async def _count(session: AsyncSession, model) -> int:
    result = await session.execute(select(func.count()).select_from(model))
    return int(result.scalar_one())


async def _print_summary(session: AsyncSession) -> None:
    summary = {
        "tenants": await _count(session, Tenant),
        "users": await _count(session, User),
        "roles": await _count(session, Role),
        "rooms": await _count(session, Room),
        "guests": await _count(session, Guest),
        "incidents": await _count(session, Incident),
        "helpdesk_tickets": await _count(session, HelpdeskTicket),
        "plans": await _count(session, Plan),
        "subscriptions": await _count(session, Subscription),
        "invoices": await _count(session, Invoice),
        "kiosks": await _count(session, Kiosk),
        "audit_logs": await _count(session, AuditLog),
        "revenue_rates": await _count(session, RevenueRate),
        "platform_settings": await _count(session, PlatformSetting),
        "hotel_settings": await _count(session, HotelSetting),
    }
    print("Seed complete:")
    for key, value in summary.items():
        print(f"  - {key}: {value}")
    print("Admin login: admin@example.com / admin123")


async def seed() -> None:
    rng = random.Random(42)
    async with AsyncSessionLocal() as session:
        await _reset_seed_targets(session)

        tenants = []
        for seed in TENANTS:
            tenant = Tenant(
                name=seed["name"],
                slug=seed["slug"],
                status="active",
                subscription_tier=seed["tier"],
                owner_name=f"{seed['name']} Owner",
                email=f"contact@{seed['slug'].replace('-', '')}.example.com",
                mobile="+1-555-0101",
                address=f"{seed['name']} Address",
                gstin=f"GST{seed['slug'].replace('-', '').upper()[:10]}",
            )
            session.add(tenant)
            tenants.append(tenant)
        await session.flush()

        permissions = await _seed_permissions(session)
        roles = await _seed_roles(session, permissions, tenants)
        users_by_email = await _seed_users(session, tenants, roles)
        users = list(users_by_email.values())
        admin_user = users_by_email["admin@example.com"]

        managers_by_tenant: dict[uuid.UUID, User] = {}
        rooms_by_tenant: dict[uuid.UUID, list[Room]] = {}
        for tenant in tenants:
            manager_email = f"{tenant.slug.replace('-', '.')}.manager@example.com"
            manager = users_by_email[manager_email]
            managers_by_tenant[tenant.id] = manager
            rooms = await _seed_rooms(session, tenant)
            rooms_by_tenant[tenant.id] = rooms
            await _seed_guests(session, rng, tenant, rooms)
            await _seed_incidents(session, tenant, manager)
            await _seed_helpdesk(session, tenant, manager)

        await _seed_kiosks(session, tenants)
        plans = await _seed_plans(session)
        await _seed_subscriptions_and_invoices(session, tenants, plans)
        await _seed_revenue_rates(session, rng, tenants)
        await _seed_settings(session, tenants, admin_user, managers_by_tenant)
        await _seed_audit_logs(session, rng, tenants, users)

        await session.commit()
        await _print_summary(session)


if __name__ == "__main__":
    asyncio.run(seed())
