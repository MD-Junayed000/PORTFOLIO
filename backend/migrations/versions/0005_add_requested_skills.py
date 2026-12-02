"""ensure requested skills exist in the four core categories

Revision ID: 0005_add_requested_skills
Revises: 0004_reorganize_skills
Create Date: 2026-12-03 02:05:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "0005_add_requested_skills"
down_revision: Union[str, None] = "0004_reorganize_skills"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

REQUESTED_SKILLS = [
    ("Software Engineering", "Django"),
    ("AI & Machine Learning", "Keras"),
    ("AI & Machine Learning", "OpenCV"),
    ("Data Engineering & MLOps", "NumPy"),
    ("Data Engineering & MLOps", "Pandas"),
    ("Data Engineering & MLOps", "Matplotlib"),
    ("Data Engineering & MLOps", "BigQuery"),
    ("Data Engineering & MLOps", "Power BI"),
    ("Data Engineering & MLOps", "MongoDB"),
    ("Data Engineering & MLOps", "Redis"),
    ("Data Engineering & MLOps", "RabbitMQ"),
    ("Cloud & DevOps", "Container Networking"),
    ("Cloud & DevOps", "Pulumi"),
]


def upgrade() -> None:
    skills = sa.table(
        "skills",
        sa.column("id", sa.Integer),
        sa.column("category", sa.String),
        sa.column("name", sa.String),
        sa.column("proficiency", sa.Float),
    )
    connection = op.get_bind()

    for category, name in REQUESTED_SKILLS:
        exists = connection.execute(
            sa.select(skills.c.id).where(
                skills.c.category == category,
                skills.c.name == name,
            )
        ).first()
        if exists is None:
            connection.execute(
                sa.insert(skills).values(
                    category=category,
                    name=name,
                    proficiency=0.0,
                )
            )


def downgrade() -> None:
    skills = sa.table(
        "skills",
        sa.column("category", sa.String),
        sa.column("name", sa.String),
        sa.column("proficiency", sa.Float),
    )
    connection = op.get_bind()

    for category, name in REQUESTED_SKILLS:
        connection.execute(
            sa.delete(skills).where(
                skills.c.category == category,
                skills.c.name == name,
                skills.c.proficiency == 0.0,
            )
        )
