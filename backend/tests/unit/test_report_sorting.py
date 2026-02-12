from datetime import datetime, timezone

from app.modules.admin.reports.service import _apply_row_sort as apply_admin_sort
from app.modules.hotel.reports.service import _apply_row_sort as apply_hotel_sort


def test_admin_sort_applies_numeric_ascending() -> None:
    rows = [
        {"amount_cents": 300, "status": "issued"},
        {"amount_cents": 100, "status": "paid"},
        {"amount_cents": 200, "status": "overdue"},
    ]
    sorted_rows = apply_admin_sort(
        rows,
        sort_by="amount_cents",
        sort_order="asc",
        allowed_columns={"amount_cents", "status"},
    )
    assert [row["amount_cents"] for row in sorted_rows] == [100, 200, 300]


def test_admin_sort_keeps_null_values_last() -> None:
    rows = [
        {"due_at": None},
        {"due_at": datetime(2026, 2, 1, tzinfo=timezone.utc)},
        {"due_at": datetime(2026, 1, 1, tzinfo=timezone.utc)},
    ]
    sorted_rows = apply_admin_sort(
        rows,
        sort_by="due_at",
        sort_order="asc",
        allowed_columns={"due_at"},
    )
    assert sorted_rows[-1]["due_at"] is None


def test_hotel_sort_ignores_unknown_column() -> None:
    rows = [{"status": "b"}, {"status": "a"}]
    sorted_rows = apply_hotel_sort(
        rows,
        sort_by="unknown",
        sort_order="asc",
        allowed_columns={"status"},
    )
    assert sorted_rows == rows
