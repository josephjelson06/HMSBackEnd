from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from app.modules.hotel.audit.service import HotelAuditLogService


@pytest.mark.anyio
async def test_list_logs_enforces_tenant_scope() -> None:
    session = Mock()
    session.scalar = AsyncMock(return_value=0)

    execute_result = Mock()
    execute_result.scalars.return_value.all.return_value = []
    session.execute = AsyncMock(return_value=execute_result)

    tenant_id = uuid4()
    service = HotelAuditLogService(session)
    await service.list_logs(tenant_id=tenant_id, page=1, limit=20)

    count_stmt = session.scalar.await_args_list[0].args[0]
    list_stmt = session.execute.await_args_list[0].args[0]

    assert "audit_logs.tenant_id" in str(count_stmt)
    assert count_stmt.compile().params.get("tenant_id_1") == tenant_id
    assert "audit_logs.tenant_id" in str(list_stmt)
    assert list_stmt.compile().params.get("tenant_id_1") == tenant_id


@pytest.mark.anyio
async def test_get_enforces_tenant_scope() -> None:
    session = Mock()
    session.scalar = AsyncMock(return_value=None)

    tenant_id = uuid4()
    audit_id = uuid4()
    service = HotelAuditLogService(session)
    await service.get(tenant_id=tenant_id, audit_id=audit_id)

    stmt = session.scalar.await_args_list[0].args[0]
    rendered = str(stmt)
    assert "audit_logs.tenant_id" in rendered
    assert "audit_logs.id" in rendered
    params = stmt.compile().params
    assert params.get("tenant_id_1") == tenant_id
    assert params.get("id_1") == audit_id
