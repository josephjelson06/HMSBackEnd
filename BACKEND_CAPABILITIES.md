# BACKEND CAPABILITIES

## SECTION 1: EXISTING ENDPOINTS

Total discovered endpoints: **122**.

### GET /api/admin/audit/
- Function/File: `list_audit_logs` in `backend/app/modules/admin/audit/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:audit:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional), user_id: str | null (optional), tenant_id: str | null (optional), action: str | null (optional), resource_type: str | null (optional), date_from: datetime | null (optional), date_to: datetime | null (optional)
- Request body: None
- Response body: AuditLogListResponse {items: list[AuditLogOut], pagination: Pagination}
- Notable business logic: Applies admin-scope audit filters (tenant/user/action/date) with pagination.

### GET /api/admin/audit/{audit_id}
- Function/File: `get_audit_log` in `backend/app/modules/admin/audit/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:audit:read`.
- Path params: audit_id: str
- Query params: None
- Request body: None
- Response body: AuditLogOut {id: uuid, tenant_id: uuid | null (optional), user_id: uuid | null (optional), action: str, resource_type: str | null (optional), resource_id: uuid | null (optional), changes: dict | null (optional), ip_address: str | null (optional), user_agent: str | null (optional), impersonated_by: uuid | null (optional), created_at: datetime | null (optional)}
- Notable business logic: Loads a single audit event by UUID with admin-scope access checks.

### GET /api/admin/dashboard/summary
- Function/File: `get_dashboard_summary` in `backend/app/modules/admin/dashboard/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:dashboard:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: AdminDashboardSummaryOut {total_hotels: int, active_hotels: int, active_subscriptions: int, open_helpdesk_tickets: int, monthly_revenue_cents: int, outstanding_balance_cents: int, new_hotels_last_30_days: int, recent_hotels: list[RecentHotelOut]}
- Notable business logic: Computes platform KPIs by aggregating tenants, subscriptions, tickets, invoices, and recent hotels.

### GET /api/admin/helpdesk/
- Function/File: `list_tickets` in `backend/app/modules/admin/helpdesk/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:helpdesk:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional), status: str | null (optional), priority: str | null (optional), tenant_id: str | null (optional)
- Request body: None
- Response body: HelpdeskListResponse {items: list[AdminHelpdeskOut], pagination: Pagination}
- Notable business logic: Applies optional status/priority/tenant filters with pagination.

### POST /api/admin/helpdesk/
- Function/File: `create_ticket` in `backend/app/modules/admin/helpdesk/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:helpdesk:create`.
- Path params: None
- Query params: None
- Request body: AdminHelpdeskCreate {tenant_id: uuid | null (optional), requester_name: str | null (optional), requester_email: str | null (optional), subject: str, description: str | null (optional), status: str (optional), priority: str (optional), assigned_to: uuid | null (optional)}
- Response body: AdminHelpdeskOut {id: uuid, tenant_id: uuid | null (optional), tenant_name: str | null (optional), requester_name: str | null (optional), requester_email: str | null (optional), subject: str, description: str | null (optional), status: str, priority: str, assigned_to: uuid | null (optional), assignee_email: str | null (optional), closed_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates tenant/assignee references and persists a ticket with status/priority defaults.

### DELETE /api/admin/helpdesk/{ticket_id}
- Function/File: `delete_ticket` in `backend/app/modules/admin/helpdesk/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:helpdesk:delete`.
- Path params: ticket_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a ticket by UUID.

### GET /api/admin/helpdesk/{ticket_id}
- Function/File: `get_ticket` in `backend/app/modules/admin/helpdesk/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:helpdesk:read`.
- Path params: ticket_id: str
- Query params: None
- Request body: None
- Response body: AdminHelpdeskOut {id: uuid, tenant_id: uuid | null (optional), tenant_name: str | null (optional), requester_name: str | null (optional), requester_email: str | null (optional), subject: str, description: str | null (optional), status: str, priority: str, assigned_to: uuid | null (optional), assignee_email: str | null (optional), closed_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a ticket by UUID for admin scope.

### PUT /api/admin/helpdesk/{ticket_id}
- Function/File: `update_ticket` in `backend/app/modules/admin/helpdesk/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:helpdesk:update`.
- Path params: ticket_id: str
- Query params: None
- Request body: HelpdeskUpdate {tenant_id: uuid | null (optional), requester_name: str | null (optional), requester_email: str | null (optional), subject: str | null (optional), description: str | null (optional), status: str | null (optional), priority: str | null (optional), assigned_to: uuid | null (optional), closed_at: datetime | null (optional)}
- Response body: AdminHelpdeskOut {id: uuid, tenant_id: uuid | null (optional), tenant_name: str | null (optional), requester_name: str | null (optional), requester_email: str | null (optional), subject: str, description: str | null (optional), status: str, priority: str, assigned_to: uuid | null (optional), assignee_email: str | null (optional), closed_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Supports partial updates (assignment/status/closure fields) with validation.

### GET /api/admin/hotels/
- Function/File: `list_hotels` in `backend/app/modules/admin/hotels/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:hotels:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: HotelListResponse {items: list[HotelOut], pagination: Pagination}
- Notable business logic: Returns paginated tenants ordered by newest first.

### POST /api/admin/hotels/
- Function/File: `create_hotel` in `backend/app/modules/admin/hotels/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:hotels:create`.
- Path params: None
- Query params: None
- Request body: HotelCreate {name: str, slug: str | null (optional), status: str (optional), subscription_tier: str | null (optional)}
- Response body: HotelOut {id: uuid, name: str, slug: str, status: str, subscription_tier: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Slugifies provided slug/name and enforces slug uniqueness before create.

### DELETE /api/admin/hotels/{tenant_id}
- Function/File: `delete_hotel` in `backend/app/modules/admin/hotels/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:hotels:delete`.
- Path params: tenant_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a tenant record.

### GET /api/admin/hotels/{tenant_id}
- Function/File: `get_hotel` in `backend/app/modules/admin/hotels/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:hotels:read`.
- Path params: tenant_id: str
- Query params: None
- Request body: None
- Response body: HotelOut {id: uuid, name: str, slug: str, status: str, subscription_tier: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a tenant by UUID.

### PUT /api/admin/hotels/{tenant_id}
- Function/File: `update_hotel` in `backend/app/modules/admin/hotels/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:hotels:update`.
- Path params: tenant_id: str
- Query params: None
- Request body: HotelUpdate {name: str | null (optional), slug: str | null (optional), status: str | null (optional), subscription_tier: str | null (optional)}
- Response body: HotelOut {id: uuid, name: str, slug: str, status: str, subscription_tier: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Partial update; re-slugifies and re-validates uniqueness when slug changes.

### GET /api/admin/invoices/
- Function/File: `list_invoices` in `backend/app/modules/admin/invoices/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:invoices:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: InvoiceListResponse {items: list[AdminInvoiceOut], pagination: Pagination}
- Notable business logic: Returns paginated invoices joined with tenant and plan metadata.

### POST /api/admin/invoices/
- Function/File: `create_invoice` in `backend/app/modules/admin/invoices/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:invoices:create`.
- Path params: None
- Query params: None
- Request body: InvoiceCreate {tenant_id: uuid, subscription_id: uuid, invoice_number: str | null (optional), status: str (optional), amount_cents: int, currency: str (optional), issued_at: datetime | null (optional), due_at: datetime | null (optional), paid_at: datetime | null (optional), notes: str | null (optional)}
- Response body: AdminInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime | null (optional), due_at: datetime | null (optional), paid_at: datetime | null (optional), notes: str | null (optional), tenant_name: str | null (optional), plan_name: str | null (optional), plan_code: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates tenant/subscription linkage, auto-generates invoice number when omitted, and enforces invoice-number uniqueness.

### DELETE /api/admin/invoices/{invoice_id}
- Function/File: `delete_invoice` in `backend/app/modules/admin/invoices/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:invoices:delete`.
- Path params: invoice_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes an invoice.

### GET /api/admin/invoices/{invoice_id}
- Function/File: `get_invoice` in `backend/app/modules/admin/invoices/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:invoices:read`.
- Path params: invoice_id: str
- Query params: None
- Request body: None
- Response body: AdminInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime | null (optional), due_at: datetime | null (optional), paid_at: datetime | null (optional), notes: str | null (optional), tenant_name: str | null (optional), plan_name: str | null (optional), plan_code: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches an invoice by UUID.

### PUT /api/admin/invoices/{invoice_id}
- Function/File: `update_invoice` in `backend/app/modules/admin/invoices/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:invoices:update`.
- Path params: invoice_id: str
- Query params: None
- Request body: InvoiceUpdate {tenant_id: uuid | null (optional), subscription_id: uuid | null (optional), invoice_number: str | null (optional), status: str | null (optional), amount_cents: int | null (optional), currency: str | null (optional), issued_at: datetime | null (optional), due_at: datetime | null (optional), paid_at: datetime | null (optional), notes: str | null (optional)}
- Response body: AdminInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime | null (optional), due_at: datetime | null (optional), paid_at: datetime | null (optional), notes: str | null (optional), tenant_name: str | null (optional), plan_name: str | null (optional), plan_code: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates tenant/subscription consistency and invoice-number uniqueness on update.

### GET /api/admin/kiosks/
- Function/File: `list_kiosks` in `backend/app/modules/admin/kiosks/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:kiosks:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: KioskListResponse {items: list[KioskOut], pagination: Pagination}
- Notable business logic: Returns paginated kiosks joined with tenant display data.

### POST /api/admin/kiosks/
- Function/File: `create_kiosk` in `backend/app/modules/admin/kiosks/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:kiosks:create`.
- Path params: None
- Query params: None
- Request body: KioskCreate {tenant_id: uuid, name: str, location: str | null (optional), status: str (optional), device_id: str | null (optional)}
- Response body: KioskOut {id: uuid, tenant_id: uuid, tenant_name: str | null (optional), name: str, location: str | null (optional), status: str, device_id: str | null (optional), token_last4: str | null (optional), last_seen_at: datetime | null (optional), issued_token: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates tenant and unique device ID, then issues a kiosk token (stores hash + last4).

### DELETE /api/admin/kiosks/{kiosk_id}
- Function/File: `delete_kiosk` in `backend/app/modules/admin/kiosks/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:kiosks:delete`.
- Path params: kiosk_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a kiosk.

### GET /api/admin/kiosks/{kiosk_id}
- Function/File: `get_kiosk` in `backend/app/modules/admin/kiosks/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:kiosks:read`.
- Path params: kiosk_id: str
- Query params: None
- Request body: None
- Response body: KioskOut {id: uuid, tenant_id: uuid, tenant_name: str | null (optional), name: str, location: str | null (optional), status: str, device_id: str | null (optional), token_last4: str | null (optional), last_seen_at: datetime | null (optional), issued_token: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a kiosk by UUID.

### PUT /api/admin/kiosks/{kiosk_id}
- Function/File: `update_kiosk` in `backend/app/modules/admin/kiosks/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:kiosks:update`.
- Path params: kiosk_id: str
- Query params: None
- Request body: KioskUpdate {name: str | null (optional), location: str | null (optional), status: str | null (optional), device_id: str | null (optional), rotate_token: bool | null (optional)}
- Response body: KioskOut {id: uuid, tenant_id: uuid, tenant_name: str | null (optional), name: str, location: str | null (optional), status: str, device_id: str | null (optional), token_last4: str | null (optional), last_seen_at: datetime | null (optional), issued_token: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Partial update with device-ID uniqueness checks and optional token rotation.

### GET /api/admin/plans/
- Function/File: `list_plans` in `backend/app/modules/admin/plans/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:plans:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: PlanListResponse {items: list[AdminPlanOut], pagination: Pagination}
- Notable business logic: Returns paginated plans ordered by newest first.

### POST /api/admin/plans/
- Function/File: `create_plan` in `backend/app/modules/admin/plans/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:plans:create`.
- Path params: None
- Query params: None
- Request body: PlanCreate {name: str, code: str | null (optional), description: str | null (optional), price_cents: int, currency: str (optional), billing_interval: str (optional), is_active: bool (optional)}
- Response body: AdminPlanOut {id: uuid, name: str, code: str, description: str | null (optional), price_cents: int, currency: str, billing_interval: str, is_active: bool, created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Normalizes code (or name fallback) and enforces plan-code uniqueness.

### DELETE /api/admin/plans/{plan_id}
- Function/File: `delete_plan` in `backend/app/modules/admin/plans/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:plans:delete`.
- Path params: plan_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a plan.

### GET /api/admin/plans/{plan_id}
- Function/File: `get_plan` in `backend/app/modules/admin/plans/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:plans:read`.
- Path params: plan_id: str
- Query params: None
- Request body: None
- Response body: AdminPlanOut {id: uuid, name: str, code: str, description: str | null (optional), price_cents: int, currency: str, billing_interval: str, is_active: bool, created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a plan by UUID.

### PUT /api/admin/plans/{plan_id}
- Function/File: `update_plan` in `backend/app/modules/admin/plans/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:plans:update`.
- Path params: plan_id: str
- Query params: None
- Request body: PlanUpdate {name: str | null (optional), code: str | null (optional), description: str | null (optional), price_cents: int | null (optional), currency: str | null (optional), billing_interval: str | null (optional), is_active: bool | null (optional)}
- Response body: AdminPlanOut {id: uuid, name: str, code: str, description: str | null (optional), price_cents: int, currency: str, billing_interval: str, is_active: bool, created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Partial update; re-normalizes and re-validates unique code when code changes.

### GET /api/admin/profile/
- Function/File: `get_profile` in `backend/app/modules/admin/profile/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:profile:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: ProfileOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), user_type: str, created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Returns current platform-user profile.

### PUT /api/admin/profile/
- Function/File: `update_profile` in `backend/app/modules/admin/profile/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:profile:update`.
- Path params: None
- Query params: None
- Request body: ProfileUpdate {first_name: str | null (optional), last_name: str | null (optional), current_password: str | null (optional), new_password: str | null (optional)}
- Response body: ProfileOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), user_type: str, created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Updates profile fields; password change requires current-password verification and hashes the new password.

### GET /api/admin/reports/
- Function/File: `list_reports` in `backend/app/modules/admin/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:reports:read`.
- Path params: None
- Query params: date_from: datetime | null (optional), date_to: datetime | null (optional)
- Request body: None
- Response body: AdminReportsListResponse {items: list[ReportCard]}
- Notable business logic: Returns admin report cards with date-window aware metric snapshots.

### GET /api/admin/reports/exports/{export_id}
- Function/File: `get_export` in `backend/app/modules/admin/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:reports:export`.
- Path params: export_id: str
- Query params: None
- Request body: None
- Response body: ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str | null (optional), download_path: str | null (optional), error_message: str | null (optional), created_at: datetime | null (optional), completed_at: datetime | null (optional)}
- Notable business logic: Returns export-job state and a download path only when completed.

### GET /api/admin/reports/exports/{export_id}/download
- Function/File: `download_export` in `backend/app/modules/admin/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:reports:export`.
- Path params: export_id: str
- Query params: None
- Request body: None
- Response body: None
- Notable business logic: Enforces export state checks (processing/failed/completed) before serving artifact.

### GET /api/admin/reports/{report_code}
- Function/File: `get_report` in `backend/app/modules/admin/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:reports:read`.
- Path params: report_code: str
- Query params: date_from: datetime | null (optional), date_to: datetime | null (optional), status: str | null (optional), sort_by: str | null (optional), sort_order: str | null (optional)
- Request body: None
- Response body: ReportDetail {code: str, title: str, description: str, filters: dict[str, str | null] (optional), summary: list[ReportMetric], columns: list[ReportColumn], rows: list[dict[str, str | int | float | datetime | null]] (optional)}
- Notable business logic: Builds report summary/rows, applies filters, and applies row sorting.

### POST /api/admin/reports/{report_code}/export
- Function/File: `export_report` in `backend/app/modules/admin/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:reports:export`.
- Path params: report_code: str
- Query params: None
- Request body: ReportExportRequest {format: str, date_from: datetime | null (optional), date_to: datetime | null (optional), status: str | null (optional), sort_by: str | null (optional), sort_order: str | null (optional)}
- Response body: ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str | null (optional), download_path: str | null (optional), error_message: str | null (optional), created_at: datetime | null (optional), completed_at: datetime | null (optional)}
- Notable business logic: Validates report+format and queues an asynchronous export job.

### GET /api/admin/roles/
- Function/File: `list_roles` in `backend/app/modules/admin/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:roles:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: list[AdminRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}]
- Notable business logic: Lists platform roles with aggregated permission codes.

### POST /api/admin/roles/
- Function/File: `create_role` in `backend/app/modules/admin/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:roles:create`.
- Path params: None
- Query params: None
- Request body: RoleCreate {name: str, display_name: str, description: str | null (optional), permissions: list[str] (optional)}
- Response body: AdminRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Enforces unique role name and validates permission codes before linking role-permission rows.

### GET /api/admin/roles/permissions
- Function/File: `list_permissions` in `backend/app/modules/admin/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:roles:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: list[PermissionOut {id: uuid, code: str, name: str, description: str | null (optional), resource: str, action: str}]
- Notable business logic: Lists admin-scope permissions available for role assignment.

### DELETE /api/admin/roles/{role_id}
- Function/File: `delete_role` in `backend/app/modules/admin/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:roles:delete`.
- Path params: role_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Blocks system-role deletion; deletes custom role.

### GET /api/admin/roles/{role_id}
- Function/File: `get_role` in `backend/app/modules/admin/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:roles:read`.
- Path params: role_id: str
- Query params: None
- Request body: None
- Response body: AdminRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches role details with resolved permission codes.

### PUT /api/admin/roles/{role_id}
- Function/File: `update_role` in `backend/app/modules/admin/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:roles:update`.
- Path params: role_id: str
- Query params: None
- Request body: AdminRoleUpdate {name: str | null (optional), display_name: str | null (optional), description: str | null (optional), permissions: list[str] | null (optional)}
- Response body: AdminRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Blocks system-role edits; validates permissions and replaces role-permission links atomically.

### GET /api/admin/settings/
- Function/File: `list_settings` in `backend/app/modules/admin/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:settings:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: SettingListResponse {items: list[SettingOut], pagination: Pagination}
- Notable business logic: Returns paginated platform settings.

### POST /api/admin/settings/
- Function/File: `create_setting` in `backend/app/modules/admin/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:settings:create`.
- Path params: None
- Query params: None
- Request body: SettingCreate {key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional)}
- Response body: SettingOut {id: uuid, key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional), updated_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Enforces unique key and records updater identity.

### DELETE /api/admin/settings/{setting_id}
- Function/File: `delete_setting` in `backend/app/modules/admin/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:settings:delete`.
- Path params: setting_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a platform setting.

### GET /api/admin/settings/{setting_id}
- Function/File: `get_setting` in `backend/app/modules/admin/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:settings:read`.
- Path params: setting_id: str
- Query params: None
- Request body: None
- Response body: SettingOut {id: uuid, key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional), updated_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a platform setting by UUID.

### PUT /api/admin/settings/{setting_id}
- Function/File: `update_setting` in `backend/app/modules/admin/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:settings:update`.
- Path params: setting_id: str
- Query params: None
- Request body: SettingUpdate {value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional)}
- Response body: SettingOut {id: uuid, key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional), updated_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Updates setting value/description and tracks updated_by.

### GET /api/admin/subscriptions/
- Function/File: `list_subscriptions` in `backend/app/modules/admin/subscriptions/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:subscriptions:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: SubscriptionListResponse {items: list[AdminSubscriptionOut], pagination: Pagination}
- Notable business logic: Returns paginated subscriptions joined with tenant/plan metadata.

### POST /api/admin/subscriptions/
- Function/File: `create_subscription` in `backend/app/modules/admin/subscriptions/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:subscriptions:create`.
- Path params: None
- Query params: None
- Request body: SubscriptionCreate {tenant_id: uuid, plan_id: uuid, status: str (optional), start_date: datetime | null (optional), current_period_end: datetime | null (optional), cancel_at: datetime | null (optional)}
- Response body: AdminSubscriptionOut {id: uuid, tenant_id: uuid, tenant_name: str | null (optional), plan_id: uuid, plan_name: str | null (optional), plan_code: str | null (optional), status: str, start_date: datetime | null (optional), current_period_start: datetime | null (optional), current_period_end: datetime | null (optional), cancel_at: datetime | null (optional), canceled_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates tenant+plan and derives billing period end date from plan interval when absent.

### DELETE /api/admin/subscriptions/{subscription_id}
- Function/File: `delete_subscription` in `backend/app/modules/admin/subscriptions/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:subscriptions:delete`.
- Path params: subscription_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a subscription.

### GET /api/admin/subscriptions/{subscription_id}
- Function/File: `get_subscription` in `backend/app/modules/admin/subscriptions/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:subscriptions:read`.
- Path params: subscription_id: str
- Query params: None
- Request body: None
- Response body: AdminSubscriptionOut {id: uuid, tenant_id: uuid, tenant_name: str | null (optional), plan_id: uuid, plan_name: str | null (optional), plan_code: str | null (optional), status: str, start_date: datetime | null (optional), current_period_start: datetime | null (optional), current_period_end: datetime | null (optional), cancel_at: datetime | null (optional), canceled_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a subscription by UUID.

### PUT /api/admin/subscriptions/{subscription_id}
- Function/File: `update_subscription` in `backend/app/modules/admin/subscriptions/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:subscriptions:update`.
- Path params: subscription_id: str
- Query params: None
- Request body: SubscriptionUpdate {tenant_id: uuid | null (optional), plan_id: uuid | null (optional), status: str | null (optional), current_period_end: datetime | null (optional), cancel_at: datetime | null (optional), canceled_at: datetime | null (optional)}
- Response body: AdminSubscriptionOut {id: uuid, tenant_id: uuid, tenant_name: str | null (optional), plan_id: uuid, plan_name: str | null (optional), plan_code: str | null (optional), status: str, start_date: datetime | null (optional), current_period_start: datetime | null (optional), current_period_end: datetime | null (optional), cancel_at: datetime | null (optional), canceled_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates tenant/plan changes and applies cancellation timestamp behavior on status transitions.

### GET /api/admin/users/
- Function/File: `list_users` in `backend/app/modules/admin/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: AdminUserListResponse {items: list[AdminUserOut], pagination: Pagination}
- Notable business logic: Returns paginated platform users with aggregated role names.

### POST /api/admin/users/
- Function/File: `create_user` in `backend/app/modules/admin/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:create`.
- Path params: None
- Query params: None
- Request body: AdminUserCreate {email: str, password: str, first_name: str | null (optional), last_name: str | null (optional), role_id: uuid, is_active: bool (optional)}
- Response body: AdminUserOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), is_active: bool, roles: list[str] (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Enforces email uniqueness, hashes password, validates admin-role scope, and creates user-role assignment.

### GET /api/admin/users/roles
- Function/File: `list_roles` in `backend/app/modules/admin/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: list[AdminRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional)}]
- Notable business logic: Lists assignable admin roles.

### DELETE /api/admin/users/{user_id}
- Function/File: `delete_user` in `backend/app/modules/admin/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:delete`.
- Path params: user_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a user.

### GET /api/admin/users/{user_id}
- Function/File: `get_user` in `backend/app/modules/admin/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:read`.
- Path params: user_id: str
- Query params: None
- Request body: None
- Response body: AdminUserOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), is_active: bool, roles: list[str] (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a platform user and resolved roles by UUID.

### PUT /api/admin/users/{user_id}
- Function/File: `update_user` in `backend/app/modules/admin/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:update`.
- Path params: user_id: str
- Query params: None
- Request body: AdminUserUpdate {email: str | null (optional), password: str | null (optional), first_name: str | null (optional), last_name: str | null (optional), role_id: uuid | null (optional), is_active: bool | null (optional)}
- Response body: AdminUserOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), is_active: bool, roles: list[str] (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates email/role scope, hashes new password when provided, and replaces role assignment if role changes.

### GET /api/auth/access-token/verify
- Function/File: `verify_access_token` in `backend/app/modules/auth/router.py`
- Authentication required: No - inspects access-token cookie if present.
- Path params: None
- Query params: None
- Request body: None
- Response body: AccessTokenVerifyResponse {valid: bool, user_id: uuid | null (optional), user_type: str | null (optional), tenant_id: uuid | null (optional), roles: list[str] (optional), expires_at: str | null (optional)}
- Notable business logic: Decodes and validates the current access token (if present) and returns token state/claims.

### GET /api/auth/csrf
- Function/File: `csrf_cookie` in `backend/app/modules/auth/router.py`
- Authentication required: No.
- Path params: None
- Query params: None
- Request body: None
- Response body: dict[str, bool]
- Notable business logic: Ensures CSRF cookie issuance for double-submit protection flow.

### POST /api/auth/identity/check
- Function/File: `identity_check` in `backend/app/modules/auth/router.py`
- Authentication required: No.
- Path params: None
- Query params: None
- Request body: IdentityCheckRequest {email: str, password: str, tenant_id: uuid | null (optional)}
- Response body: IdentityCheckResponse {verified: bool, user_id: uuid | null (optional), user_type: str | null (optional)}
- Notable business logic: Performs constant-time credential verification with optional tenant scoping.

### POST /api/auth/impersonation/start
- Function/File: `start_impersonation` in `backend/app/modules/auth/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:impersonation:start`.
- Path params: None
- Query params: None
- Request body: ImpersonationStartRequest {tenant_id: uuid | null (optional), target_user_id: uuid | null (optional), reason: str | null (optional)}
- Response body: AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut | null (optional), impersonation: dict | null (optional), must_reset_password: bool (optional)}
- Notable business logic: Validates actor/target scope, starts impersonation session, rotates token family, and issues impersonated auth context.

### POST /api/auth/impersonation/stop
- Function/File: `stop_impersonation` in `backend/app/modules/auth/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer).
- Path params: None
- Query params: None
- Request body: None
- Response body: AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut | null (optional), impersonation: dict | null (optional), must_reset_password: bool (optional)}
- Notable business logic: Ends active impersonation session, rotates back to actor context, and reissues auth cookies.

### POST /api/auth/login
- Function/File: `login` in `backend/app/modules/auth/router.py`
- Authentication required: No - public auth bootstrap endpoint.
- Path params: None
- Query params: None
- Request body: LoginRequest {email: str, password: str}
- Response body: AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut | null (optional), impersonation: dict | null (optional), must_reset_password: bool (optional)}
- Notable business logic: Authenticates credentials, resolves permissions/tenant context, creates refresh-token family, and sets access/refresh/CSRF cookies.

### POST /api/auth/logout
- Function/File: `logout` in `backend/app/modules/auth/router.py`
- Authentication required: No - uses refresh cookie if present, then clears cookies.
- Path params: None
- Query params: None
- Request body: None
- Response body: LogoutResponse {success: bool (optional)}
- Notable business logic: Revokes refresh session when present and clears auth cookies.

### GET /api/auth/me
- Function/File: `me` in `backend/app/modules/auth/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer).
- Path params: None
- Query params: None
- Request body: None
- Response body: AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut | null (optional), impersonation: dict | null (optional), must_reset_password: bool (optional)}
- Notable business logic: Returns effective current user context including permissions, tenant, and impersonation metadata.

### POST /api/auth/password/change
- Function/File: `change_password` in `backend/app/modules/auth/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer).
- Path params: None
- Query params: None
- Request body: PasswordChangeRequest {current_password: str, new_password: str}
- Response body: PasswordChangeResponse {message: str (optional)}
- Notable business logic: Verifies current password, enforces password policy, updates password hash.

### POST /api/auth/password/reset
- Function/File: `reset_password` in `backend/app/modules/auth/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:manage`.
- Path params: None
- Query params: None
- Request body: PasswordResetRequest {user_id: uuid}
- Response body: PasswordResetResponse {temporary_password: str, message: str (optional)}
- Notable business logic: Admin-triggered reset generates a temporary password and marks user for forced reset.

### POST /api/auth/refresh
- Function/File: `refresh` in `backend/app/modules/auth/router.py`
- Authentication required: No - public auth bootstrap endpoint.
- Path params: None
- Query params: None
- Request body: None
- Response body: AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut | null (optional), impersonation: dict | null (optional), must_reset_password: bool (optional)}
- Notable business logic: Validates refresh token, performs rotation/replay detection, and issues new auth cookies.

### POST /api/auth/users/invite
- Function/File: `invite_user` in `backend/app/modules/auth/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `admin:users:create`.
- Path params: None
- Query params: None
- Request body: InviteUserRequest {email: str, username: str, user_type: str, tenant_id: uuid, role_names: list[str] (optional)}
- Response body: InviteUserResponse {user_id: uuid, email: str, username: str, temporary_password: str, must_reset_password: bool (optional), message: str (optional)}
- Notable business logic: Creates invited user with generated temporary password, role assignment, and must-reset-password flag.

### GET /api/health
- Function/File: `health` in `backend/app/main.py`
- Authentication required: No.
- Path params: None
- Query params: None
- Request body: None
- Response body: dict[str, str]
- Notable business logic: Simple readiness probe response.

### GET /api/hotel/audit/
- Function/File: `list_audit_logs` in `backend/app/modules/hotel/audit/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:audit:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional), action: str | null (optional), user_id: str | null (optional), date_from: datetime | null (optional), date_to: datetime | null (optional)
- Request body: None
- Response body: AuditLogListResponse {items: list[AuditLogOut], pagination: Pagination}
- Notable business logic: Applies tenant-scoped audit filters (action/user/date) with pagination.

### GET /api/hotel/audit/{audit_id}
- Function/File: `get_audit_log` in `backend/app/modules/hotel/audit/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:audit:read`.
- Path params: audit_id: str
- Query params: None
- Request body: None
- Response body: AuditLogOut {id: uuid, tenant_id: uuid | null (optional), user_id: uuid | null (optional), action: str, resource_type: str | null (optional), resource_id: uuid | null (optional), changes: dict | null (optional), ip_address: str | null (optional), user_agent: str | null (optional), impersonated_by: uuid | null (optional), created_at: datetime | null (optional)}
- Notable business logic: Loads one tenant-scoped audit record by UUID.

### GET /api/hotel/billing/invoices
- Function/File: `list_invoices` in `backend/app/modules/hotel/billing/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:billing:read`.
- Path params: None
- Query params: limit: int (optional)
- Request body: None
- Response body: list[HotelBillingInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime | null (optional), due_at: datetime | null (optional), paid_at: datetime | null (optional), notes: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}]
- Notable business logic: Lists tenant-scoped invoices ordered by newest with configurable limit.

### GET /api/hotel/billing/invoices/{invoice_id}
- Function/File: `get_invoice` in `backend/app/modules/hotel/billing/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:billing:read`.
- Path params: invoice_id: str
- Query params: None
- Request body: None
- Response body: HotelBillingInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime | null (optional), due_at: datetime | null (optional), paid_at: datetime | null (optional), notes: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a tenant-scoped invoice by UUID.

### GET /api/hotel/billing/summary
- Function/File: `get_billing_summary` in `backend/app/modules/hotel/billing/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:billing:read`.
- Path params: None
- Query params: limit: int (optional)
- Request body: None
- Response body: BillingSummary {subscription: HotelBillingSubscriptionOut | null (optional), plan: HotelBillingPlanOut | null (optional), invoices: list[HotelBillingInvoiceOut]}
- Notable business logic: Builds billing snapshot by combining active subscription, resolved plan, and recent invoices.

### GET /api/hotel/dashboard/summary
- Function/File: `get_dashboard_summary` in `backend/app/modules/hotel/dashboard/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:dashboard:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: HotelDashboardSummaryOut {total_guests: int, active_guests: int, total_rooms: int, occupied_rooms: int, occupancy_rate: float, open_incidents: int, open_helpdesk_tickets: int, active_kiosks: int, outstanding_balance_cents: int, recent_incidents: list[RecentIncidentOut]}
- Notable business logic: Computes hotel KPIs (guests/rooms/incidents/tickets/kiosks/balance) including occupancy-rate math.

### GET /api/hotel/guests/
- Function/File: `list_guests` in `backend/app/modules/hotel/guests/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:guests:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional), search: str | null (optional)
- Request body: None
- Response body: GuestListResponse {items: list[GuestOut], pagination: Pagination}
- Notable business logic: Tenant-scoped guest listing with search and pagination.

### POST /api/hotel/guests/
- Function/File: `create_guest` in `backend/app/modules/hotel/guests/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:guests:create`.
- Path params: None
- Query params: None
- Request body: GuestCreate {first_name: str, last_name: str, email: str | null (optional), phone: str | null (optional), status: str (optional), check_in_at: datetime | null (optional), check_out_at: datetime | null (optional), notes: str | null (optional)}
- Response body: GuestOut {id: uuid, tenant_id: uuid, first_name: str, last_name: str, email: str | null (optional), phone: str | null (optional), status: str, check_in_at: datetime | null (optional), check_out_at: datetime | null (optional), notes: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Creates a tenant guest record with lifecycle timestamps/status.

### DELETE /api/hotel/guests/{guest_id}
- Function/File: `delete_guest` in `backend/app/modules/hotel/guests/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:guests:delete`.
- Path params: guest_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a tenant-scoped guest.

### GET /api/hotel/guests/{guest_id}
- Function/File: `get_guest` in `backend/app/modules/hotel/guests/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:guests:read`.
- Path params: guest_id: str
- Query params: None
- Request body: None
- Response body: GuestOut {id: uuid, tenant_id: uuid, first_name: str, last_name: str, email: str | null (optional), phone: str | null (optional), status: str, check_in_at: datetime | null (optional), check_out_at: datetime | null (optional), notes: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches a tenant-scoped guest by UUID.

### PUT /api/hotel/guests/{guest_id}
- Function/File: `update_guest` in `backend/app/modules/hotel/guests/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:guests:update`.
- Path params: guest_id: str
- Query params: None
- Request body: GuestUpdate {first_name: str | null (optional), last_name: str | null (optional), email: str | null (optional), phone: str | null (optional), status: str | null (optional), check_in_at: datetime | null (optional), check_out_at: datetime | null (optional), notes: str | null (optional)}
- Response body: GuestOut {id: uuid, tenant_id: uuid, first_name: str, last_name: str, email: str | null (optional), phone: str | null (optional), status: str, check_in_at: datetime | null (optional), check_out_at: datetime | null (optional), notes: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Partial guest update across identity/contact/status/lifecycle fields.

### GET /api/hotel/helpdesk/
- Function/File: `list_tickets` in `backend/app/modules/hotel/helpdesk/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:support:read`.
- Path params: None
- Query params: limit: int (optional)
- Request body: None
- Response body: list[HotelHelpdeskOut {id: uuid, tenant_id: uuid | null (optional), requester_name: str | null (optional), requester_email: str | null (optional), subject: str, description: str | null (optional), status: str, priority: str, assigned_to: uuid | null (optional), closed_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}]
- Notable business logic: Lists recent tenant tickets with limit control.

### POST /api/hotel/helpdesk/
- Function/File: `create_ticket` in `backend/app/modules/hotel/helpdesk/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:support:create`.
- Path params: None
- Query params: None
- Request body: HotelHelpdeskCreate {requester_name: str | null (optional), requester_email: str | null (optional), subject: str, description: str | null (optional), priority: str (optional)}
- Response body: HotelHelpdeskOut {id: uuid, tenant_id: uuid | null (optional), requester_name: str | null (optional), requester_email: str | null (optional), subject: str, description: str | null (optional), status: str, priority: str, assigned_to: uuid | null (optional), closed_at: datetime | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Creates a tenant support ticket with default workflow values.

### GET /api/hotel/incidents/
- Function/File: `list_incidents` in `backend/app/modules/hotel/incidents/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:incidents:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional), search: str | null (optional), status: str | null (optional), severity: str | null (optional)
- Request body: None
- Response body: IncidentListResponse {items: list[IncidentOut], pagination: Pagination}
- Notable business logic: Tenant-scoped incident listing with search/status/severity filters and pagination.

### POST /api/hotel/incidents/
- Function/File: `create_incident` in `backend/app/modules/hotel/incidents/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:incidents:create`.
- Path params: None
- Query params: None
- Request body: IncidentCreate {title: str, description: str | null (optional), status: str (optional), severity: str (optional), category: str | null (optional), occurred_at: datetime | null (optional), resolved_at: datetime | null (optional), reported_by: uuid | null (optional)}
- Response body: IncidentOut {id: uuid, tenant_id: uuid, title: str, description: str | null (optional), status: str, severity: str, category: str | null (optional), occurred_at: datetime | null (optional), resolved_at: datetime | null (optional), reported_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Creates incident record with optional reporter and occurrence/resolution timestamps.

### DELETE /api/hotel/incidents/{incident_id}
- Function/File: `delete_incident` in `backend/app/modules/hotel/incidents/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:incidents:delete`.
- Path params: incident_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a tenant-scoped incident.

### GET /api/hotel/incidents/{incident_id}
- Function/File: `get_incident` in `backend/app/modules/hotel/incidents/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:incidents:read`.
- Path params: incident_id: str
- Query params: None
- Request body: None
- Response body: IncidentOut {id: uuid, tenant_id: uuid, title: str, description: str | null (optional), status: str, severity: str, category: str | null (optional), occurred_at: datetime | null (optional), resolved_at: datetime | null (optional), reported_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches tenant-scoped incident by UUID.

### PUT /api/hotel/incidents/{incident_id}
- Function/File: `update_incident` in `backend/app/modules/hotel/incidents/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:incidents:update`.
- Path params: incident_id: str
- Query params: None
- Request body: IncidentUpdate {title: str | null (optional), description: str | null (optional), status: str | null (optional), severity: str | null (optional), category: str | null (optional), occurred_at: datetime | null (optional), resolved_at: datetime | null (optional), reported_by: uuid | null (optional)}
- Response body: IncidentOut {id: uuid, tenant_id: uuid, title: str, description: str | null (optional), status: str, severity: str, category: str | null (optional), occurred_at: datetime | null (optional), resolved_at: datetime | null (optional), reported_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Partial incident update across status/severity/category/timestamps.

### GET /api/hotel/kiosks/
- Function/File: `list_kiosks` in `backend/app/modules/hotel/kiosk_settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:kiosks:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: KioskSettingListResponse {items: list[KioskSettingOut], pagination: Pagination}
- Notable business logic: Tenant-scoped kiosk listing with pagination.

### POST /api/hotel/kiosks/
- Function/File: `create_kiosk` in `backend/app/modules/hotel/kiosk_settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:kiosks:create`.
- Path params: None
- Query params: None
- Request body: KioskSettingCreate {name: str, location: str | null (optional), status: str (optional), device_id: str | null (optional)}
- Response body: KioskSettingOut {id: uuid, tenant_id: uuid, name: str, location: str | null (optional), status: str, device_id: str | null (optional), token_last4: str | null (optional), last_seen_at: datetime | null (optional), issued_token: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates device ID uniqueness, creates kiosk, and issues device token (hash + last4 stored).

### DELETE /api/hotel/kiosks/{kiosk_id}
- Function/File: `delete_kiosk` in `backend/app/modules/hotel/kiosk_settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:kiosks:delete`.
- Path params: kiosk_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a tenant-scoped kiosk.

### GET /api/hotel/kiosks/{kiosk_id}
- Function/File: `get_kiosk` in `backend/app/modules/hotel/kiosk_settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:kiosks:read`.
- Path params: kiosk_id: str
- Query params: None
- Request body: None
- Response body: KioskSettingOut {id: uuid, tenant_id: uuid, name: str, location: str | null (optional), status: str, device_id: str | null (optional), token_last4: str | null (optional), last_seen_at: datetime | null (optional), issued_token: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches tenant-scoped kiosk by UUID.

### PUT /api/hotel/kiosks/{kiosk_id}
- Function/File: `update_kiosk` in `backend/app/modules/hotel/kiosk_settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:kiosks:update`.
- Path params: kiosk_id: str
- Query params: None
- Request body: KioskSettingUpdate {name: str | null (optional), location: str | null (optional), status: str | null (optional), device_id: str | null (optional), rotate_token: bool | null (optional)}
- Response body: KioskSettingOut {id: uuid, tenant_id: uuid, name: str, location: str | null (optional), status: str, device_id: str | null (optional), token_last4: str | null (optional), last_seen_at: datetime | null (optional), issued_token: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Partial kiosk update with optional token rotation and device-ID uniqueness checks.

### GET /api/hotel/profile/
- Function/File: `get_profile` in `backend/app/modules/hotel/profile/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:profile:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: ProfileOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), user_type: str, created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Returns current hotel-user profile.

### PUT /api/hotel/profile/
- Function/File: `update_profile` in `backend/app/modules/hotel/profile/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:profile:update`.
- Path params: None
- Query params: None
- Request body: ProfileUpdate {first_name: str | null (optional), last_name: str | null (optional), current_password: str | null (optional), new_password: str | null (optional)}
- Response body: ProfileOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), user_type: str, created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Updates profile fields; password change requires current-password verification and hashing.

### GET /api/hotel/reports/
- Function/File: `list_reports` in `backend/app/modules/hotel/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:reports:read`.
- Path params: None
- Query params: date_from: datetime | null (optional), date_to: datetime | null (optional)
- Request body: None
- Response body: HotelReportsListResponse {items: list[ReportCard]}
- Notable business logic: Returns hotel report cards with date-window metric snapshots.

### GET /api/hotel/reports/exports/{export_id}
- Function/File: `get_export` in `backend/app/modules/hotel/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:reports:export`.
- Path params: export_id: str
- Query params: None
- Request body: None
- Response body: ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str | null (optional), download_path: str | null (optional), error_message: str | null (optional), created_at: datetime | null (optional), completed_at: datetime | null (optional)}
- Notable business logic: Returns export-job state and download path when completed.

### GET /api/hotel/reports/exports/{export_id}/download
- Function/File: `download_export` in `backend/app/modules/hotel/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:reports:export`.
- Path params: export_id: str
- Query params: None
- Request body: None
- Response body: None
- Notable business logic: Enforces export state checks before serving generated export artifact.

### GET /api/hotel/reports/{report_code}
- Function/File: `get_report` in `backend/app/modules/hotel/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:reports:read`.
- Path params: report_code: str
- Query params: date_from: datetime | null (optional), date_to: datetime | null (optional), status: str | null (optional), sort_by: str | null (optional), sort_order: str | null (optional)
- Request body: None
- Response body: ReportDetail {code: str, title: str, description: str, filters: dict[str, str | null] (optional), summary: list[ReportMetric], columns: list[ReportColumn], rows: list[dict[str, str | int | float | datetime | null]] (optional)}
- Notable business logic: Builds tenant-scoped report summary/rows with filters and row sorting.

### POST /api/hotel/reports/{report_code}/export
- Function/File: `export_report` in `backend/app/modules/hotel/reports/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:reports:export`.
- Path params: report_code: str
- Query params: None
- Request body: ReportExportRequest {format: str, date_from: datetime | null (optional), date_to: datetime | null (optional), status: str | null (optional), sort_by: str | null (optional), sort_order: str | null (optional)}
- Response body: ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str | null (optional), download_path: str | null (optional), error_message: str | null (optional), created_at: datetime | null (optional), completed_at: datetime | null (optional)}
- Notable business logic: Validates report+format and queues tenant-scoped asynchronous export job.

### GET /api/hotel/roles/
- Function/File: `list_roles` in `backend/app/modules/hotel/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:roles:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: list[HotelRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, tenant_id: uuid | null (optional), permissions: list[str] (optional)}]
- Notable business logic: Lists tenant-applicable roles (system + tenant custom) with permissions.

### POST /api/hotel/roles/
- Function/File: `create_role` in `backend/app/modules/hotel/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:roles:create`.
- Path params: None
- Query params: None
- Request body: RoleCreate {name: str, display_name: str, description: str | null (optional), permissions: list[str] (optional)}
- Response body: HotelRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, tenant_id: uuid | null (optional), permissions: list[str] (optional)}
- Notable business logic: Enforces per-tenant role-name uniqueness and validates hotel-scope permissions.

### GET /api/hotel/roles/permissions
- Function/File: `list_permissions` in `backend/app/modules/hotel/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:roles:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: list[PermissionOut {id: uuid, code: str, name: str, description: str | null (optional), resource: str, action: str}]
- Notable business logic: Lists hotel-scope permissions available for role assignment.

### DELETE /api/hotel/roles/{role_id}
- Function/File: `delete_role` in `backend/app/modules/hotel/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:roles:delete`.
- Path params: role_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Blocks system-role deletion; deletes tenant custom role.

### GET /api/hotel/roles/{role_id}
- Function/File: `get_role` in `backend/app/modules/hotel/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:roles:read`.
- Path params: role_id: str
- Query params: None
- Request body: None
- Response body: HotelRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, tenant_id: uuid | null (optional), permissions: list[str] (optional)}
- Notable business logic: Fetches a tenant-applicable role with resolved permissions.

### PUT /api/hotel/roles/{role_id}
- Function/File: `update_role` in `backend/app/modules/hotel/roles/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:roles:update`.
- Path params: role_id: str
- Query params: None
- Request body: HotelRoleUpdate {name: str | null (optional), display_name: str | null (optional), description: str | null (optional), permissions: list[str] | null (optional)}
- Response body: HotelRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional), is_system: bool, tenant_id: uuid | null (optional), permissions: list[str] (optional)}
- Notable business logic: Blocks system-role edits; validates permissions and replaces role-permission links.

### GET /api/hotel/rooms/
- Function/File: `list_rooms` in `backend/app/modules/hotel/rooms/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:rooms:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional), search: str | null (optional)
- Request body: None
- Response body: RoomListResponse {items: list[RoomOut], pagination: Pagination}
- Notable business logic: Tenant-scoped room listing with search and pagination.

### POST /api/hotel/rooms/
- Function/File: `create_room` in `backend/app/modules/hotel/rooms/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:rooms:create`.
- Path params: None
- Query params: None
- Request body: RoomCreate {number: str, room_type: str, floor: str | null (optional), status: str (optional), capacity: int | null (optional), rate_cents: int | null (optional), currency: str (optional), description: str | null (optional)}
- Response body: RoomOut {id: uuid, tenant_id: uuid, number: str, room_type: str, floor: str | null (optional), status: str, capacity: int | null (optional), rate_cents: int | null (optional), currency: str, description: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Creates room and enforces unique room number within tenant.

### DELETE /api/hotel/rooms/{room_id}
- Function/File: `delete_room` in `backend/app/modules/hotel/rooms/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:rooms:delete`.
- Path params: room_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a tenant-scoped room.

### GET /api/hotel/rooms/{room_id}
- Function/File: `get_room` in `backend/app/modules/hotel/rooms/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:rooms:read`.
- Path params: room_id: str
- Query params: None
- Request body: None
- Response body: RoomOut {id: uuid, tenant_id: uuid, number: str, room_type: str, floor: str | null (optional), status: str, capacity: int | null (optional), rate_cents: int | null (optional), currency: str, description: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches tenant-scoped room by UUID.

### PUT /api/hotel/rooms/{room_id}
- Function/File: `update_room` in `backend/app/modules/hotel/rooms/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:rooms:update`.
- Path params: room_id: str
- Query params: None
- Request body: RoomUpdate {number: str | null (optional), room_type: str | null (optional), floor: str | null (optional), status: str | null (optional), capacity: int | null (optional), rate_cents: int | null (optional), currency: str | null (optional), description: str | null (optional)}
- Response body: RoomOut {id: uuid, tenant_id: uuid, number: str, room_type: str, floor: str | null (optional), status: str, capacity: int | null (optional), rate_cents: int | null (optional), currency: str, description: str | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Partial room update with tenant-level room-number uniqueness validation.

### GET /api/hotel/settings/
- Function/File: `list_settings` in `backend/app/modules/hotel/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:settings:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: SettingListResponse {items: list[SettingOut], pagination: Pagination}
- Notable business logic: Returns paginated tenant settings.

### POST /api/hotel/settings/
- Function/File: `create_setting` in `backend/app/modules/hotel/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:settings:create`.
- Path params: None
- Query params: None
- Request body: SettingCreate {key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional)}
- Response body: SettingOut {id: uuid, key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional), updated_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Enforces unique (tenant,key) and records updater identity.

### DELETE /api/hotel/settings/{setting_id}
- Function/File: `delete_setting` in `backend/app/modules/hotel/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:settings:delete`.
- Path params: setting_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a tenant setting.

### GET /api/hotel/settings/{setting_id}
- Function/File: `get_setting` in `backend/app/modules/hotel/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:settings:read`.
- Path params: setting_id: str
- Query params: None
- Request body: None
- Response body: SettingOut {id: uuid, key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional), updated_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches tenant setting by UUID.

### PUT /api/hotel/settings/{setting_id}
- Function/File: `update_setting` in `backend/app/modules/hotel/settings/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:settings:update`.
- Path params: setting_id: str
- Query params: None
- Request body: SettingUpdate {value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional)}
- Response body: SettingOut {id: uuid, key: str, value: dict | list[unknown] | str | int | float | bool | null (optional), description: str | null (optional), updated_by: uuid | null (optional), created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Updates tenant setting value/description and tracks updated_by.

### GET /api/hotel/users/
- Function/File: `list_users` in `backend/app/modules/hotel/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:users:read`.
- Path params: None
- Query params: page: int (optional), limit: int (optional)
- Request body: None
- Response body: HotelUserListResponse {items: list[HotelUserOut], pagination: Pagination}
- Notable business logic: Returns paginated tenant users with aggregated role names.

### POST /api/hotel/users/
- Function/File: `create_user` in `backend/app/modules/hotel/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:users:create`.
- Path params: None
- Query params: None
- Request body: HotelUserCreate {email: str, password: str, first_name: str | null (optional), last_name: str | null (optional), role_id: uuid, is_active: bool (optional)}
- Response body: HotelUserOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), is_active: bool, roles: list[str], created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Enforces email uniqueness, hashes password, validates hotel-role scope, and creates user-role assignment.

### GET /api/hotel/users/roles
- Function/File: `list_roles` in `backend/app/modules/hotel/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:users:read`.
- Path params: None
- Query params: None
- Request body: None
- Response body: list[HotelRoleOut {id: uuid, name: str, display_name: str, description: str | null (optional)}]
- Notable business logic: Lists assignable hotel roles for tenant context.

### DELETE /api/hotel/users/{user_id}
- Function/File: `delete_user` in `backend/app/modules/hotel/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:users:delete`.
- Path params: user_id: str
- Query params: None
- Request body: None
- Response body: No content
- Notable business logic: Deletes a tenant user.

### GET /api/hotel/users/{user_id}
- Function/File: `get_user` in `backend/app/modules/hotel/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:users:read`.
- Path params: user_id: str
- Query params: None
- Request body: None
- Response body: HotelUserOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), is_active: bool, roles: list[str], created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Fetches tenant user and resolved role set by UUID.

### PUT /api/hotel/users/{user_id}
- Function/File: `update_user` in `backend/app/modules/hotel/users/router.py`
- Authentication required: Yes - JWT access token (cookie or Bearer). Permission: `hotel:users:update`.
- Path params: user_id: str
- Query params: None
- Request body: HotelUserUpdate {email: str | null (optional), password: str | null (optional), first_name: str | null (optional), last_name: str | null (optional), role_id: uuid | null (optional), is_active: bool | null (optional)}
- Response body: HotelUserOut {id: uuid, email: str, first_name: str | null (optional), last_name: str | null (optional), is_active: bool, roles: list[str], created_at: datetime | null (optional), updated_at: datetime | null (optional)}
- Notable business logic: Validates email/role scope, hashes new password when provided, and replaces role assignment if role changes.

## SECTION 2: DATABASE MODELS

Total model tables discovered: **21**.

### AuditLog (`audit_logs`)
- Defined in: `backend/app/models/audit.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`True`, default=`None`
  - `actor_user_id`: `UUID`, nullable=`True`, default=`None`
  - `acting_as_user_id`: `UUID`, nullable=`True`, default=`None`
  - `action`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `resource_type`: `VARCHAR(100)`, nullable=`True`, default=`None`
  - `resource_id`: `UUID`, nullable=`True`, default=`None`
  - `metadata`: `JSONB`, nullable=`True`, default=`None`
  - `ip_address`: `INET`, nullable=`True`, default=`None`
  - `user_agent`: `VARCHAR`, nullable=`True`, default=`None`
  - `impersonated_by`: `UUID`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `acting_as_user_id` -> `users.id` (on delete `SET NULL`); `actor_user_id` -> `users.id` (on delete `SET NULL`); `impersonated_by` -> `users.id` (on delete `SET NULL`); `tenant_id` -> `tenants.id` (on delete `SET NULL`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_audit_logs_acting_as_user_id` (`acting_as_user_id`)

### Guest (`guests`)
- Defined in: `backend/app/models/guest.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `first_name`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `last_name`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `email`: `VARCHAR(255)`, nullable=`True`, default=`None`
  - `phone`: `VARCHAR(40)`, nullable=`True`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`active`
  - `check_in_at`: `DATETIME`, nullable=`True`, default=`None`
  - `check_out_at`: `DATETIME`, nullable=`True`, default=`None`
  - `notes`: `TEXT`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_guests_email` (`email`); `ix_guests_tenant_id` (`tenant_id`)

### HelpdeskTicket (`helpdesk_tickets`)
- Defined in: `backend/app/models/helpdesk_ticket.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`True`, default=`None`
  - `requester_name`: `VARCHAR(120)`, nullable=`True`, default=`None`
  - `requester_email`: `VARCHAR(255)`, nullable=`True`, default=`None`
  - `subject`: `VARCHAR(200)`, nullable=`False`, default=`None`
  - `description`: `TEXT`, nullable=`True`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`open`
  - `priority`: `VARCHAR(30)`, nullable=`False`, default=`normal`
  - `assigned_to`: `UUID`, nullable=`True`, default=`None`
  - `closed_at`: `DATETIME`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `assigned_to` -> `users.id` (on delete `SET NULL`); `tenant_id` -> `tenants.id` (on delete `SET NULL`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: None
  - Migration-defined extras: `ix_helpdesk_tickets_tenant_id` (`tenant_id`); `ix_helpdesk_tickets_status` (`status`); `ix_helpdesk_tickets_priority` (`priority`)

### HotelSetting (`hotel_settings`)
- Defined in: `backend/app/models/hotel_setting.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `key`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `value`: `JSONB`, nullable=`True`, default=`None`
  - `description`: `VARCHAR(255)`, nullable=`True`, default=`None`
  - `updated_by`: `UUID`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `tenant_id` -> `tenants.id` (on delete `CASCADE`); `updated_by` -> `users.id` (on delete `SET NULL`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_hotel_settings_tenant_id` (`tenant_id`)
  - Migration-defined extras: unique `uq_hotel_settings_tenant_key` and index `ix_hotel_settings_key` from migration

### ImpersonationSession (`impersonation_sessions`)
- Defined in: `backend/app/models/audit.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `actor_user_id`: `UUID`, nullable=`False`, default=`None`
  - `acting_as_user_id`: `UUID`, nullable=`False`, default=`None`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `refresh_token_family_id`: `UUID`, nullable=`True`, default=`None`
  - `reason`: `VARCHAR`, nullable=`True`, default=`None`
  - `started_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `ended_at`: `DATETIME`, nullable=`True`, default=`None`
  - `ip_address`: `INET`, nullable=`True`, default=`None`
- Relationships:
  - Foreign keys: `acting_as_user_id` -> `users.id` (on delete `CASCADE`); `actor_user_id` -> `users.id` (on delete `CASCADE`); `refresh_token_family_id` -> `refresh_token_families.id` (on delete `SET NULL`); `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: `refresh_tokens.impersonation_session_id` (on delete `SET NULL`)
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: None

### Incident (`incidents`)
- Defined in: `backend/app/models/incident.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `title`: `VARCHAR(200)`, nullable=`False`, default=`None`
  - `description`: `TEXT`, nullable=`True`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`open`
  - `severity`: `VARCHAR(30)`, nullable=`False`, default=`medium`
  - `category`: `VARCHAR(80)`, nullable=`True`, default=`None`
  - `occurred_at`: `DATETIME`, nullable=`True`, default=`None`
  - `resolved_at`: `DATETIME`, nullable=`True`, default=`None`
  - `reported_by`: `UUID`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `reported_by` -> `users.id` (on delete `SET NULL`); `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_incidents_tenant_id` (`tenant_id`)
  - Migration-defined extras: `ix_incidents_status` (`status`); `ix_incidents_severity` (`severity`)

### Invoice (`invoices`)
- Defined in: `backend/app/models/invoice.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `subscription_id`: `UUID`, nullable=`False`, default=`None`
  - `invoice_number`: `VARCHAR(50)`, nullable=`False`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`issued`
  - `amount_cents`: `INTEGER`, nullable=`False`, default=`None`
  - `currency`: `VARCHAR(3)`, nullable=`False`, default=`USD`
  - `issued_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `due_at`: `DATETIME`, nullable=`True`, default=`None`
  - `paid_at`: `DATETIME`, nullable=`True`, default=`None`
  - `notes`: `TEXT`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `subscription_id` -> `subscriptions.id` (on delete `CASCADE`); `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_invoices_invoice_number` (`invoice_number`) UNIQUE; `ix_invoices_subscription_id` (`subscription_id`); `ix_invoices_tenant_id` (`tenant_id`)

### Kiosk (`kiosks`)
- Defined in: `backend/app/models/kiosk.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `name`: `VARCHAR(120)`, nullable=`False`, default=`None`
  - `location`: `VARCHAR(255)`, nullable=`True`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`active`
  - `device_id`: `VARCHAR(80)`, nullable=`True`, default=`None`
  - `token_hash`: `VARCHAR(64)`, nullable=`False`, default=`None`
  - `token_last4`: `VARCHAR(4)`, nullable=`True`, default=`None`
  - `last_seen_at`: `DATETIME`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_kiosks_device_id` (`device_id`) UNIQUE; `ix_kiosks_tenant_id` (`tenant_id`)

### Permission (`permissions`)
- Defined in: `backend/app/models/rbac.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `code`: `VARCHAR(255)`, nullable=`False`, default=`None`
  - `name`: `VARCHAR(255)`, nullable=`False`, default=`None`
  - `description`: `TEXT`, nullable=`True`, default=`None`
  - `scope`: `VARCHAR(20)`, nullable=`False`, default=`None`
  - `resource`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `action`: `VARCHAR(50)`, nullable=`False`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: None
  - Referenced by: `role_permissions.permission_id` (on delete `CASCADE`)
- Constraints / indexes:
  - Constraints: primary key (`id`); unique `(unnamed)` (`code`)
  - ORM indexes: None

### Plan (`plans`)
- Defined in: `backend/app/models/plan.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `name`: `VARCHAR(120)`, nullable=`False`, default=`None`
  - `code`: `VARCHAR(80)`, nullable=`False`, default=`None`
  - `description`: `TEXT`, nullable=`True`, default=`None`
  - `price_cents`: `INTEGER`, nullable=`False`, default=`None`
  - `currency`: `VARCHAR(3)`, nullable=`False`, default=`USD`
  - `billing_interval`: `VARCHAR(20)`, nullable=`False`, default=`monthly`
  - `is_active`: `BOOLEAN`, nullable=`False`, default=`True`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: None
  - Referenced by: `subscriptions.plan_id` (on delete `CASCADE`)
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_plans_code` (`code`) UNIQUE

### PlatformSetting (`platform_settings`)
- Defined in: `backend/app/models/platform_setting.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `key`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `value`: `JSONB`, nullable=`True`, default=`None`
  - `description`: `VARCHAR(255)`, nullable=`True`, default=`None`
  - `updated_by`: `UUID`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `updated_by` -> `users.id` (on delete `SET NULL`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_platform_settings_key` (`key`) UNIQUE

### RefreshTokenFamily (`refresh_token_families`)
- Defined in: `backend/app/models/token.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`gen_random_uuid()`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `user_id`: `UUID`, nullable=`False`, default=`None`
  - `parent_family_id`: `UUID`, nullable=`True`, default=`None`
  - `created_by_user_id`: `UUID`, nullable=`True`, default=`None`
  - `revoked_at`: `DATETIME`, nullable=`True`, default=`None`
  - `revoke_reason`: `VARCHAR(255)`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `created_by_user_id` -> `users.id` (on delete `SET NULL`); `parent_family_id` -> `refresh_token_families.id` (on delete `SET NULL`); `tenant_id` -> `tenants.id` (on delete `RESTRICT`); `user_id` -> `users.id` (on delete `CASCADE`)
  - Referenced by: `impersonation_sessions.refresh_token_family_id` (on delete `SET NULL`); `refresh_token_families.parent_family_id` (on delete `SET NULL`); `refresh_tokens.family_id` (on delete `CASCADE`)
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_refresh_token_families_tenant_id` (`tenant_id`); `ix_refresh_token_families_user_id` (`user_id`)

### RefreshToken (`refresh_tokens`)
- Defined in: `backend/app/models/token.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `user_id`: `UUID`, nullable=`False`, default=`None`
  - `tenant_id`: `UUID`, nullable=`True`, default=`None`
  - `family_id`: `UUID`, nullable=`True`, default=`None`
  - `jti`: `VARCHAR(36)`, nullable=`False`, default=`None`
  - `token_hash`: `VARCHAR(64)`, nullable=`False`, default=`None`
  - `issued_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `expires_at`: `DATETIME`, nullable=`False`, default=`None`
  - `revoked_at`: `DATETIME`, nullable=`True`, default=`None`
  - `rotated_at`: `DATETIME`, nullable=`True`, default=`None`
  - `replaced_by_jti`: `VARCHAR(36)`, nullable=`True`, default=`None`
  - `ip_address`: `INET`, nullable=`True`, default=`None`
  - `user_agent`: `VARCHAR`, nullable=`True`, default=`None`
  - `impersonation_session_id`: `UUID`, nullable=`True`, default=`None`
  - `impersonated_by_user_id`: `UUID`, nullable=`True`, default=`None`
- Relationships:
  - Foreign keys: `family_id` -> `refresh_token_families.id` (on delete `CASCADE`); `impersonated_by_user_id` -> `users.id` (on delete `SET NULL`); `impersonation_session_id` -> `impersonation_sessions.id` (on delete `SET NULL`); `tenant_id` -> `tenants.id` (on delete `CASCADE`); `user_id` -> `users.id` (on delete `CASCADE`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`); unique `(unnamed)` (`token_hash`); unique `(unnamed)` (`jti`)
  - ORM indexes: `ix_refresh_tokens_family_id` (`family_id`)
  - Migration-defined extras: index `ix_refresh_tokens_impersonation_session_id` from migration

### ReportExport (`report_exports`)
- Defined in: `backend/app/models/report_export.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `report_code`: `VARCHAR(80)`, nullable=`False`, default=`None`
  - `scope`: `VARCHAR(20)`, nullable=`False`, default=`admin`
  - `export_format`: `VARCHAR(10)`, nullable=`False`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`pending`
  - `requested_by`: `UUID`, nullable=`True`, default=`None`
  - `tenant_id`: `UUID`, nullable=`True`, default=`None`
  - `filters`: `JSONB`, nullable=`True`, default=`None`
  - `file_name`: `VARCHAR(255)`, nullable=`True`, default=`None`
  - `file_path`: `VARCHAR(500)`, nullable=`True`, default=`None`
  - `error_message`: `TEXT`, nullable=`True`, default=`None`
  - `completed_at`: `DATETIME`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `requested_by` -> `users.id` (on delete `SET NULL`); `tenant_id` -> `tenants.id` (on delete `SET NULL`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_report_exports_report_code` (`report_code`)
  - Migration-defined extras: index `ix_report_exports_status` from migration

### RolePermission (`role_permissions`)
- Defined in: `backend/app/models/rbac.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `role_id`: `UUID`, nullable=`False`, default=`None`
  - `permission_id`: `UUID`, nullable=`False`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `permission_id` -> `permissions.id` (on delete `CASCADE`); `role_id` -> `roles.id` (on delete `CASCADE`)
  - Referenced by: None
  - Many-to-many: Junction table for many-to-many relationship.
- Constraints / indexes:
  - Constraints: primary key (`id`); unique `uq_role_permission` (`role_id`, `permission_id`)
  - ORM indexes: None

### Role (`roles`)
- Defined in: `backend/app/models/rbac.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `name`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `display_name`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `description`: `TEXT`, nullable=`True`, default=`None`
  - `role_type`: `VARCHAR(20)`, nullable=`False`, default=`None`
  - `is_system`: `BOOLEAN`, nullable=`False`, default=`False`
  - `tenant_id`: `UUID`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: `role_permissions.role_id` (on delete `CASCADE`); `user_roles.role_id` (on delete `CASCADE`)
- Constraints / indexes:
  - Constraints: unique `unique_role_per_context` (`name`, `role_type`, `tenant_id`); primary key (`id`)
  - ORM indexes: None

### Room (`rooms`)
- Defined in: `backend/app/models/room.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `number`: `VARCHAR(30)`, nullable=`False`, default=`None`
  - `room_type`: `VARCHAR(80)`, nullable=`False`, default=`None`
  - `floor`: `VARCHAR(20)`, nullable=`True`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`available`
  - `capacity`: `INTEGER`, nullable=`True`, default=`None`
  - `rate_cents`: `INTEGER`, nullable=`True`, default=`None`
  - `currency`: `VARCHAR(3)`, nullable=`False`, default=`USD`
  - `description`: `TEXT`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: None
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_rooms_tenant_id` (`tenant_id`)
  - Migration-defined extras: unique index `ix_rooms_tenant_number` (tenant_id, number) from migration

### Subscription (`subscriptions`)
- Defined in: `backend/app/models/subscription.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `tenant_id`: `UUID`, nullable=`False`, default=`None`
  - `plan_id`: `UUID`, nullable=`False`, default=`None`
  - `status`: `VARCHAR(30)`, nullable=`False`, default=`active`
  - `start_date`: `DATETIME`, nullable=`False`, default=`now()`
  - `current_period_start`: `DATETIME`, nullable=`False`, default=`now()`
  - `current_period_end`: `DATETIME`, nullable=`True`, default=`None`
  - `cancel_at`: `DATETIME`, nullable=`True`, default=`None`
  - `canceled_at`: `DATETIME`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `plan_id` -> `plans.id` (on delete `CASCADE`); `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: `invoices.subscription_id` (on delete `CASCADE`)
- Constraints / indexes:
  - Constraints: primary key (`id`)
  - ORM indexes: `ix_subscriptions_plan_id` (`plan_id`); `ix_subscriptions_tenant_id` (`tenant_id`)

### Tenant (`tenants`)
- Defined in: `backend/app/models/tenant.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `name`: `VARCHAR(255)`, nullable=`False`, default=`None`
  - `slug`: `VARCHAR(100)`, nullable=`False`, default=`None`
  - `status`: `VARCHAR(50)`, nullable=`False`, default=`active`
  - `subscription_tier`: `VARCHAR(50)`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: None
  - Referenced by: `audit_logs.tenant_id` (on delete `SET NULL`); `guests.tenant_id` (on delete `CASCADE`); `helpdesk_tickets.tenant_id` (on delete `SET NULL`); `hotel_settings.tenant_id` (on delete `CASCADE`); `impersonation_sessions.tenant_id` (on delete `CASCADE`); `incidents.tenant_id` (on delete `CASCADE`); `invoices.tenant_id` (on delete `CASCADE`); `kiosks.tenant_id` (on delete `CASCADE`); `refresh_token_families.tenant_id` (on delete `RESTRICT`); `refresh_tokens.tenant_id` (on delete `CASCADE`); `report_exports.tenant_id` (on delete `SET NULL`); `roles.tenant_id` (on delete `CASCADE`); `rooms.tenant_id` (on delete `CASCADE`); `subscriptions.tenant_id` (on delete `CASCADE`); `users.tenant_id` (on delete `CASCADE`)
- Constraints / indexes:
  - Constraints: primary key (`id`); unique `(unnamed)` (`slug`)
  - ORM indexes: None

### UserRole (`user_roles`)
- Defined in: `backend/app/models/rbac.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `user_id`: `UUID`, nullable=`False`, default=`None`
  - `role_id`: `UUID`, nullable=`False`, default=`None`
  - `assigned_by`: `UUID`, nullable=`True`, default=`None`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `assigned_by` -> `users.id` (on delete `NO ACTION`); `role_id` -> `roles.id` (on delete `CASCADE`); `user_id` -> `users.id` (on delete `CASCADE`)
  - Referenced by: None
  - Many-to-many: Junction table for many-to-many relationship.
- Constraints / indexes:
  - Constraints: primary key (`id`); unique `uq_user_role` (`user_id`, `role_id`)
  - ORM indexes: None

### User (`users`)
- Defined in: `backend/app/models/user.py`
- Columns:
  - `id`: `UUID`, nullable=`False`, default=`uuid4`
  - `email`: `VARCHAR(320)`, nullable=`False`, default=`None`
  - `username`: `VARCHAR(120)`, nullable=`False`, default=`None`
  - `password_hash`: `VARCHAR(255)`, nullable=`False`, default=`None`
  - `first_name`: `VARCHAR(100)`, nullable=`True`, default=`None`
  - `last_name`: `VARCHAR(100)`, nullable=`True`, default=`None`
  - `user_type`: `VARCHAR(20)`, nullable=`False`, default=`None`
  - `domain`: `VARCHAR(120)`, nullable=`True`, default=`None`
  - `must_reset_password`: `BOOLEAN`, nullable=`False`, default=`false`
  - `invited_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `tenant_id`: `UUID`, nullable=`True`, default=`None`
  - `is_active`: `BOOLEAN`, nullable=`False`, default=`True`
  - `created_at`: `DATETIME`, nullable=`False`, default=`now()`
  - `updated_at`: `DATETIME`, nullable=`False`, default=`now()`
- Relationships:
  - Foreign keys: `tenant_id` -> `tenants.id` (on delete `CASCADE`)
  - Referenced by: `audit_logs.acting_as_user_id` (on delete `SET NULL`); `audit_logs.actor_user_id` (on delete `SET NULL`); `audit_logs.impersonated_by` (on delete `SET NULL`); `helpdesk_tickets.assigned_to` (on delete `SET NULL`); `hotel_settings.updated_by` (on delete `SET NULL`); `impersonation_sessions.acting_as_user_id` (on delete `CASCADE`); `impersonation_sessions.actor_user_id` (on delete `CASCADE`); `incidents.reported_by` (on delete `SET NULL`); `platform_settings.updated_by` (on delete `SET NULL`); `refresh_token_families.created_by_user_id` (on delete `SET NULL`); `refresh_token_families.user_id` (on delete `CASCADE`); `refresh_tokens.impersonated_by_user_id` (on delete `SET NULL`); `refresh_tokens.user_id` (on delete `CASCADE`); `report_exports.requested_by` (on delete `SET NULL`); `user_roles.assigned_by` (on delete `NO ACTION`); `user_roles.user_id` (on delete `CASCADE`)
- Constraints / indexes:
  - Constraints: primary key (`id`); unique `uq_users_tenant_username` (`tenant_id`, `username`)
  - ORM indexes: `ix_users_email` (`email`) UNIQUE
  - Migration-defined extras: check `check_tenant_for_hotel_user` and `ck_users_user_type` from migrations

## SECTION 3: BUSINESS LOGIC

- `backend/app/modules/auth/service.py`: End-to-end auth workflows: login, refresh rotation, logout revocation, impersonation start/stop, invite flow, password change/reset, tenant-context resolution, and auth response assembly.
- `backend/app/modules/auth/refresh_tokens.py`: Refresh-token family model: token hashing, JTI tracking, rotation, replay detection, family-wide revoke, and token parsing.
- `backend/app/modules/auth/tokens.py`: Typed JWT claim creation/validation, strict access-token decoding, cookie issue/clear helpers for access/refresh/CSRF.
- `backend/app/modules/auth/passwords.py`: Password policy checks and temporary-password generation for reset/invite flows.
- `backend/app/core/security.py`: Constant-time password verification, bcrypt hashing, JWT primitives, refresh-token hashing, and CSRF token generation.
- `backend/app/modules/admin/dashboard/service.py`: Platform KPI aggregation (tenant/subscription/ticket counts, revenue/balance metrics, recent hotels).
- `backend/app/modules/hotel/dashboard/service.py`: Hotel KPI aggregation and occupancy-rate computation from room/guest/incident/helpdesk/kiosk/billing data.
- `backend/app/modules/admin/reports/service.py`: Admin report definitions, metric calculation, row materialization, filter application, row sorting, and export-job creation.
- `backend/app/modules/hotel/reports/service.py`: Tenant-scoped report definitions/metrics/rows, shared filter+sort logic, and tenant export-job creation.
- `backend/app/workers/report_exports.py`: Background poller that drains pending exports, rebuilds report payloads, writes files via storage layer, and manages export status transitions (`pending` -> `processing` -> `completed`/`failed`).
- `backend/app/core/storage.py`: Export artifact generation (CSV/XLSX/PDF), value formatting/truncation, and filesystem persistence.
- `backend/app/modules/audit/hooks.py` + `backend/app/modules/audit/context.py` + `backend/app/modules/audit/service.py`: Request-scoped audit context capture and normalized audit-log persistence utilities.
- `backend/app/modules/admin/hotels/service.py`: Slug normalization (`slugify`) and uniqueness enforcement for create/update.
- `backend/app/modules/admin/plans/service.py`: Plan-code normalization (`normalize_code`) and unique-code validation.
- `backend/app/modules/admin/invoices/service.py`: Invoice-number generation, cross-entity consistency checks (tenant/subscription), currency normalization, and uniqueness validation.
- `backend/app/modules/admin/subscriptions/service.py`: Billing-period derivation from plan interval (`_derive_end_date`) and cancellation timestamp behavior on status changes.
- `backend/app/modules/admin/kiosks/service.py` + `backend/app/modules/hotel/kiosk_settings/service.py`: Kiosk credential issuance/rotation, token hashing, and device-id uniqueness checks.
- `backend/app/modules/admin/roles/service.py` + `backend/app/modules/hotel/roles/service.py`: Permission-code validation, role-permission link replacement, and system-role immutability/deletion guards.
- `backend/app/modules/admin/users/service.py` + `backend/app/modules/hotel/users/service.py`: Email uniqueness, password hashing, role-scope validation, and user-role assignment replacement.
- `backend/app/modules/admin/profile/service.py` + `backend/app/modules/hotel/profile/service.py`: Current-password verification gate for password change plus profile mutation logic.
- `backend/app/modules/hotel/rooms/service.py`: Tenant-scoped room-number uniqueness checks beyond schema-level constraints.
- `backend/app/modules/admin/settings/service.py` + `backend/app/modules/hotel/settings/service.py`: Key uniqueness enforcement (global or tenant-scoped) and updater attribution.
- `backend/app/core/permissions.py`: Wildcard permission implication logic, permission-key validation, role/tenant scope enforcement helpers.
- `backend/app/middleware/csrf.py`: Origin/Referer allowlist checks, double-submit token validation, and automatic CSRF cookie issuance.
- `backend/app/core/config.py`: Startup guardrails for secret strength, cookie/CORS safety, token TTL bounds, and seed restrictions.
- `backend/app/core/seed.py`: Deterministic seeding orchestration with profile/run-id control and multi-entity bootstrap data generation.
- `backend/app/modules/tenant/middleware.py` + `backend/app/modules/tenant/context.py`: Request tenant-context derivation and propagation used by hotel-scoped business rules.

## SECTION 4: AUTHENTICATION & AUTHORIZATION

- Authentication uses JWT access tokens and refresh tokens; access token is read from `access_token` cookie or Bearer header (`JwtPayloadMiddleware`).
- Access tokens include user id, user type, roles, optional tenant context, and optional impersonation context.
- Refresh tokens support rotation and family-based revocation; reuse of a rotated token revokes the entire family.
- CSRF protection uses double-submit cookie (`csrf_token`) + `X-CSRF-Token` header, with Origin/Referer checks; login/refresh are exempt.
- Route authorization is RBAC-based using permission codes (`scope:resource:action`) enforced by `require_permission(...)`.
- Permissions support wildcard matching (`*`, prefix wildcard, and component wildcard).
- Most routes require authenticated user context (115/122); public routes are auth bootstrap/introspection/health endpoints.

## SECTION 5: DATABASE SETUP

- DB connection is configured via `DATABASE_URL` and SQLAlchemy async engine (`backend/app/core/database.py`).
- Project dependencies and schema types indicate PostgreSQL as primary target (`asyncpg`, JSONB, UUID, INET).
- Alembic migrations live under `backend/migrations/versions`; latest revision file is `0021_backfill_refresh_token_families.py`.
- Docker support exists via `backend/Dockerfile` (single container running uvicorn); no docker-compose file was found.
- Seed data exists and can run on startup (`SEED_DATA=true`) or via scripts in `backend/app/scripts/`.

## SECTION 6: CONFIGURATION & INFRASTRUCTURE

- Environment variables (from `backend/app/core/config.py`): `APP_NAME`, `ENVIRONMENT`, `DATABASE_URL`, `JWT_SECRET`, `JWT_ALGORITHM`, `JWT_ACCESS_TTL_MINUTES`, `JWT_REFRESH_TTL_DAYS`, `COOKIE_SECURE`, `COOKIE_DOMAIN`, `COOKIE_SAMESITE`, `CORS_ORIGINS`, `SEED_DATA`, `SEED_PROFILE`, `SEED_RUN_ID`, `SEED_REPLACE_TARGET`, `REPORTS_STORAGE_PATH`, `REPORT_EXPORT_POLL_SECONDS`, `REPORT_EXPORT_BATCH_SIZE`, `ADMIN_SEED_EMAIL`, `ADMIN_SEED_PASSWORD`, `HOTEL_SEED_EMAIL`, `HOTEL_SEED_PASSWORD`.
- CORS is enabled globally with `allow_origins=settings.cors_origins`, credentials enabled, and all methods/headers allowed.
- Security middleware stack includes security headers, tenant context, JWT payload context, and CSRF middleware.
- No outbound third-party HTTP API integrations were found; third-party packages are infrastructure/utility libraries only.

## SECTION 7: SUMMARY TABLE

| Endpoint | Method | Path | Request Shape | Response Shape | Has Business Logic Beyond CRUD |
| --- | --- | --- | --- | --- | --- |
| list_audit_logs | GET | /api/admin/audit/ | path[none]; query[page: int (optional); limit: int (optional); user_id: str \| null (optional); tenant_id: str \| null (optional); action: str \| null (optional); resource_type: str \| null (optional); date_from: datetime \| null (optional); date_to: datetime \| null (optional)]; body[None] | AuditLogListResponse {items: list[AuditLogOut], pagination: Pagination} | Yes |
| get_audit_log | GET | /api/admin/audit/{audit_id} | path[audit_id: str]; query[none]; body[None] | AuditLogOut {id: uuid, tenant_id: uuid \| null (optional), user_id: uuid \| null (optional), action: str, resource_type: str \| null (optional), resource_id: uuid \| null (optional), changes: dict \| null (optional), ip_address: str \| null (optional), user_agent: str \| null (optional), impersonated_by: uuid \| null (optional), created_at: datetime \| null (optional)} | Yes |
| get_dashboard_summary | GET | /api/admin/dashboard/summary | path[none]; query[none]; body[None] | AdminDashboardSummaryOut {total_hotels: int, active_hotels: int, active_subscriptions: int, open_helpdesk_tickets: int, monthly_revenue_cents: int, outstanding_balance_cents: int, new_hotels_last_30_days: int, recent_hotels: list[RecentHotelOut]} | Yes |
| list_tickets | GET | /api/admin/helpdesk/ | path[none]; query[page: int (optional); limit: int (optional); status: str \| null (optional); priority: str \| null (optional); tenant_id: str \| null (optional)]; body[None] | HelpdeskListResponse {items: list[AdminHelpdeskOut], pagination: Pagination} | No |
| create_ticket | POST | /api/admin/helpdesk/ | path[none]; query[none]; body[AdminHelpdeskCreate {tenant_id: uuid \| null (optional), requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str, description: str \| null (optional), status: str (optional), priority: str (optional), assigned_to: uuid \| null (optional)}] | AdminHelpdeskOut {id: uuid, tenant_id: uuid \| null (optional), tenant_name: str \| null (optional), requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str, description: str \| null (optional), status: str, priority: str, assigned_to: uuid \| null (optional), assignee_email: str \| null (optional), closed_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_ticket | DELETE | /api/admin/helpdesk/{ticket_id} | path[ticket_id: str]; query[none]; body[None] | No content | No |
| get_ticket | GET | /api/admin/helpdesk/{ticket_id} | path[ticket_id: str]; query[none]; body[None] | AdminHelpdeskOut {id: uuid, tenant_id: uuid \| null (optional), tenant_name: str \| null (optional), requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str, description: str \| null (optional), status: str, priority: str, assigned_to: uuid \| null (optional), assignee_email: str \| null (optional), closed_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_ticket | PUT | /api/admin/helpdesk/{ticket_id} | path[ticket_id: str]; query[none]; body[HelpdeskUpdate {tenant_id: uuid \| null (optional), requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str \| null (optional), description: str \| null (optional), status: str \| null (optional), priority: str \| null (optional), assigned_to: uuid \| null (optional), closed_at: datetime \| null (optional)}] | AdminHelpdeskOut {id: uuid, tenant_id: uuid \| null (optional), tenant_name: str \| null (optional), requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str, description: str \| null (optional), status: str, priority: str, assigned_to: uuid \| null (optional), assignee_email: str \| null (optional), closed_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_hotels | GET | /api/admin/hotels/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | HotelListResponse {items: list[HotelOut], pagination: Pagination} | No |
| create_hotel | POST | /api/admin/hotels/ | path[none]; query[none]; body[HotelCreate {name: str, slug: str \| null (optional), status: str (optional), subscription_tier: str \| null (optional)}] | HotelOut {id: uuid, name: str, slug: str, status: str, subscription_tier: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_hotel | DELETE | /api/admin/hotels/{tenant_id} | path[tenant_id: str]; query[none]; body[None] | No content | No |
| get_hotel | GET | /api/admin/hotels/{tenant_id} | path[tenant_id: str]; query[none]; body[None] | HotelOut {id: uuid, name: str, slug: str, status: str, subscription_tier: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_hotel | PUT | /api/admin/hotels/{tenant_id} | path[tenant_id: str]; query[none]; body[HotelUpdate {name: str \| null (optional), slug: str \| null (optional), status: str \| null (optional), subscription_tier: str \| null (optional)}] | HotelOut {id: uuid, name: str, slug: str, status: str, subscription_tier: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_invoices | GET | /api/admin/invoices/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | InvoiceListResponse {items: list[AdminInvoiceOut], pagination: Pagination} | No |
| create_invoice | POST | /api/admin/invoices/ | path[none]; query[none]; body[InvoiceCreate {tenant_id: uuid, subscription_id: uuid, invoice_number: str \| null (optional), status: str (optional), amount_cents: int, currency: str (optional), issued_at: datetime \| null (optional), due_at: datetime \| null (optional), paid_at: datetime \| null (optional), notes: str \| null (optional)}] | AdminInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime \| null (optional), due_at: datetime \| null (optional), paid_at: datetime \| null (optional), notes: str \| null (optional), tenant_name: str \| null (optional), plan_name: str \| null (optional), plan_code: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_invoice | DELETE | /api/admin/invoices/{invoice_id} | path[invoice_id: str]; query[none]; body[None] | No content | No |
| get_invoice | GET | /api/admin/invoices/{invoice_id} | path[invoice_id: str]; query[none]; body[None] | AdminInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime \| null (optional), due_at: datetime \| null (optional), paid_at: datetime \| null (optional), notes: str \| null (optional), tenant_name: str \| null (optional), plan_name: str \| null (optional), plan_code: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_invoice | PUT | /api/admin/invoices/{invoice_id} | path[invoice_id: str]; query[none]; body[InvoiceUpdate {tenant_id: uuid \| null (optional), subscription_id: uuid \| null (optional), invoice_number: str \| null (optional), status: str \| null (optional), amount_cents: int \| null (optional), currency: str \| null (optional), issued_at: datetime \| null (optional), due_at: datetime \| null (optional), paid_at: datetime \| null (optional), notes: str \| null (optional)}] | AdminInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime \| null (optional), due_at: datetime \| null (optional), paid_at: datetime \| null (optional), notes: str \| null (optional), tenant_name: str \| null (optional), plan_name: str \| null (optional), plan_code: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_kiosks | GET | /api/admin/kiosks/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | KioskListResponse {items: list[KioskOut], pagination: Pagination} | No |
| create_kiosk | POST | /api/admin/kiosks/ | path[none]; query[none]; body[KioskCreate {tenant_id: uuid, name: str, location: str \| null (optional), status: str (optional), device_id: str \| null (optional)}] | KioskOut {id: uuid, tenant_id: uuid, tenant_name: str \| null (optional), name: str, location: str \| null (optional), status: str, device_id: str \| null (optional), token_last4: str \| null (optional), last_seen_at: datetime \| null (optional), issued_token: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_kiosk | DELETE | /api/admin/kiosks/{kiosk_id} | path[kiosk_id: str]; query[none]; body[None] | No content | No |
| get_kiosk | GET | /api/admin/kiosks/{kiosk_id} | path[kiosk_id: str]; query[none]; body[None] | KioskOut {id: uuid, tenant_id: uuid, tenant_name: str \| null (optional), name: str, location: str \| null (optional), status: str, device_id: str \| null (optional), token_last4: str \| null (optional), last_seen_at: datetime \| null (optional), issued_token: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_kiosk | PUT | /api/admin/kiosks/{kiosk_id} | path[kiosk_id: str]; query[none]; body[KioskUpdate {name: str \| null (optional), location: str \| null (optional), status: str \| null (optional), device_id: str \| null (optional), rotate_token: bool \| null (optional)}] | KioskOut {id: uuid, tenant_id: uuid, tenant_name: str \| null (optional), name: str, location: str \| null (optional), status: str, device_id: str \| null (optional), token_last4: str \| null (optional), last_seen_at: datetime \| null (optional), issued_token: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_plans | GET | /api/admin/plans/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | PlanListResponse {items: list[AdminPlanOut], pagination: Pagination} | No |
| create_plan | POST | /api/admin/plans/ | path[none]; query[none]; body[PlanCreate {name: str, code: str \| null (optional), description: str \| null (optional), price_cents: int, currency: str (optional), billing_interval: str (optional), is_active: bool (optional)}] | AdminPlanOut {id: uuid, name: str, code: str, description: str \| null (optional), price_cents: int, currency: str, billing_interval: str, is_active: bool, created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_plan | DELETE | /api/admin/plans/{plan_id} | path[plan_id: str]; query[none]; body[None] | No content | No |
| get_plan | GET | /api/admin/plans/{plan_id} | path[plan_id: str]; query[none]; body[None] | AdminPlanOut {id: uuid, name: str, code: str, description: str \| null (optional), price_cents: int, currency: str, billing_interval: str, is_active: bool, created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_plan | PUT | /api/admin/plans/{plan_id} | path[plan_id: str]; query[none]; body[PlanUpdate {name: str \| null (optional), code: str \| null (optional), description: str \| null (optional), price_cents: int \| null (optional), currency: str \| null (optional), billing_interval: str \| null (optional), is_active: bool \| null (optional)}] | AdminPlanOut {id: uuid, name: str, code: str, description: str \| null (optional), price_cents: int, currency: str, billing_interval: str, is_active: bool, created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| get_profile | GET | /api/admin/profile/ | path[none]; query[none]; body[None] | ProfileOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), user_type: str, created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_profile | PUT | /api/admin/profile/ | path[none]; query[none]; body[ProfileUpdate {first_name: str \| null (optional), last_name: str \| null (optional), current_password: str \| null (optional), new_password: str \| null (optional)}] | ProfileOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), user_type: str, created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_reports | GET | /api/admin/reports/ | path[none]; query[date_from: datetime \| null (optional); date_to: datetime \| null (optional)]; body[None] | AdminReportsListResponse {items: list[ReportCard]} | Yes |
| get_export | GET | /api/admin/reports/exports/{export_id} | path[export_id: str]; query[none]; body[None] | ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str \| null (optional), download_path: str \| null (optional), error_message: str \| null (optional), created_at: datetime \| null (optional), completed_at: datetime \| null (optional)} | Yes |
| download_export | GET | /api/admin/reports/exports/{export_id}/download | path[export_id: str]; query[none]; body[None] | None | Yes |
| get_report | GET | /api/admin/reports/{report_code} | path[report_code: str]; query[date_from: datetime \| null (optional); date_to: datetime \| null (optional); status: str \| null (optional); sort_by: str \| null (optional); sort_order: str \| null (optional)]; body[None] | ReportDetail {code: str, title: str, description: str, filters: dict[str, str \| null] (optional), summary: list[ReportMetric], columns: list[ReportColumn], rows: list[dict[str, str \| int \| float \| datetime \| null]] (optional)} | Yes |
| export_report | POST | /api/admin/reports/{report_code}/export | path[report_code: str]; query[none]; body[ReportExportRequest {format: str, date_from: datetime \| null (optional), date_to: datetime \| null (optional), status: str \| null (optional), sort_by: str \| null (optional), sort_order: str \| null (optional)}] | ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str \| null (optional), download_path: str \| null (optional), error_message: str \| null (optional), created_at: datetime \| null (optional), completed_at: datetime \| null (optional)} | Yes |
| list_roles | GET | /api/admin/roles/ | path[none]; query[none]; body[None] | list[AdminRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)}] | No |
| create_role | POST | /api/admin/roles/ | path[none]; query[none]; body[RoleCreate {name: str, display_name: str, description: str \| null (optional), permissions: list[str] (optional)}] | AdminRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_permissions | GET | /api/admin/roles/permissions | path[none]; query[none]; body[None] | list[PermissionOut {id: uuid, code: str, name: str, description: str \| null (optional), resource: str, action: str}] | No |
| delete_role | DELETE | /api/admin/roles/{role_id} | path[role_id: str]; query[none]; body[None] | No content | No |
| get_role | GET | /api/admin/roles/{role_id} | path[role_id: str]; query[none]; body[None] | AdminRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_role | PUT | /api/admin/roles/{role_id} | path[role_id: str]; query[none]; body[AdminRoleUpdate {name: str \| null (optional), display_name: str \| null (optional), description: str \| null (optional), permissions: list[str] \| null (optional)}] | AdminRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, permissions: list[str] (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_settings | GET | /api/admin/settings/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | SettingListResponse {items: list[SettingOut], pagination: Pagination} | No |
| create_setting | POST | /api/admin/settings/ | path[none]; query[none]; body[SettingCreate {key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional)}] | SettingOut {id: uuid, key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional), updated_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_setting | DELETE | /api/admin/settings/{setting_id} | path[setting_id: str]; query[none]; body[None] | No content | No |
| get_setting | GET | /api/admin/settings/{setting_id} | path[setting_id: str]; query[none]; body[None] | SettingOut {id: uuid, key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional), updated_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_setting | PUT | /api/admin/settings/{setting_id} | path[setting_id: str]; query[none]; body[SettingUpdate {value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional)}] | SettingOut {id: uuid, key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional), updated_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_subscriptions | GET | /api/admin/subscriptions/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | SubscriptionListResponse {items: list[AdminSubscriptionOut], pagination: Pagination} | No |
| create_subscription | POST | /api/admin/subscriptions/ | path[none]; query[none]; body[SubscriptionCreate {tenant_id: uuid, plan_id: uuid, status: str (optional), start_date: datetime \| null (optional), current_period_end: datetime \| null (optional), cancel_at: datetime \| null (optional)}] | AdminSubscriptionOut {id: uuid, tenant_id: uuid, tenant_name: str \| null (optional), plan_id: uuid, plan_name: str \| null (optional), plan_code: str \| null (optional), status: str, start_date: datetime \| null (optional), current_period_start: datetime \| null (optional), current_period_end: datetime \| null (optional), cancel_at: datetime \| null (optional), canceled_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_subscription | DELETE | /api/admin/subscriptions/{subscription_id} | path[subscription_id: str]; query[none]; body[None] | No content | No |
| get_subscription | GET | /api/admin/subscriptions/{subscription_id} | path[subscription_id: str]; query[none]; body[None] | AdminSubscriptionOut {id: uuid, tenant_id: uuid, tenant_name: str \| null (optional), plan_id: uuid, plan_name: str \| null (optional), plan_code: str \| null (optional), status: str, start_date: datetime \| null (optional), current_period_start: datetime \| null (optional), current_period_end: datetime \| null (optional), cancel_at: datetime \| null (optional), canceled_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_subscription | PUT | /api/admin/subscriptions/{subscription_id} | path[subscription_id: str]; query[none]; body[SubscriptionUpdate {tenant_id: uuid \| null (optional), plan_id: uuid \| null (optional), status: str \| null (optional), current_period_end: datetime \| null (optional), cancel_at: datetime \| null (optional), canceled_at: datetime \| null (optional)}] | AdminSubscriptionOut {id: uuid, tenant_id: uuid, tenant_name: str \| null (optional), plan_id: uuid, plan_name: str \| null (optional), plan_code: str \| null (optional), status: str, start_date: datetime \| null (optional), current_period_start: datetime \| null (optional), current_period_end: datetime \| null (optional), cancel_at: datetime \| null (optional), canceled_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_users | GET | /api/admin/users/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | AdminUserListResponse {items: list[AdminUserOut], pagination: Pagination} | No |
| create_user | POST | /api/admin/users/ | path[none]; query[none]; body[AdminUserCreate {email: str, password: str, first_name: str \| null (optional), last_name: str \| null (optional), role_id: uuid, is_active: bool (optional)}] | AdminUserOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), is_active: bool, roles: list[str] (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_roles | GET | /api/admin/users/roles | path[none]; query[none]; body[None] | list[AdminRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional)}] | No |
| delete_user | DELETE | /api/admin/users/{user_id} | path[user_id: str]; query[none]; body[None] | No content | No |
| get_user | GET | /api/admin/users/{user_id} | path[user_id: str]; query[none]; body[None] | AdminUserOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), is_active: bool, roles: list[str] (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_user | PUT | /api/admin/users/{user_id} | path[user_id: str]; query[none]; body[AdminUserUpdate {email: str \| null (optional), password: str \| null (optional), first_name: str \| null (optional), last_name: str \| null (optional), role_id: uuid \| null (optional), is_active: bool \| null (optional)}] | AdminUserOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), is_active: bool, roles: list[str] (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| verify_access_token | GET | /api/auth/access-token/verify | path[none]; query[none]; body[None] | AccessTokenVerifyResponse {valid: bool, user_id: uuid \| null (optional), user_type: str \| null (optional), tenant_id: uuid \| null (optional), roles: list[str] (optional), expires_at: str \| null (optional)} | Yes |
| csrf_cookie | GET | /api/auth/csrf | path[none]; query[none]; body[None] | dict[str, bool] | Yes |
| identity_check | POST | /api/auth/identity/check | path[none]; query[none]; body[IdentityCheckRequest {email: str, password: str, tenant_id: uuid \| null (optional)}] | IdentityCheckResponse {verified: bool, user_id: uuid \| null (optional), user_type: str \| null (optional)} | Yes |
| start_impersonation | POST | /api/auth/impersonation/start | path[none]; query[none]; body[ImpersonationStartRequest {tenant_id: uuid \| null (optional), target_user_id: uuid \| null (optional), reason: str \| null (optional)}] | AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut \| null (optional), impersonation: dict \| null (optional), must_reset_password: bool (optional)} | Yes |
| stop_impersonation | POST | /api/auth/impersonation/stop | path[none]; query[none]; body[None] | AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut \| null (optional), impersonation: dict \| null (optional), must_reset_password: bool (optional)} | Yes |
| login | POST | /api/auth/login | path[none]; query[none]; body[LoginRequest {email: str, password: str}] | AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut \| null (optional), impersonation: dict \| null (optional), must_reset_password: bool (optional)} | Yes |
| logout | POST | /api/auth/logout | path[none]; query[none]; body[None] | LogoutResponse {success: bool (optional)} | Yes |
| me | GET | /api/auth/me | path[none]; query[none]; body[None] | AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut \| null (optional), impersonation: dict \| null (optional), must_reset_password: bool (optional)} | Yes |
| change_password | POST | /api/auth/password/change | path[none]; query[none]; body[PasswordChangeRequest {current_password: str, new_password: str}] | PasswordChangeResponse {message: str (optional)} | Yes |
| reset_password | POST | /api/auth/password/reset | path[none]; query[none]; body[PasswordResetRequest {user_id: uuid}] | PasswordResetResponse {temporary_password: str, message: str (optional)} | Yes |
| refresh | POST | /api/auth/refresh | path[none]; query[none]; body[None] | AuthResponse {user: UserOut, permissions: list[str], tenant: TenantOut \| null (optional), impersonation: dict \| null (optional), must_reset_password: bool (optional)} | Yes |
| invite_user | POST | /api/auth/users/invite | path[none]; query[none]; body[InviteUserRequest {email: str, username: str, user_type: str, tenant_id: uuid, role_names: list[str] (optional)}] | InviteUserResponse {user_id: uuid, email: str, username: str, temporary_password: str, must_reset_password: bool (optional), message: str (optional)} | Yes |
| health | GET | /api/health | path[none]; query[none]; body[None] | dict[str, str] | No |
| list_audit_logs | GET | /api/hotel/audit/ | path[none]; query[page: int (optional); limit: int (optional); action: str \| null (optional); user_id: str \| null (optional); date_from: datetime \| null (optional); date_to: datetime \| null (optional)]; body[None] | AuditLogListResponse {items: list[AuditLogOut], pagination: Pagination} | Yes |
| get_audit_log | GET | /api/hotel/audit/{audit_id} | path[audit_id: str]; query[none]; body[None] | AuditLogOut {id: uuid, tenant_id: uuid \| null (optional), user_id: uuid \| null (optional), action: str, resource_type: str \| null (optional), resource_id: uuid \| null (optional), changes: dict \| null (optional), ip_address: str \| null (optional), user_agent: str \| null (optional), impersonated_by: uuid \| null (optional), created_at: datetime \| null (optional)} | Yes |
| list_invoices | GET | /api/hotel/billing/invoices | path[none]; query[limit: int (optional)]; body[None] | list[HotelBillingInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime \| null (optional), due_at: datetime \| null (optional), paid_at: datetime \| null (optional), notes: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)}] | No |
| get_invoice | GET | /api/hotel/billing/invoices/{invoice_id} | path[invoice_id: str]; query[none]; body[None] | HotelBillingInvoiceOut {id: uuid, tenant_id: uuid, subscription_id: uuid, invoice_number: str, status: str, amount_cents: int, currency: str, issued_at: datetime \| null (optional), due_at: datetime \| null (optional), paid_at: datetime \| null (optional), notes: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| get_billing_summary | GET | /api/hotel/billing/summary | path[none]; query[limit: int (optional)]; body[None] | BillingSummary {subscription: HotelBillingSubscriptionOut \| null (optional), plan: HotelBillingPlanOut \| null (optional), invoices: list[HotelBillingInvoiceOut]} | Yes |
| get_dashboard_summary | GET | /api/hotel/dashboard/summary | path[none]; query[none]; body[None] | HotelDashboardSummaryOut {total_guests: int, active_guests: int, total_rooms: int, occupied_rooms: int, occupancy_rate: float, open_incidents: int, open_helpdesk_tickets: int, active_kiosks: int, outstanding_balance_cents: int, recent_incidents: list[RecentIncidentOut]} | Yes |
| list_guests | GET | /api/hotel/guests/ | path[none]; query[page: int (optional); limit: int (optional); search: str \| null (optional)]; body[None] | GuestListResponse {items: list[GuestOut], pagination: Pagination} | No |
| create_guest | POST | /api/hotel/guests/ | path[none]; query[none]; body[GuestCreate {first_name: str, last_name: str, email: str \| null (optional), phone: str \| null (optional), status: str (optional), check_in_at: datetime \| null (optional), check_out_at: datetime \| null (optional), notes: str \| null (optional)}] | GuestOut {id: uuid, tenant_id: uuid, first_name: str, last_name: str, email: str \| null (optional), phone: str \| null (optional), status: str, check_in_at: datetime \| null (optional), check_out_at: datetime \| null (optional), notes: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_guest | DELETE | /api/hotel/guests/{guest_id} | path[guest_id: str]; query[none]; body[None] | No content | No |
| get_guest | GET | /api/hotel/guests/{guest_id} | path[guest_id: str]; query[none]; body[None] | GuestOut {id: uuid, tenant_id: uuid, first_name: str, last_name: str, email: str \| null (optional), phone: str \| null (optional), status: str, check_in_at: datetime \| null (optional), check_out_at: datetime \| null (optional), notes: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_guest | PUT | /api/hotel/guests/{guest_id} | path[guest_id: str]; query[none]; body[GuestUpdate {first_name: str \| null (optional), last_name: str \| null (optional), email: str \| null (optional), phone: str \| null (optional), status: str \| null (optional), check_in_at: datetime \| null (optional), check_out_at: datetime \| null (optional), notes: str \| null (optional)}] | GuestOut {id: uuid, tenant_id: uuid, first_name: str, last_name: str, email: str \| null (optional), phone: str \| null (optional), status: str, check_in_at: datetime \| null (optional), check_out_at: datetime \| null (optional), notes: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_tickets | GET | /api/hotel/helpdesk/ | path[none]; query[limit: int (optional)]; body[None] | list[HotelHelpdeskOut {id: uuid, tenant_id: uuid \| null (optional), requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str, description: str \| null (optional), status: str, priority: str, assigned_to: uuid \| null (optional), closed_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)}] | No |
| create_ticket | POST | /api/hotel/helpdesk/ | path[none]; query[none]; body[HotelHelpdeskCreate {requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str, description: str \| null (optional), priority: str (optional)}] | HotelHelpdeskOut {id: uuid, tenant_id: uuid \| null (optional), requester_name: str \| null (optional), requester_email: str \| null (optional), subject: str, description: str \| null (optional), status: str, priority: str, assigned_to: uuid \| null (optional), closed_at: datetime \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_incidents | GET | /api/hotel/incidents/ | path[none]; query[page: int (optional); limit: int (optional); search: str \| null (optional); status: str \| null (optional); severity: str \| null (optional)]; body[None] | IncidentListResponse {items: list[IncidentOut], pagination: Pagination} | No |
| create_incident | POST | /api/hotel/incidents/ | path[none]; query[none]; body[IncidentCreate {title: str, description: str \| null (optional), status: str (optional), severity: str (optional), category: str \| null (optional), occurred_at: datetime \| null (optional), resolved_at: datetime \| null (optional), reported_by: uuid \| null (optional)}] | IncidentOut {id: uuid, tenant_id: uuid, title: str, description: str \| null (optional), status: str, severity: str, category: str \| null (optional), occurred_at: datetime \| null (optional), resolved_at: datetime \| null (optional), reported_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_incident | DELETE | /api/hotel/incidents/{incident_id} | path[incident_id: str]; query[none]; body[None] | No content | No |
| get_incident | GET | /api/hotel/incidents/{incident_id} | path[incident_id: str]; query[none]; body[None] | IncidentOut {id: uuid, tenant_id: uuid, title: str, description: str \| null (optional), status: str, severity: str, category: str \| null (optional), occurred_at: datetime \| null (optional), resolved_at: datetime \| null (optional), reported_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_incident | PUT | /api/hotel/incidents/{incident_id} | path[incident_id: str]; query[none]; body[IncidentUpdate {title: str \| null (optional), description: str \| null (optional), status: str \| null (optional), severity: str \| null (optional), category: str \| null (optional), occurred_at: datetime \| null (optional), resolved_at: datetime \| null (optional), reported_by: uuid \| null (optional)}] | IncidentOut {id: uuid, tenant_id: uuid, title: str, description: str \| null (optional), status: str, severity: str, category: str \| null (optional), occurred_at: datetime \| null (optional), resolved_at: datetime \| null (optional), reported_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_kiosks | GET | /api/hotel/kiosks/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | KioskSettingListResponse {items: list[KioskSettingOut], pagination: Pagination} | No |
| create_kiosk | POST | /api/hotel/kiosks/ | path[none]; query[none]; body[KioskSettingCreate {name: str, location: str \| null (optional), status: str (optional), device_id: str \| null (optional)}] | KioskSettingOut {id: uuid, tenant_id: uuid, name: str, location: str \| null (optional), status: str, device_id: str \| null (optional), token_last4: str \| null (optional), last_seen_at: datetime \| null (optional), issued_token: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_kiosk | DELETE | /api/hotel/kiosks/{kiosk_id} | path[kiosk_id: str]; query[none]; body[None] | No content | No |
| get_kiosk | GET | /api/hotel/kiosks/{kiosk_id} | path[kiosk_id: str]; query[none]; body[None] | KioskSettingOut {id: uuid, tenant_id: uuid, name: str, location: str \| null (optional), status: str, device_id: str \| null (optional), token_last4: str \| null (optional), last_seen_at: datetime \| null (optional), issued_token: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_kiosk | PUT | /api/hotel/kiosks/{kiosk_id} | path[kiosk_id: str]; query[none]; body[KioskSettingUpdate {name: str \| null (optional), location: str \| null (optional), status: str \| null (optional), device_id: str \| null (optional), rotate_token: bool \| null (optional)}] | KioskSettingOut {id: uuid, tenant_id: uuid, name: str, location: str \| null (optional), status: str, device_id: str \| null (optional), token_last4: str \| null (optional), last_seen_at: datetime \| null (optional), issued_token: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| get_profile | GET | /api/hotel/profile/ | path[none]; query[none]; body[None] | ProfileOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), user_type: str, created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_profile | PUT | /api/hotel/profile/ | path[none]; query[none]; body[ProfileUpdate {first_name: str \| null (optional), last_name: str \| null (optional), current_password: str \| null (optional), new_password: str \| null (optional)}] | ProfileOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), user_type: str, created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_reports | GET | /api/hotel/reports/ | path[none]; query[date_from: datetime \| null (optional); date_to: datetime \| null (optional)]; body[None] | HotelReportsListResponse {items: list[ReportCard]} | Yes |
| get_export | GET | /api/hotel/reports/exports/{export_id} | path[export_id: str]; query[none]; body[None] | ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str \| null (optional), download_path: str \| null (optional), error_message: str \| null (optional), created_at: datetime \| null (optional), completed_at: datetime \| null (optional)} | Yes |
| download_export | GET | /api/hotel/reports/exports/{export_id}/download | path[export_id: str]; query[none]; body[None] | None | Yes |
| get_report | GET | /api/hotel/reports/{report_code} | path[report_code: str]; query[date_from: datetime \| null (optional); date_to: datetime \| null (optional); status: str \| null (optional); sort_by: str \| null (optional); sort_order: str \| null (optional)]; body[None] | ReportDetail {code: str, title: str, description: str, filters: dict[str, str \| null] (optional), summary: list[ReportMetric], columns: list[ReportColumn], rows: list[dict[str, str \| int \| float \| datetime \| null]] (optional)} | Yes |
| export_report | POST | /api/hotel/reports/{report_code}/export | path[report_code: str]; query[none]; body[ReportExportRequest {format: str, date_from: datetime \| null (optional), date_to: datetime \| null (optional), status: str \| null (optional), sort_by: str \| null (optional), sort_order: str \| null (optional)}] | ReportExportOut {id: uuid, report_code: str, export_format: str, status: str, file_name: str \| null (optional), download_path: str \| null (optional), error_message: str \| null (optional), created_at: datetime \| null (optional), completed_at: datetime \| null (optional)} | Yes |
| list_roles | GET | /api/hotel/roles/ | path[none]; query[none]; body[None] | list[HotelRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, tenant_id: uuid \| null (optional), permissions: list[str] (optional)}] | No |
| create_role | POST | /api/hotel/roles/ | path[none]; query[none]; body[RoleCreate {name: str, display_name: str, description: str \| null (optional), permissions: list[str] (optional)}] | HotelRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, tenant_id: uuid \| null (optional), permissions: list[str] (optional)} | Yes |
| list_permissions | GET | /api/hotel/roles/permissions | path[none]; query[none]; body[None] | list[PermissionOut {id: uuid, code: str, name: str, description: str \| null (optional), resource: str, action: str}] | No |
| delete_role | DELETE | /api/hotel/roles/{role_id} | path[role_id: str]; query[none]; body[None] | No content | No |
| get_role | GET | /api/hotel/roles/{role_id} | path[role_id: str]; query[none]; body[None] | HotelRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, tenant_id: uuid \| null (optional), permissions: list[str] (optional)} | No |
| update_role | PUT | /api/hotel/roles/{role_id} | path[role_id: str]; query[none]; body[HotelRoleUpdate {name: str \| null (optional), display_name: str \| null (optional), description: str \| null (optional), permissions: list[str] \| null (optional)}] | HotelRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional), is_system: bool, tenant_id: uuid \| null (optional), permissions: list[str] (optional)} | Yes |
| list_rooms | GET | /api/hotel/rooms/ | path[none]; query[page: int (optional); limit: int (optional); search: str \| null (optional)]; body[None] | RoomListResponse {items: list[RoomOut], pagination: Pagination} | No |
| create_room | POST | /api/hotel/rooms/ | path[none]; query[none]; body[RoomCreate {number: str, room_type: str, floor: str \| null (optional), status: str (optional), capacity: int \| null (optional), rate_cents: int \| null (optional), currency: str (optional), description: str \| null (optional)}] | RoomOut {id: uuid, tenant_id: uuid, number: str, room_type: str, floor: str \| null (optional), status: str, capacity: int \| null (optional), rate_cents: int \| null (optional), currency: str, description: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_room | DELETE | /api/hotel/rooms/{room_id} | path[room_id: str]; query[none]; body[None] | No content | No |
| get_room | GET | /api/hotel/rooms/{room_id} | path[room_id: str]; query[none]; body[None] | RoomOut {id: uuid, tenant_id: uuid, number: str, room_type: str, floor: str \| null (optional), status: str, capacity: int \| null (optional), rate_cents: int \| null (optional), currency: str, description: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_room | PUT | /api/hotel/rooms/{room_id} | path[room_id: str]; query[none]; body[RoomUpdate {number: str \| null (optional), room_type: str \| null (optional), floor: str \| null (optional), status: str \| null (optional), capacity: int \| null (optional), rate_cents: int \| null (optional), currency: str \| null (optional), description: str \| null (optional)}] | RoomOut {id: uuid, tenant_id: uuid, number: str, room_type: str, floor: str \| null (optional), status: str, capacity: int \| null (optional), rate_cents: int \| null (optional), currency: str, description: str \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_settings | GET | /api/hotel/settings/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | SettingListResponse {items: list[SettingOut], pagination: Pagination} | No |
| create_setting | POST | /api/hotel/settings/ | path[none]; query[none]; body[SettingCreate {key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional)}] | SettingOut {id: uuid, key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional), updated_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| delete_setting | DELETE | /api/hotel/settings/{setting_id} | path[setting_id: str]; query[none]; body[None] | No content | No |
| get_setting | GET | /api/hotel/settings/{setting_id} | path[setting_id: str]; query[none]; body[None] | SettingOut {id: uuid, key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional), updated_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_setting | PUT | /api/hotel/settings/{setting_id} | path[setting_id: str]; query[none]; body[SettingUpdate {value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional)}] | SettingOut {id: uuid, key: str, value: dict \| list[unknown] \| str \| int \| float \| bool \| null (optional), description: str \| null (optional), updated_by: uuid \| null (optional), created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_users | GET | /api/hotel/users/ | path[none]; query[page: int (optional); limit: int (optional)]; body[None] | HotelUserListResponse {items: list[HotelUserOut], pagination: Pagination} | No |
| create_user | POST | /api/hotel/users/ | path[none]; query[none]; body[HotelUserCreate {email: str, password: str, first_name: str \| null (optional), last_name: str \| null (optional), role_id: uuid, is_active: bool (optional)}] | HotelUserOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), is_active: bool, roles: list[str], created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |
| list_roles | GET | /api/hotel/users/roles | path[none]; query[none]; body[None] | list[HotelRoleOut {id: uuid, name: str, display_name: str, description: str \| null (optional)}] | No |
| delete_user | DELETE | /api/hotel/users/{user_id} | path[user_id: str]; query[none]; body[None] | No content | No |
| get_user | GET | /api/hotel/users/{user_id} | path[user_id: str]; query[none]; body[None] | HotelUserOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), is_active: bool, roles: list[str], created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | No |
| update_user | PUT | /api/hotel/users/{user_id} | path[user_id: str]; query[none]; body[HotelUserUpdate {email: str \| null (optional), password: str \| null (optional), first_name: str \| null (optional), last_name: str \| null (optional), role_id: uuid \| null (optional), is_active: bool \| null (optional)}] | HotelUserOut {id: uuid, email: str, first_name: str \| null (optional), last_name: str \| null (optional), is_active: bool, roles: list[str], created_at: datetime \| null (optional), updated_at: datetime \| null (optional)} | Yes |