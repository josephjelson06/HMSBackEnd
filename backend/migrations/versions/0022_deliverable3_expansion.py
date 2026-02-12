"""Deliverable 3 schema expansion

Revision ID: 0022_deliverable3_expansion
Revises: 0021_backfill_refresh_token_families
Create Date: 2026-02-12 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0022_deliverable3_expansion"
down_revision = "0021_backfill_refresh_token_families"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1a. tenants
    op.add_column("tenants", sa.Column("owner_name", sa.String(length=255), nullable=True))
    op.add_column("tenants", sa.Column("email", sa.String(length=255), nullable=True))
    op.add_column("tenants", sa.Column("mobile", sa.String(length=50), nullable=True))
    op.add_column("tenants", sa.Column("address", sa.Text(), nullable=True))
    op.add_column("tenants", sa.Column("gstin", sa.String(length=20), nullable=True))

    # 1b. kiosks
    op.add_column("kiosks", sa.Column("signal", sa.Integer(), nullable=True))
    op.add_column("kiosks", sa.Column("battery", sa.Integer(), nullable=True))
    op.add_column("kiosks", sa.Column("paper", sa.Integer(), nullable=True))
    op.add_column("kiosks", sa.Column("firmware", sa.String(length=50), nullable=True))
    op.add_column(
        "kiosks",
        sa.Column("update_available", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )

    # 1c. subscriptions
    op.add_column(
        "subscriptions",
        sa.Column("auto_renew", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )

    # 1d. rooms
    op.add_column("rooms", sa.Column("building", sa.String(length=100), nullable=True))
    op.add_column(
        "rooms",
        sa.Column("is_dnd", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column(
        "rooms",
        sa.Column("has_incident", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column("rooms", sa.Column("maintenance_note", sa.Text(), nullable=True))
    op.add_column("rooms", sa.Column("maintenance_eta", sa.DateTime(timezone=True), nullable=True))
    op.add_column("rooms", sa.Column("housekeeper", sa.String(length=255), nullable=True))

    # 1e. guests
    op.add_column("guests", sa.Column("booking_id", sa.String(length=100), nullable=True))
    op.add_column("guests", sa.Column("room_number", sa.String(length=20), nullable=True))
    op.add_column("guests", sa.Column("room_type", sa.String(length=50), nullable=True))
    op.add_column("guests", sa.Column("nationality", sa.String(length=100), nullable=True))
    op.add_column("guests", sa.Column("passport_number", sa.String(length=50), nullable=True))
    op.add_column("guests", sa.Column("dob", sa.Date(), nullable=True))
    op.add_column("guests", sa.Column("address", sa.Text(), nullable=True))
    op.add_column(
        "guests",
        sa.Column("balance", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )
    op.add_column("guests", sa.Column("room_rate", sa.Integer(), nullable=True))
    op.add_column(
        "guests",
        sa.Column("total_charges", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )
    op.add_column(
        "guests",
        sa.Column("total_paid", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )
    op.add_column("guests", sa.Column("payment_method_last4", sa.String(length=4), nullable=True))
    op.add_column("guests", sa.Column("source", sa.String(length=50), nullable=True))
    op.add_column("guests", sa.Column("loyalty_tier", sa.String(length=50), nullable=True))
    op.add_column(
        "guests",
        sa.Column("marketing_opt_in", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column("guests", sa.Column("actual_check_in", sa.DateTime(timezone=True), nullable=True))
    op.add_column("guests", sa.Column("actual_check_out", sa.DateTime(timezone=True), nullable=True))
    op.add_column("guests", sa.Column("created_by_name", sa.String(length=255), nullable=True))
    op.add_column(
        "guests",
        sa.Column("currency", sa.String(length=3), nullable=False, server_default=sa.text("'USD'")),
    )

    # 1f. revenue_rates
    op.create_table(
        "revenue_rates",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "tenant_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("room_type", sa.String(length=50), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("rate_cents", sa.Integer(), nullable=False),
        sa.Column("is_blocked", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.UniqueConstraint("tenant_id", "room_type", "date", name="uq_revenue_rates_tenant_room_type_date"),
    )
    op.create_index("ix_revenue_rates_tenant_id", "revenue_rates", ["tenant_id"])
    op.create_index("idx_revenue_rates_tenant_date", "revenue_rates", ["tenant_id", "date"])


def downgrade() -> None:
    op.drop_index("idx_revenue_rates_tenant_date", table_name="revenue_rates")
    op.drop_index("ix_revenue_rates_tenant_id", table_name="revenue_rates")
    op.drop_table("revenue_rates")

    op.drop_column("guests", "currency")
    op.drop_column("guests", "created_by_name")
    op.drop_column("guests", "actual_check_out")
    op.drop_column("guests", "actual_check_in")
    op.drop_column("guests", "marketing_opt_in")
    op.drop_column("guests", "loyalty_tier")
    op.drop_column("guests", "source")
    op.drop_column("guests", "payment_method_last4")
    op.drop_column("guests", "total_paid")
    op.drop_column("guests", "total_charges")
    op.drop_column("guests", "room_rate")
    op.drop_column("guests", "balance")
    op.drop_column("guests", "address")
    op.drop_column("guests", "dob")
    op.drop_column("guests", "passport_number")
    op.drop_column("guests", "nationality")
    op.drop_column("guests", "room_type")
    op.drop_column("guests", "room_number")
    op.drop_column("guests", "booking_id")

    op.drop_column("rooms", "housekeeper")
    op.drop_column("rooms", "maintenance_eta")
    op.drop_column("rooms", "maintenance_note")
    op.drop_column("rooms", "has_incident")
    op.drop_column("rooms", "is_dnd")
    op.drop_column("rooms", "building")

    op.drop_column("subscriptions", "auto_renew")

    op.drop_column("kiosks", "update_available")
    op.drop_column("kiosks", "firmware")
    op.drop_column("kiosks", "paper")
    op.drop_column("kiosks", "battery")
    op.drop_column("kiosks", "signal")

    op.drop_column("tenants", "gstin")
    op.drop_column("tenants", "address")
    op.drop_column("tenants", "mobile")
    op.drop_column("tenants", "email")
    op.drop_column("tenants", "owner_name")
