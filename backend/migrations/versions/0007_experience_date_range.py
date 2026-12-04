"""add structured dates for chronological experience ordering

Revision ID: 0007_experience_date_range
Revises: 0006_experience_types_issuer_url
Create Date: 2026-12-04 12:35:00.000000
"""
import re
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0007_experience_date_range"
down_revision: Union[str, None] = "0006_experience_types_issuer_url"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_MONTHS = {
    "jan": "01",
    "feb": "02",
    "mar": "03",
    "apr": "04",
    "may": "05",
    "jun": "06",
    "jul": "07",
    "aug": "08",
    "sep": "09",
    "oct": "10",
    "nov": "11",
    "dec": "12",
}
_DATE_TOKEN = re.compile(
    r"(?<![A-Za-z])"
    r"(?:(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|"
    r"Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?\s*)?"
    r"((?:19|20)\d{2})",
    re.IGNORECASE,
)


def _date_tokens(period: str | None) -> list[str]:
    if not period:
        return []

    tokens = []
    for match in _DATE_TOKEN.finditer(period):
        month = match.group(1)
        year = match.group(2)
        month_number = _MONTHS.get(month[:3].lower(), "01") if month else "01"
        tokens.append(f"{year}-{month_number}")
    return tokens


def upgrade() -> None:
    op.add_column(
        "experiences",
        sa.Column("start_date", sa.String(length=7), nullable=True),
    )
    op.add_column(
        "experiences",
        sa.Column("end_date", sa.String(length=7), nullable=True),
    )

    experiences = sa.table(
        "experiences",
        sa.column("id", sa.Integer),
        sa.column("period", sa.String),
        sa.column("start_date", sa.String),
        sa.column("end_date", sa.String),
    )
    connection = op.get_bind()
    rows = connection.execute(
        sa.select(experiences.c.id, experiences.c.period)
    ).all()

    for row in rows:
        dates = _date_tokens(row.period)
        if dates:
            connection.execute(
                sa.update(experiences)
                .where(experiences.c.id == row.id)
                .values(
                    start_date=dates[0],
                    end_date=dates[-1] if len(dates) > 1 else None,
                )
            )


def downgrade() -> None:
    op.drop_column("experiences", "end_date")
    op.drop_column("experiences", "start_date")
