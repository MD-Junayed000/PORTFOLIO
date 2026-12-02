"""reorganize and extend the skill catalog

Revision ID: 0004_reorganize_skills
Revises: 0003_experience_company_url
Create Date: 2026-12-03 00:00:00.000000
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "0004_reorganize_skills"
down_revision: Union[str, None] = "0003_experience_company_url"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SKILL_RENAMES = [
    ("AI/ML", "GANs", "AI & Machine Learning", "Generative Adversarial Networks (GANs)"),
    ("AI/ML", "NLP", "AI & Machine Learning", "Natural Language Processing (NLP)"),
    ("AI/ML", "Computer Vision", "AI & Machine Learning", "Computer Vision"),
    ("AI/ML", "PyTorch", "AI & Machine Learning", "PyTorch"),
    ("AI/ML", "TensorFlow", "AI & Machine Learning", "TensorFlow"),
    ("AI/ML", "Transformers", "AI & Machine Learning", "Transformers"),
    ("AI/ML", "scikit-learn", "AI & Machine Learning", "scikit-learn"),
    ("LLM Systems", "Agent orchestration", "AI & Machine Learning", "AI Agent Orchestration"),
    ("LLM Systems", "OCR + retrieval", "AI & Machine Learning", "OCR & Information Retrieval"),
    ("LLM Systems", "Prompt workflows", "AI & Machine Learning", "Prompt Engineering"),
    ("LLM Systems", "RAG pipelines", "AI & Machine Learning", "Retrieval-Augmented Generation (RAG)"),
    ("MLOps", "Airflow", "Data Engineering & MLOps", "Airflow"),
    ("MLOps", "ZenML", "Data Engineering & MLOps", "ZenML"),
    ("MLOps", "MLflow", "Data Engineering & MLOps", "MLflow"),
    ("MLOps", "Reproducible training", "Data Engineering & MLOps", "Reproducible ML Training"),
    ("Backend", "FastAPI", "Software Engineering", "FastAPI"),
    ("Backend", "Flask", "Software Engineering", "Flask"),
    ("Backend", "Node.js", "Software Engineering", "Node.js"),
    ("Backend", "REST APIs", "Software Engineering", "REST APIs"),
    ("Backend", "PostgreSQL", "Data Engineering & MLOps", "PostgreSQL"),
    ("Frontend", "React", "Software Engineering", "React"),
    ("Frontend", "JavaScript", "Software Engineering", "JavaScript"),
    ("Frontend", "HTML5", "Software Engineering", "HTML5"),
    ("Frontend", "CSS3", "Software Engineering", "CSS3"),
    ("Deployment", "Docker", "Cloud & DevOps", "Docker"),
    ("Deployment", "AWS", "Cloud & DevOps", "Amazon Web Services (AWS)"),
    ("Deployment", "CI workflows", "Cloud & DevOps", "CI/CD Workflows"),
    ("Languages", "Python", "Software Engineering", "Python"),
    ("Languages", "JavaScript", "Software Engineering", "JavaScript"),
    ("Languages", "C++", "Software Engineering", "C++"),
    ("Languages", "PHP", "Software Engineering", "PHP"),
    ("Languages", "MATLAB", "Software Engineering", "MATLAB"),
    ("Languages", "Laravel", "Software Engineering", "Laravel"),
    ("Programming & Web Development", "SQL", "Data Engineering & MLOps", "SQL"),
]

NEW_SKILLS = [
    ("Software Engineering", "Django"),
    ("AI & Machine Learning", "Keras"),
    ("AI & Machine Learning", "OpenCV"),
    ("Data Engineering & MLOps", "NumPy"),
    ("Data Engineering & MLOps", "Pandas"),
    ("Data Engineering & MLOps", "Matplotlib"),
    ("Data Engineering & MLOps", "BigQuery"),
    ("Data Engineering & MLOps", "Power BI"),
    ("Cloud & DevOps", "Container Networking"),
    ("Cloud & DevOps", "Pulumi"),
    ("Data Engineering & MLOps", "MongoDB"),
    ("Data Engineering & MLOps", "Redis"),
    ("Data Engineering & MLOps", "RabbitMQ"),
    ("Engineering & Productivity Tools", "VS Code"),
    ("Engineering & Productivity Tools", "Cisco Packet Tracer"),
    ("Engineering & Productivity Tools", "Adobe Photoshop"),
    ("Engineering & Productivity Tools", "DaVinci Resolve"),
    ("Engineering & Productivity Tools", "LaTeX"),
    ("Engineering & Productivity Tools", "Microsoft Word"),
    ("Engineering & Productivity Tools", "Microsoft PowerPoint"),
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

    for old_category, old_name, new_category, new_name in SKILL_RENAMES:
        source = connection.execute(
            sa.select(skills.c.id).where(
                skills.c.category == old_category,
                skills.c.name == old_name,
            )
        ).first()
        if source is None:
            continue

        target_exists = connection.execute(
            sa.select(skills.c.id).where(
                skills.c.category == new_category,
                skills.c.name == new_name,
                skills.c.id != source.id,
            )
        ).first()
        if target_exists:
            connection.execute(sa.delete(skills).where(skills.c.id == source.id))
        else:
            connection.execute(
                sa.update(skills)
                .where(skills.c.id == source.id)
                .values(category=new_category, name=new_name)
            )

    for category, name in NEW_SKILLS:
        exists = connection.execute(
            sa.select(skills.c.id).where(
                skills.c.category == category,
                skills.c.name == name,
            )
        ).first()
        if not exists:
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
        sa.column("id", sa.Integer),
        sa.column("category", sa.String),
        sa.column("name", sa.String),
        sa.column("proficiency", sa.Float),
    )
    connection = op.get_bind()

    for category, name in NEW_SKILLS:
        connection.execute(
            sa.delete(skills).where(
                skills.c.category == category,
                skills.c.name == name,
                skills.c.proficiency == 0.0,
            )
        )

    reverse_renames = [
        (new_category, new_name, old_category, old_name)
        for old_category, old_name, new_category, new_name in SKILL_RENAMES
    ]
    for current_category, current_name, old_category, old_name in reverse_renames:
        connection.execute(
            sa.update(skills)
            .where(
                skills.c.category == current_category,
                skills.c.name == current_name,
            )
            .values(category=old_category, name=old_name)
        )
