from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from app.modules.admin.audit.service import AuditLogService


@pytest.mark.anyio
async def test_list_logs_platform_only_applies_tenant_null_scope():
    session = Mock()
    session.scalar = AsyncMock(return_value=0)

    execute_result = Mock()
    execute_result.scalars.return_value.all.return_value = []
    session.execute = AsyncMock(return_value=execute_result)

    service = AuditLogService(session)
    await service.list_logs(
        page=1,
        limit=20,
        tenant_id=uuid4(),  # ignored when platform_only=True
        platform_only=True,
    )

    count_stmt = session.scalar.await_args_list[0].args[0]
    list_stmt = session.execute.await_args_list[0].args[0]

    assert "audit_logs.tenant_id IS NULL" in str(count_stmt)
    assert "audit_logs.tenant_id IS NULL" in str(list_stmt)


@pytest.mark.anyio
async def test_get_platform_only_uses_scalar_with_tenant_null_scope():
    session = Mock()
    session.get = AsyncMock()
    session.scalar = AsyncMock(return_value=None)

    service = AuditLogService(session)
    await service.get(uuid4(), platform_only=True)

    stmt = session.scalar.await_args_list[0].args[0]
    assert "audit_logs.tenant_id IS NULL" in str(stmt)
    session.get.assert_not_awaited()


@pytest.mark.anyio
async def test_get_without_platform_scope_uses_primary_key_lookup():
    expected = object()
    session = Mock()
    session.get = AsyncMock(return_value=expected)
    session.scalar = AsyncMock()

    service = AuditLogService(session)
    audit_id = uuid4()
    result = await service.get(audit_id, platform_only=False)

    assert result is expected
    session.get.assert_awaited_once()
    session.scalar.assert_not_awaited()
