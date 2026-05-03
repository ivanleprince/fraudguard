"""Initial schema with all models

Revision ID: 001
Revises:
Create Date: 2026-04-18

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("phone_number", sa.String(20), nullable=False, unique=True, index=True),
        sa.Column("name", sa.String(100), nullable=True),
        sa.Column("pin_hash", sa.String(100), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true()),
        sa.Column("is_admin", sa.Boolean(), server_default=sa.false()),
        sa.Column("reports_count", sa.Integer(), server_default="0"),
        sa.Column("fcm_token", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_table(
        "refresh_tokens",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), nullable=False, index=True),
        sa.Column("token_hash", sa.String(128), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("revoked", sa.Boolean(), server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    scam_type_enum = sa.Enum(
        "fake_momo_credit", "refund_scam", "fake_agent",
        "fake_prize", "pin_request", "fake_error", "other",
        name="scamtype",
    )
    report_status_enum = sa.Enum(
        "pending", "verified", "rejected",
        name="reportstatus",
    )

    op.create_table(
        "scam_reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("reporter_id", sa.String(36), nullable=True),
        sa.Column("reported_phone", sa.String(20), nullable=False, index=True),
        sa.Column("scam_type", scam_type_enum, nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("sms_content", sa.Text(), nullable=True),
        sa.Column("amount_lost", sa.Float(), nullable=True),
        sa.Column("status", report_status_enum, server_default="pending"),
        sa.Column("upvotes", sa.Integer(), server_default="0"),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_table(
        "number_reputations",
        sa.Column("phone_number", sa.String(20), primary_key=True),
        sa.Column("report_count", sa.Integer(), server_default="0"),
        sa.Column("verified_scammer", sa.Boolean(), server_default=sa.false()),
        sa.Column("most_common_scam", scam_type_enum, nullable=True),
        sa.Column("total_amount_stolen", sa.Float(), server_default="0.0"),
        sa.Column("last_reported_at", sa.DateTime(), nullable=True),
        sa.Column("first_reported_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "watchlist",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), nullable=False, index=True),
        sa.Column("phone_number", sa.String(20), nullable=False, index=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "phone_number", name="uq_watchlist_user_phone"),
    )


def downgrade() -> None:
    op.drop_table("watchlist")
    op.drop_table("number_reputations")
    op.drop_table("scam_reports")
    op.drop_table("refresh_tokens")
    op.drop_table("users")
