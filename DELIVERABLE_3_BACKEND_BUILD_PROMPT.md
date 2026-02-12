# DELIVERABLE 3: BACKEND BUILD PROMPT

> **Audience**: Codex (or any AI code-gen agent) building the FastAPI backend.
> **Reference**: `DELIVERABLE_2_UNIFIED_CONTRACT.md` for ALL endpoint shapes.
> **Reference**: `DELIVERABLE_1_GAP_ANALYSIS.md` for what must change.

---

## ROLE

You are a backend engineer building a FastAPI + PostgreSQL REST API for a multi-tenant Hotel Management SaaS platform. The backend already has ~122 working endpoints. Your job is to **close the gaps** identified in the gap analysis while preserving all existing functionality.

---

## ARCHITECTURE RULES

1. **Module structure**: The codebase follows `src/modules/{domain}/` where each domain has `router.py`, `schemas.py`, `service.py`, `models.py`.
2. **Auth**: JWT-based with HTTP-only cookies. Access tokens (HS256, 15 min), refresh tokens (opaque, 7 days), CSRF double-submit pattern. Never break `get_current_user` dependency.
3. **Multi-tenancy**: Hotel-scoped endpoints filter by `tenant_id` extracted from the JWT. Admin endpoints are platform-wide.
4. **Pagination**: All list endpoints must return `{ items: T[], pagination: { page, limit, total } }`. Use `page: int = 1` and `limit: int = 20` query params.
5. **Audit logging**: All mutating operations (POST/PUT/DELETE) must create an audit log entry via the existing `audit_service.create()`.
6. **CORS**: Set allowed origins to `["http://localhost:3000"]` for development.
7. **Error responses**: Return `{ "detail": string }` for all errors. Use proper HTTP status codes (400, 401, 403, 404, 409, 422, 500).

---

## TASK 1: DATABASE MIGRATIONS

Create Alembic migrations for the following schema changes. Run them in order.

### 1a. Modify `tenants` table

Add columns:

- `owner_name` VARCHAR(255) NULLABLE
- `email` VARCHAR(255) NULLABLE
- `mobile` VARCHAR(50) NULLABLE
- `address` TEXT NULLABLE
- `gstin` VARCHAR(20) NULLABLE

### 1b. Modify `kiosks` table

Add columns:

- `signal` INTEGER NULLABLE (0-100 percentage)
- `battery` INTEGER NULLABLE (0-100 percentage)
- `paper` INTEGER NULLABLE (0-100 percentage)
- `firmware` VARCHAR(50) NULLABLE
- `update_available` BOOLEAN DEFAULT false

### 1c. Modify `subscriptions` table

Add column:

- `auto_renew` BOOLEAN DEFAULT true

### 1d. Modify `rooms` table

Add columns:

- `building` VARCHAR(100) NULLABLE
- `is_dnd` BOOLEAN DEFAULT false
- `has_incident` BOOLEAN DEFAULT false
- `maintenance_note` TEXT NULLABLE
- `maintenance_eta` TIMESTAMP NULLABLE
- `housekeeper` VARCHAR(255) NULLABLE

### 1e. Modify `guests` table

Add columns:

- `booking_id` VARCHAR(100) NULLABLE
- `room_number` VARCHAR(20) NULLABLE
- `room_type` VARCHAR(50) NULLABLE
- `nationality` VARCHAR(100) NULLABLE
- `passport_number` VARCHAR(50) NULLABLE
- `dob` DATE NULLABLE
- `address` TEXT NULLABLE
- `balance` INTEGER DEFAULT 0 (cents)
- `room_rate` INTEGER NULLABLE (cents)
- `total_charges` INTEGER DEFAULT 0 (cents)
- `total_paid` INTEGER DEFAULT 0 (cents)
- `payment_method_last4` VARCHAR(4) NULLABLE
- `source` VARCHAR(50) NULLABLE (e.g., "walk-in", "booking.com")
- `loyalty_tier` VARCHAR(50) NULLABLE
- `marketing_opt_in` BOOLEAN DEFAULT false
- `actual_check_in` TIMESTAMP NULLABLE
- `actual_check_out` TIMESTAMP NULLABLE
- `created_by_name` VARCHAR(255) NULLABLE
- `currency` VARCHAR(3) DEFAULT 'USD'

### 1f. Create `revenue_rates` table

```sql
CREATE TABLE revenue_rates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  room_type VARCHAR(50) NOT NULL,
  date DATE NOT NULL,
  rate_cents INTEGER NOT NULL,
  is_blocked BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT now(),
  updated_at TIMESTAMP DEFAULT now(),
  UNIQUE(tenant_id, room_type, date)
);
CREATE INDEX idx_revenue_rates_tenant_date ON revenue_rates(tenant_id, date);
```

---

## TASK 2: UPDATE EXISTING SCHEMAS

For every model/schema file affected by the table changes above, update:

- The SQLAlchemy model to include the new columns.
- The Pydantic `Out` schema to include the new fields as optional.
- The Pydantic `Create`/`Update` schemas to accept the new fields.

Affected schemas:

- `HotelOut`, `HotelCreate`, `HotelUpdate` → add `owner_name`, `email`, `mobile`, `address`, `gstin`, `plan_name`, `kiosks_count`, `mrr_cents`
- `KioskOut` → add `signal`, `battery`, `paper`, `firmware`, `update_available`
- `AdminSubscriptionOut` → add `auto_renew`, `price_cents` (joined from plan)
- `AdminPlanOut` → add `subscribers_count` (computed)
- `RoomOut`, `RoomCreate`, `RoomUpdate` → add all new room fields
- `GuestOut`, `GuestCreate`, `GuestUpdate` → add all new guest fields
- `AdminDashboardSummaryOut` → add `onboarding_trend`, `critical_alerts`

---

## TASK 3: ADD SEARCH & FILTER QUERY PARAMS

For every list endpoint identified below, add the specified query parameters. Implement `search` as `ILIKE '%{term}%'` across relevant text columns (name, email, slug, subject, etc.).

| Endpoint Path                  | Add Params                                                                                             |
| ------------------------------ | ------------------------------------------------------------------------------------------------------ |
| `GET /api/admin/hotels`        | `search: str = None`, `status: str = None`                                                             |
| `GET /api/admin/kiosks`        | `search: str = None`, `status: str = None`                                                             |
| `GET /api/admin/plans`         | `search: str = None`                                                                                   |
| `GET /api/admin/subscriptions` | `search: str = None`, `status: str = None`, `plan: str = None`                                         |
| `GET /api/admin/invoices`      | `search: str = None`, `status: str = None`                                                             |
| `GET /api/admin/helpdesk`      | `search: str = None`, `page: int = 1` (already has status/priority)                                    |
| `GET /api/admin/users`         | `search: str = None`                                                                                   |
| `GET /api/admin/settings`      | `search: str = None`                                                                                   |
| `GET /api/hotel/rooms`         | `status: str = None` (already has search)                                                              |
| `GET /api/hotel/guests`        | `status: str = None` (already has search)                                                              |
| `GET /api/hotel/helpdesk`      | `page: int = 1`, `limit: int = 20`, `search: str = None`, `status: str = None`, `priority: str = None` |
| `GET /api/hotel/users`         | `search: str = None`                                                                                   |
| `GET /api/hotel/settings`      | `search: str = None`                                                                                   |

---

## TASK 4: NEW ENDPOINTS

### 4a. Hotel Helpdesk CRUD expansion

The hotel helpdesk currently only has list + create. Add:

```python
# GET /api/hotel/helpdesk/{ticket_id}
# Returns HotelHelpdeskOut (same shape as list items)

# PUT /api/hotel/helpdesk/{ticket_id}
# Body: { subject?, description?, status?, priority?, assigned_to?, closed_at? }
# Returns HotelHelpdeskOut
# Business logic: if status changes to "closed", auto-set closed_at

# DELETE /api/hotel/helpdesk/{ticket_id}
# Returns 204 No Content
```

Also modify the list endpoint to return `{ items: [...], pagination: {...} }` instead of a bare list.

### 4b. Revenue Matrix endpoints

Create `src/modules/revenue/` with router, schemas, service, models:

```python
# GET /api/hotel/revenue/matrix
# Query params: start_date (str, ISO date), days (int, default 14)
# Logic:
#   1. Get all distinct room_types for the tenant from the rooms table
#   2. For each room_type and each date in the range, look up revenue_rates
#   3. If no rate entry exists for a cell, use the room_type's rack_rate_cents from rooms
#   4. Return { start_date, days, room_types: [...], cells: [...] }

# POST /api/hotel/revenue/bulk-update
# Body: { room_type_ids: uuid[], date_from: str, date_to: str, rate_cents: int|null, is_blocked: bool|null }
# Logic: upsert revenue_rate rows for every (room_type, date) in the range
# Return: { success: true, updated_at: ISO string }

# POST /api/hotel/revenue/block-range
# Body: { room_type_id: uuid, date_from: str, date_to: str, is_blocked: bool }
# Logic: upsert revenue_rate rows setting is_blocked
# Return: { success: true, updated_at: ISO string }
```

Register the revenue router at `/api/hotel/revenue`.

### 4c. Dashboard enrichment

Modify `get_dashboard_summary` (admin) to compute and include:

- `onboarding_trend`: Query tenants table, GROUP BY month for last 6 months, return `[{ month: "2026-01", count: 5 }, ...]`
- `critical_alerts`: Query for overdue invoices (due_at < now AND status != 'paid'), offline kiosks (last_seen_at > 24h ago), expired subscriptions (current_period_end < now AND status = 'active'). Return up to 10 alerts.

---

## TASK 5: CORS CONFIGURATION

In `main.py` (or wherever `CORSMiddleware` is configured), set:

```python
allow_origins=["http://localhost:3000"],
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
```

---

## TASK 6: SEED DATA

Create or update `scripts/seed.py` (or the existing seeder) to generate realistic test data:

- 1 super admin user (`admin@example.com` / `admin123`)
- 3 hotel tenants with names like "Grand Hotel", "Seaside Resort", "Mountain Lodge"
- 2 hotel staff users per tenant (front desk, manager)
- 15 rooms per tenant (mix of single, double, suite, deluxe)
- 25 guests per tenant (mix of checked-in, checked-out, reserved)
- 5 incidents per tenant
- 5 helpdesk tickets per tenant
- 3 plans (Basic, Professional, Enterprise)
- 1 subscription per tenant
- 3 invoices per tenant
- 10 kiosks total across tenants
- 50 audit log entries
- Revenue rate entries spanning 30 days for each tenant
- 3 roles per tenant (admin, manager, front-desk)
- System settings (5 platform settings, 3 per-tenant settings)

---

## TASK 7: VERIFY

1. Run `alembic upgrade head` — must succeed with no errors.
2. Run `python scripts/seed.py` — must seed without constraint violations.
3. Run `pytest` — all existing tests must still pass.
4. Start the server (`uvicorn src.main:app --reload`) and confirm:
   - `GET /api/health` returns `{ "status": "ok" }`.
   - `POST /api/auth/login` with admin credentials returns `AuthResponse`.
   - All new endpoints respond with correct shapes.
   - All list endpoints now accept `search` param and filter correctly.

---

## IMPORTANT CONSTRAINTS

- **Do NOT delete or rename any existing endpoint.** Only add or modify.
- **Do NOT change existing response shapes for existing consumers.** Only add new optional fields.
- **All monetary values are in cents** (integer). Never use float for money.
- **All timestamps are ISO 8601 strings** in UTC.
- **UUIDs are v4**, generated by PostgreSQL `gen_random_uuid()`.
- **Wrap every list endpoint** in `{ items, pagination }` unless it's a fixed-size enum-like list (e.g., roles, permissions).
