from datetime import datetime, timezone

from app.workers.report_exports import (
    _clean_sort_by,
    _clean_sort_order,
    _clean_status,
    _parse_datetime,
)


def test_parse_datetime_from_iso_string() -> None:
    value = _parse_datetime("2026-01-01T10:00:00Z")
    assert value == datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)


def test_parse_datetime_empty_string_is_none() -> None:
    assert _parse_datetime("   ") is None


def test_clean_status_none_or_blank_is_none() -> None:
    assert _clean_status(None) is None
    assert _clean_status("  ") is None


def test_clean_status_normalizes_text() -> None:
    assert _clean_status(" paid ") == "paid"


def test_clean_sort_by_none_or_blank_is_none() -> None:
    assert _clean_sort_by(None) is None
    assert _clean_sort_by("  ") is None


def test_clean_sort_by_normalizes_text() -> None:
    assert _clean_sort_by(" amount_cents ") == "amount_cents"


def test_clean_sort_order_allows_only_asc_desc() -> None:
    assert _clean_sort_order("asc") == "asc"
    assert _clean_sort_order("DESC") == "desc"
    assert _clean_sort_order("invalid") is None
