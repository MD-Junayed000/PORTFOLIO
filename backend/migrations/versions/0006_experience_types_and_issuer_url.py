"""add experience types and certificate issuer links

Revision ID: 0006_experience_types_issuer_url
Revises: 0005_add_requested_skills
Create Date: 2026-12-04 12:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0006_experience_types_issuer_url"
down_revision: Union[str, None] = "0005_add_requested_skills"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "experiences",
        sa.Column(
            "experience_type",
            sa.String(length=30),
            server_default="professional",
            nullable=False,
        ),
    )
    op.add_column(
        "certificates",
        sa.Column("issuer_url", sa.String(length=500), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("certificates", "issuer_url")
    op.drop_column("experiences", "experience_type")
