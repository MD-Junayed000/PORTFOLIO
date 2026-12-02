"""add optional company URL to experiences

Revision ID: 0003_experience_company_url
Revises: 0002_pgvector
Create Date: 2026-12-03 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0003_experience_company_url"
down_revision: Union[str, None] = "0002_pgvector"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "experiences",
        sa.Column("company_url", sa.String(500), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("experiences", "company_url")
