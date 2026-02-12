# AUTH GUIDE

## 1. TEST CREDENTIALS

Source checked:
- Seed script: `backend/scripts/seed.py`
- Database rows verified in `users`, `user_roles`, `roles`, `tenants`

No seed-script changes were required (passwords are already explicit and known in the seed script).

Working accounts (verified with real login requests):

| Account Type | Email | Password | Role(s) | Tenant/Hotel ID | Tenant/Hotel Name |
| --- | --- | --- | --- | --- | --- |
| Platform super-admin | `admin@example.com` | `admin123` | `SuperAdmin` | `null` | `N/A` |
| Hotel-level user | `grand.hotel.manager@example.com` | `manager123` | `HotelManager` | `c2c42fab-1a02-4b33-91bf-c3c0c4756a41` | `Grand Hotel` |

DB verification query result used:

```sql
SELECT u.email,u.user_type,u.tenant_id::text AS tenant_id,t.name AS tenant_name,
       COALESCE(string_agg(r.name,',' ORDER BY r.name),'') AS roles
FROM users u
LEFT JOIN tenants t ON t.id=u.tenant_id
LEFT JOIN user_roles ur ON ur.user_id=u.id
LEFT JOIN roles r ON r.id=ur.role_id
WHERE u.email IN ('admin@example.com','grand.hotel.manager@example.com')
GROUP BY u.email,u.user_type,u.tenant_id,t.name
ORDER BY u.email;
```

## 2. LOGIN FLOW

### Login endpoint
- Method/Path: `POST /api/auth/login`
- Request body (`LoginRequest`):

```json
{
  "email": "string (email)",
  "password": "string"
}
```

### Login response content
- Response model: `AuthResponse`
- Body contains:
  - `user` (id/email/name/user_type/tenant_id/roles)
  - `permissions` (list)
  - `tenant` (or `null`)
  - `impersonation` (or `null`)
  - `must_reset_password` (bool)
- JWTs are **not** returned in response JSON body.

### How tokens are delivered
`POST /api/auth/login` sets cookies:
- `access_token` (HttpOnly)
- `refresh_token` (HttpOnly)
- `csrf_token` (JS-readable)

Tokens can be consumed as follows:
- Access token: either `Authorization: Bearer <token>` **or** `access_token` cookie
- Refresh token: `refresh_token` cookie (refresh endpoint reads cookie)

### Cookie names and attributes
From `backend/app/modules/auth/tokens.py` and runtime headers:
- `access_token`
  - `HttpOnly=True`
  - `Secure=settings.cookie_secure` (currently `False`)
  - `SameSite=settings.cookie_samesite` (currently `lax`)
  - `Path=/`
  - `Domain=settings.cookie_domain` (currently `None`, host-only cookie)
- `refresh_token`
  - same flags as `access_token`
- `csrf_token`
  - `HttpOnly=False`
  - same `Secure/SameSite/Path/Domain` behavior

Current runtime config (`backend/app/core/config.py` defaults + running env):
- `COOKIE_SECURE = false`
- `COOKIE_SAMESITE = "lax"`
- `COOKIE_DOMAIN = null`

## 3. SESSION VALIDATION

### `/api/auth/me`
- Expects a valid access token.
- Token source can be either:
  - `Authorization: Bearer <token>` header, or
  - `access_token` cookie
- Confirmed both modes return `200` with valid token.

### `/api/auth/refresh`
- Expects `refresh_token` cookie.
- Common outcomes:
  - `200`: valid cookie and token rotation succeeds
  - `401`: missing/invalid/revoked/expired refresh token (example seen: `{"detail":"Missing refresh token"}`)
  - `403`: CSRF middleware origin/referer validation failure (example seen: `Origin 'http://evil.com' is not allowed.`)

### CSRF protection
Yes, CSRF protection is enabled (`backend/app/middleware/csrf.py`).

Rules:
- For non-safe methods (`POST`, `PUT`, `DELETE`, etc):
  - Origin/Referer must be allowed
  - For non-exempt paths, double-submit token required:
    - Cookie: `csrf_token`
    - Header: `X-CSRF-Token` matching cookie value
- Exempt paths from double-submit check: `/api/auth/login`, `/api/auth/refresh`
  - Note: origin/referer validation still applies on these POST routes.

How client gets CSRF token:
- `GET /api/auth/csrf` (sets `csrf_token` cookie), or
- login/refresh responses (also set `csrf_token`)

Live proof for CSRF behavior:
- `POST /api/auth/logout` without `X-CSRF-Token` -> `403 {"detail":"CSRF token missing or invalid"}`
- same request with matching `X-CSRF-Token` -> `200 {"success":true}`

## 4. CORS CONFIGURATION

Exact FastAPI CORS config from `backend/app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

So:
- Allowed origins: `http://localhost:3000`
- Credentials (cookies): **allowed** (`allow_credentials=True`)
- Methods: all
- Headers: all

Related CSRF origin allowlist uses `settings.cors_origins` in middleware.

## 5. PROOF TEST (LIVE REQUESTS)

Sequence executed with Python `requests.Session()`:
1. `POST /api/auth/login` with admin credentials
2. `GET /api/auth/me` with returned cookies
3. `GET /api/admin/dashboard/summary` with returned cookies

### Step 1: `POST /api/auth/login`

**Request body**
```json
{
  "email": "admin@example.com",
  "password": "admin123"
}
```

**Response status**
```text
200
```

**Response headers**
```text
date: Thu, 12 Feb 2026 05:53:05 GMT
server: uvicorn
content-length: 277
content-type: application/json
set-cookie: access_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZjhjNjIwNy1kMjE2LTRlMWMtOTQ4ZS1jZGY1NzA4NWViZTYiLCJ1c2VyX3R5cGUiOiJwbGF0Zm9ybSIsInJvbGVzIjpbIlN1cGVyQWRtaW4iXSwidGVuYW50X2lkIjpudWxsLCJleHAiOjE3NzA4NzYxODYsImlhdCI6MTc3MDg3NTU4NiwianRpIjoiNDdjNmIxMjMtZDk2My00Zjg1LWI0ODItMjRmMDBiNDc0ZTJlIn0.2sXVIXOwHoDyAEJ1VWm_A2SCpQwhaNpQrIaaq3Gh1hE; HttpOnly; Max-Age=600; Path=/; SameSite=lax, refresh_token=t4GdxGC_vbcUCzUsXDtKPhcPKq5Fdgg6S4Dg9VBThz9a5jNLz_FffXcVVqVD_jBR; HttpOnly; Max-Age=604800; Path=/; SameSite=lax, csrf_token=ms1xK6AN2oEkVJx7BG2mo6_TnR97uur6_9lRo-u_XtE; Max-Age=604800; Path=/; SameSite=lax, csrf_token=cIfNVSXs0_sR1fBQNNuAXBt9fmILPbPaV3fLwCbcADA; Max-Age=604800; Path=/; SameSite=lax
x-content-type-options: nosniff
cross-origin-resource-policy: same-origin
x-frame-options: DENY
referrer-policy: no-referrer
permissions-policy: geolocation=(), microphone=(), camera=()
```

**Response body**
```json
{
  "impersonation": null,
  "must_reset_password": false,
  "permissions": [
    "admin:*:*"
  ],
  "tenant": null,
  "user": {
    "email": "admin@example.com",
    "first_name": "Admin",
    "id": "af8c6207-d216-4e1c-948e-cdf57085ebe6",
    "last_name": "Admin",
    "roles": [
      "SuperAdmin"
    ],
    "tenant_id": null,
    "user_type": "platform"
  }
}
```

### Step 2: `GET /api/auth/me`

**Response status**
```text
200
```

**Response headers**
```text
date: Thu, 12 Feb 2026 05:53:05 GMT
server: uvicorn
content-length: 277
content-type: application/json
x-content-type-options: nosniff
cross-origin-resource-policy: same-origin
x-frame-options: DENY
referrer-policy: no-referrer
permissions-policy: geolocation=(), microphone=(), camera=()
```

**Response body**
```json
{
  "impersonation": null,
  "must_reset_password": false,
  "permissions": [
    "admin:*:*"
  ],
  "tenant": null,
  "user": {
    "email": "admin@example.com",
    "first_name": "Admin",
    "id": "af8c6207-d216-4e1c-948e-cdf57085ebe6",
    "last_name": "Admin",
    "roles": [
      "SuperAdmin"
    ],
    "tenant_id": null,
    "user_type": "platform"
  }
}
```

### Step 3: `GET /api/admin/dashboard/summary`

**Response status**
```text
200
```

**Response headers**
```text
date: Thu, 12 Feb 2026 05:53:05 GMT
server: uvicorn
content-length: 2818
content-type: application/json
x-content-type-options: nosniff
cross-origin-resource-policy: same-origin
x-frame-options: DENY
referrer-policy: no-referrer
permissions-policy: geolocation=(), microphone=(), camera=()
```

**Response body**
```json
{
  "active_hotels": 4,
  "active_subscriptions": 3,
  "critical_alerts": [
    {
      "created_at": "2026-01-20T02:34:35.800037Z",
      "message": "Overdue invoice INV-GRANDHOTEL-003",
      "reference_id": "6484dc8d-ecb3-4ac0-aa04-149dc4210ebd",
      "severity": "high",
      "tenant_id": "c2c42fab-1a02-4b33-91bf-c3c0c4756a41",
      "tenant_name": "Grand Hotel",
      "type": "overdue_invoice"
    },
    {
      "created_at": "2026-01-20T02:34:35.800037Z",
      "message": "Overdue invoice INV-SEASIDERESORT-003",
      "reference_id": "5e410c71-5ba8-4842-8f2a-5f601b50f3e6",
      "severity": "high",
      "tenant_id": "1f9a50ce-38ad-4a6a-8dcc-8f926a7b03c4",
      "tenant_name": "Seaside Resort",
      "type": "overdue_invoice"
    },
    {
      "created_at": "2026-01-20T02:34:35.800037Z",
      "message": "Overdue invoice INV-MOUNTAINLODGE-003",
      "reference_id": "79cdb73d-579c-4642-ae8c-b761af0c3859",
      "severity": "high",
      "tenant_id": "16b7d708-60b0-4fd8-acc9-10d1af6d3db6",
      "tenant_name": "Mountain Lodge",
      "type": "overdue_invoice"
    },
    {
      "created_at": "2026-01-30T02:34:35.800037Z",
      "message": "Overdue invoice INV-GRANDHOTEL-002",
      "reference_id": "bb43f514-17d6-4e5b-b136-13b0297776f3",
      "severity": "high",
      "tenant_id": "c2c42fab-1a02-4b33-91bf-c3c0c4756a41",
      "tenant_name": "Grand Hotel",
      "type": "overdue_invoice"
    },
    {
      "created_at": "2026-01-30T02:34:35.800037Z",
      "message": "Overdue invoice INV-SEASIDERESORT-002",
      "reference_id": "072e4fab-eeff-4e12-8c4a-436d86764c89",
      "severity": "high",
      "tenant_id": "1f9a50ce-38ad-4a6a-8dcc-8f926a7b03c4",
      "tenant_name": "Seaside Resort",
      "type": "overdue_invoice"
    },
    {
      "created_at": "2026-01-30T02:34:35.800037Z",
      "message": "Overdue invoice INV-MOUNTAINLODGE-002",
      "reference_id": "ee92573d-ce85-4619-a030-7cac0e3cd58d",
      "severity": "high",
      "tenant_id": "16b7d708-60b0-4fd8-acc9-10d1af6d3db6",
      "tenant_name": "Mountain Lodge",
      "type": "overdue_invoice"
    },
    {
      "created_at": null,
      "message": "Offline kiosk Valid Kiosk Name",
      "reference_id": "b8b6378a-880a-4556-a568-a1cd106f790f",
      "severity": "medium",
      "tenant_id": "93d3809a-fd1b-4a3e-a764-799dc85ad9fa",
      "tenant_name": "Valid Hotel Name",
      "type": "offline_kiosk"
    }
  ],
  "monthly_revenue_cents": 69700,
  "new_hotels_last_30_days": 4,
  "onboarding_trend": [
    {
      "count": 0,
      "month": "2025-09"
    },
    {
      "count": 0,
      "month": "2025-10"
    },
    {
      "count": 0,
      "month": "2025-11"
    },
    {
      "count": 0,
      "month": "2025-12"
    },
    {
      "count": 0,
      "month": "2026-01"
    },
    {
      "count": 4,
      "month": "2026-02"
    }
  ],
  "open_helpdesk_tickets": 9,
  "outstanding_balance_cents": 139400,
  "recent_hotels": [
    {
      "created_at": "2026-02-12T03:06:42.021658Z",
      "id": "93d3809a-fd1b-4a3e-a764-799dc85ad9fa",
      "name": "Valid Hotel Name",
      "status": "active"
    },
    {
      "created_at": "2026-02-12T02:34:33.005355Z",
      "id": "c2c42fab-1a02-4b33-91bf-c3c0c4756a41",
      "name": "Grand Hotel",
      "status": "active"
    },
    {
      "created_at": "2026-02-12T02:34:33.005355Z",
      "id": "1f9a50ce-38ad-4a6a-8dcc-8f926a7b03c4",
      "name": "Seaside Resort",
      "status": "active"
    },
    {
      "created_at": "2026-02-12T02:34:33.005355Z",
      "id": "16b7d708-60b0-4fd8-acc9-10d1af6d3db6",
      "name": "Mountain Lodge",
      "status": "active"
    }
  ],
  "total_hotels": 4
}
```

---

All three required proof steps succeeded with live requests.
