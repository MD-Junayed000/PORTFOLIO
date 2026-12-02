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
    ("LLM Systems", "Agent orchestration", "LLM & Retrieval", "AI Agent Orchestration"),
    ("LLM Systems", "OCR + retrieval", "LLM & Retrieval", "OCR & Information Retrieval"),
    ("LLM Systems", "Prompt workflows", "LLM & Retrieval", "Prompt Engineering"),
    ("LLM Systems", "RAG pipelines", "LLM & Retrieval", "Retrieval-Augmented Generation (RAG)"),
    ("MLOps", "Airflow", "Data Science & MLOps", "Airflow"),
    ("MLOps", "ZenML", "Data Science & MLOps", "ZenML"),
    ("MLOps", "MLflow", "Data Science & MLOps", "MLflow"),
    ("MLOps", "Reproducible training", "Data Science & MLOps", "Reproducible ML Training"),
    ("Backend", "FastAPI", "Backend & APIs", "FastAPI"),
    ("Backend", "Flask", "Backend & APIs", "Flask"),
    ("Backend", "Node.js", "Backend & APIs", "Node.js"),
    ("Backend", "REST APIs", "Backend & APIs", "REST APIs"),
    ("Backend", "PostgreSQL", "Databases & Messaging", "PostgreSQL"),
    ("Frontend", "React", "Frontend Development", "React"),
    ("Frontend", "JavaScript", "Programming Languages", "JavaScript"),
    ("Frontend", "HTML5", "Frontend Development", "HTML5"),
    ("Frontend", "CSS3", "Frontend Development", "CSS3"),
    ("Deployment", "Docker", "Cloud & DevOps", "Docker"),
    ("Deployment", "AWS", "Cloud & DevOps", "Amazon Web Services (AWS)"),
    ("Deployment", "CI workflows", "Cloud & DevOps", "CI/CD Workflows"),
    ("Languages", "Python", "Programming Languages", "Python"),
    ("Languages", "JavaScript", "Programming Languages", "JavaScript"),
    ("Languages", "C++", "Programming Languages", "C++"),
    ("Languages", "PHP", "Programming Languages", "PHP"),
    ("Languages", "MATLAB", "Programming Languages", "MATLAB"),
    ("Languages", "Laravel", "Backend & APIs", "Laravel"),
]

NEW_SKILLS = [
    ("Programming Languages", "SQL"),
    ("Backend & APIs", "Django"),
    ("AI & Machine Learning", "Keras"),
    ("AI & Machine Learning", "OpenCV"),
    ("Data Science & MLOps", "NumPy"),
    ("Data Science & MLOps", "Pandas"),
    ("Data Science & MLOps", "Matplotlib"),
    ("Data Science & MLOps", "BigQuery"),
    ("Data Science & MLOps", "Power BI"),
    ("Cloud & DevOps", "Container Networking"),
    ("Cloud & DevOps", "Pulumi"),
    ("Databases & Messaging", "MongoDB"),
    ("Databases & Messaging", "Redis"),
    ("Databases & Messaging", "RabbitMQ"),
    ("Design & Engineering Tools", "VS Code"),
    ("Design & Engineering Tools", "Cisco Packet Tracer"),
    ("Design & Engineering Tools", "Adobe Photoshop"),
    ("Design & Engineering Tools", "DaVinci Resolve"),
    ("Writing & Office Tools", "LaTeX"),
    ("Writing & Office Tools", "Microsoft Word"),
    ("Writing & Office Tools", "Microsoft PowerPoint"),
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
