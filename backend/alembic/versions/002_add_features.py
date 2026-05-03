"""Add trust_score, otp_codes, sms_feedbacks, escalation_reports

Revision ID: 002
Revises: 001
Create Date: 2026-04-27
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── trust_score on users ─────────────────────────────────────────────────
    op.add_column("users", sa.Column("trust_score", sa.Float(), server_default="1.0"))

    # ── otp_codes ────────────────────────────────────────────────────────────
    op.create_table(
        "otp_codes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("phone_number", sa.String(20), nullable=False, index=True),
        sa.Column("code_hash", sa.String(128), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("used", sa.Boolean(), server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    # ── sms_feedbacks ────────────────────────────────────────────────────────
    op.create_table(
        "sms_feedbacks",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("sender", sa.String(100), nullable=False),
        sa.Column("message_snippet", sa.String(200), nullable=False),
        sa.Column("verdict_given", sa.String(20), nullable=False),
        sa.Column("user_says_correct", sa.Boolean(), nullable=False),
        sa.Column("analysis_source", sa.String(30), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    # ── escalation_reports ───────────────────────────────────────────────────
    op.create_table(
        "escalation_reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("reporter_id", sa.String(36), nullable=True, index=True),
        sa.Column("scam_report_id", sa.String(36), nullable=True),
        sa.Column("phone_number", sa.String(20), nullable=False, index=True),
        sa.Column("escalated_to", sa.String(50), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("amount_lost", sa.Float(), nullable=True),
        sa.Column("status", sa.String(20), server_default="submitted"),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("escalation_reports")
    op.drop_table("sms_feedbacks")
    op.drop_table("otp_codes")
    op.drop_column("users", "trust_score")
