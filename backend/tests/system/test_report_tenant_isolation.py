import os
import uuid

import httpx
import pytest


def _origin_headers(origin: str) -> dict[str, str]:
    return {"Origin": origin}


def _ensure_csrf_cookie(client: httpx.Client, origin: str) -> str:
    response = client.get("/auth/csrf", headers=_origin_headers(origin))
    assert response.status_code == 200, f"GET /auth/csrf failed: {response.status_code} {response.text}"
    token = client.cookies.get("csrf_token")
    assert token, "csrf_token cookie missing after GET /auth/csrf"
    return str(token)


def _csrf_headers(client: httpx.Client, origin: str) -> dict[str, str]:
    token = client.cookies.get("csrf_token")
    if not token:
        token = _ensure_csrf_cookie(client, origin)
    return {"Origin": origin, "X-CSRF-Token": str(token)}


def _login(client: httpx.Client, origin: str, email: str, password: str) -> dict:
    _ensure_csrf_cookie(client, origin)
    response = client.post(
        "/auth/login",
        headers=_origin_headers(origin),
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, f"POST /auth/login failed: {response.status_code} {response.text}"
    payload = response.json()
    assert isinstance(payload, dict)
    return payload


def _me(client: httpx.Client, origin: str) -> dict:
    response = client.get("/auth/me", headers=_origin_headers(origin))
    assert response.status_code == 200, f"GET /auth/me failed: {response.status_code} {response.text}"
    payload = response.json()
    assert isinstance(payload, dict)
    return payload


def _create_room(client: httpx.Client, origin: str, room_number: str) -> str:
    response = client.post(
        "/hotel/rooms/",
        headers=_csrf_headers(client, origin),
        json={"number": room_number, "room_type": "standard"},
    )
    assert response.status_code == 201, f"POST /hotel/rooms failed: {response.status_code} {response.text}"
    payload = response.json()
    assert isinstance(payload, dict)
    room_id = payload.get("id")
    assert room_id, "room create response missing id"
    return str(room_id)


def _delete_room(client: httpx.Client, origin: str, room_id: str) -> None:
    response = client.delete(f"/hotel/rooms/{room_id}", headers=_csrf_headers(client, origin))
    assert response.status_code == 204, f"DELETE /hotel/rooms/{room_id} failed: {response.status_code} {response.text}"


def _room_numbers_from_report(client: httpx.Client, origin: str) -> set[str]:
    response = client.get("/hotel/reports/room_status", headers=_origin_headers(origin))
    assert response.status_code == 200, f"GET /hotel/reports/room_status failed: {response.status_code} {response.text}"
    payload = response.json()
    assert isinstance(payload, dict)
    rows = payload.get("rows", [])
    assert isinstance(rows, list)
    numbers: set[str] = set()
    for row in rows:
        if isinstance(row, dict) and row.get("room_number") is not None:
            numbers.add(str(row["room_number"]))
    return numbers


@pytest.mark.system
def test_hotel_report_room_status_is_tenant_isolated():
    """
    Regression gate: tenant report reads must remain isolated by authenticated tenant context.

    This test creates one room in hotel A and one room in hotel B, then verifies each hotel
    report contains only its own marker room and never the other tenant's marker.
    """

    base_url = os.getenv("SMOKE_BASE_URL")
    if not base_url:
        pytest.skip("SMOKE_BASE_URL not set (requires running backend)")

    base_url = base_url.rstrip("/")
    if not base_url.endswith("/api"):
        base_url = f"{base_url}/api"

    origin = os.getenv("SMOKE_ORIGIN", "http://localhost:3000").rstrip("/")
    hotel_a_email = os.getenv("SMOKE_HOTEL_A_EMAIL", "manager@demo.com")
    hotel_a_password = os.getenv("SMOKE_HOTEL_A_PASSWORD", "Manager123!")
    hotel_b_email = os.getenv("SMOKE_HOTEL_B_EMAIL", "hotelb.admin@demo.com")
    hotel_b_password = os.getenv("SMOKE_HOTEL_B_PASSWORD", "HotelBAdmin123!")

    room_a_id: str | None = None
    room_b_id: str | None = None
    marker_a = f"ISOA-{uuid.uuid4().hex[:10].upper()}"
    marker_b = f"ISOB-{uuid.uuid4().hex[:10].upper()}"

    with httpx.Client(base_url=base_url, timeout=20, follow_redirects=False) as hotel_a_client, httpx.Client(
        base_url=base_url, timeout=20, follow_redirects=False
    ) as hotel_b_client:
        _login(hotel_a_client, origin, hotel_a_email, hotel_a_password)
        _login(hotel_b_client, origin, hotel_b_email, hotel_b_password)

        me_a = _me(hotel_a_client, origin)
        me_b = _me(hotel_b_client, origin)
        tenant_a = ((me_a.get("user") or {}).get("tenant_id")) if isinstance(me_a.get("user"), dict) else None
        tenant_b = ((me_b.get("user") or {}).get("tenant_id")) if isinstance(me_b.get("user"), dict) else None
        assert tenant_a and tenant_b and tenant_a != tenant_b, "hotel test users must belong to different tenants"

        try:
            room_a_id = _create_room(hotel_a_client, origin, marker_a)
            room_b_id = _create_room(hotel_b_client, origin, marker_b)

            hotel_a_numbers = _room_numbers_from_report(hotel_a_client, origin)
            hotel_b_numbers = _room_numbers_from_report(hotel_b_client, origin)

            assert marker_a in hotel_a_numbers, "hotel A report missing hotel A marker room"
            assert marker_b in hotel_b_numbers, "hotel B report missing hotel B marker room"
            assert marker_a not in hotel_b_numbers, "hotel B report leaked hotel A room marker"
            assert marker_b not in hotel_a_numbers, "hotel A report leaked hotel B room marker"
        finally:
            if room_a_id:
                _delete_room(hotel_a_client, origin, room_a_id)
            if room_b_id:
                _delete_room(hotel_b_client, origin, room_b_id)

