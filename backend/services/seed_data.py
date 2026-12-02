import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import AboutContent, Project, Skill, Research, async_session

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Content seeding (About, Projects, Skills, Research).
#
# NOTE: RAG lives in services/rag_pipeline.py and is auto-loaded from
# settings.PDF_PATH inside the FastAPI lifespan in main.py — so this file no
# longer touches the vector store at all. There is no admin upload endpoint
# for PDFs anymore; the chatbot's knowledge base is the local file
# `backend/pdf_rag/Muhammad_Junayed_RAG_Knowledge_Base.pdf`, which is reloaded
# automatically on every Render boot/redeploy.
# ---------------------------------------------------------------------------


async def seed_database():
    """Seed the database with Muhammad Junayed's profile data."""
    async with async_session() as session:
        # Check if already seeded
        result = await session.execute(select(AboutContent))
        if result.scalar_one_or_none() is not None:
            return

        # Seed About content
        about = AboutContent(
            bio=(
                "I am Muhammad Junayed, an AI Engineering Enthusiast specializing in "
                "Computer Vision and Cloud-Native ML Systems. Currently a final-year "
                "ETE student at CUET, I am passionate about building intelligent systems "
                "that solve real-world problems. My work spans from RAG pipelines and "
                "LLM applications to industrial computer vision and MLOps."
            ),
            title="AI Engineering Enthusiast | Computer Vision | Cloud-Native ML Systems",
            education=(
                "A recent graduate student from Department of Electronics and "
                "Telecommunication Engineering (ETE) at Chittagong University "
                "of Engineering and Technology (CUET)."
            ),
            photo_url=None,
        )
        session.add(about)

        # Seed Projects
        projects_data = [
            {
                "name": "AroBot",
                "description": "Agentic RAG Multi-Modal Chatbot for healthcare",
                "tech_stack": "FastAPI, OCR, LangSmith, Pinecone, Ollama",
                "repo_url": "https://github.com/MD-Junayed000/AroBot",
                "order": 1,
            },
            {
                "name": "Uber Fare Prediction",
                "description": "MLOps pipeline with Airflow + ZenML",
                "tech_stack": "Airflow, ZenML, MLflow, Flask, PostgreSQL",
                "order": 2,
            },
            {
                "name": "Tabular-QA",
                "description": "QA over structured datasets (SemEval DataBench)",
                "tech_stack": "Semantic matching, Transformers",
                "repo_url": "https://github.com/MD-Junayed000/Tabular-QA",
                "order": 3,
            },
            {
                "name": "WM811k Wafer Defect Recognition",
                "description": "Industrial vision with CNN + Grad-CAM",
                "tech_stack": "CNN, Grad-CAM, Computer Vision",
                "order": 4,
            },
            {
                "name": "Wavelet EEG + Vision Transformer",
                "description": "EEG classification for alcoholic vs control",
                "tech_stack": "ViT, Signal Processing",
                "order": 5,
            },
            {
                "name": "Bistro-92",
                "description": "Go microservices + React restaurant management",
                "tech_stack": "Go, React, RabbitMQ, Temporal",
                "repo_url": "https://github.com/MD-Junayed000/Bistro-92",
                "order": 6,
            },
            {
                "name": "Graph Algorithm Visualizer",
                "description": "Interactive graph visualization with ML prediction",
                "tech_stack": "React, Flask, TensorFlow",
                "order": 7,
            },
            {
                "name": "Smart Attendance System",
                "description": "Face Recognition + RFID attendance",
                "tech_stack": "Flask, Face Recognition, RFID",
                "order": 8,
            },
            {
                "name": "Aroma Pharmacy",
                "description": "PHP e-commerce platform",
                "tech_stack": "PHP, MySQL",
                "repo_url": "https://github.com/MD-Junayed000/Aroma-Pharmacy",
                "order": 9,
            },
            {
                "name": "Bangladesh Medicine Scraper",
                "description": "Web scraper for medicine data",
                "tech_stack": "Scrapy, Playwright, PostgreSQL, Django/DRF",
                "repo_url": "https://github.com/MD-Junayed000/Bangladesh_Medicine_Scraper",
                "order": 10,
            },
            {
                "name": "NLP from Scratch",
                "description": "NLP learning lab",
                "tech_stack": "Python, LSTM, BERT",
                "repo_url": "https://github.com/MD-Junayed000/NLP_from_Scratch",
                "order": 11,
            },
            {
                "name": "Credit Card Fraud Detection",
                "description": "ML fraud detection app",
                "tech_stack": "SMOTE, Random Forest, XGBoost",
                "repo_url": "https://github.com/MD-Junayed000/Credit-Card-Fraud-Detection-App",
                "order": 12,
            },
            {
                "name": "Async Tasks",
                "description": "Production-ready async task processing",
                "tech_stack": "Flask, Celery, RabbitMQ, Redis, Docker, AWS EC2, Pulumi",
                "repo_url": "https://github.com/MD-Junayed000/Async-tasks-main",
                "order": 13,
            },
        ]
        for p in projects_data:
            session.add(Project(**p))

        # Seed Skills
        skills_data = [
            {"category": "Software Engineering", "name": "C++", "proficiency": 0.7},
            {"category": "Software Engineering", "name": "JavaScript", "proficiency": 0.85},
            {"category": "Software Engineering", "name": "MATLAB", "proficiency": 0.6},
            {"category": "Software Engineering", "name": "PHP", "proficiency": 0.65},
            {"category": "Software Engineering", "name": "Python", "proficiency": 0.95},
            {"category": "Data Engineering & MLOps", "name": "SQL", "proficiency": 0.0},
            {"category": "Software Engineering", "name": "CSS3", "proficiency": 0.8},
            {"category": "Software Engineering", "name": "HTML5", "proficiency": 0.85},
            {"category": "Software Engineering", "name": "React", "proficiency": 0.8},
            {"category": "Software Engineering", "name": "Django", "proficiency": 0.0},
            {"category": "Software Engineering", "name": "FastAPI", "proficiency": 0.9},
            {"category": "Software Engineering", "name": "Flask", "proficiency": 0.85},
            {"category": "Software Engineering", "name": "Laravel", "proficiency": 0.65},
            {"category": "Software Engineering", "name": "Node.js", "proficiency": 0.75},
            {"category": "Software Engineering", "name": "REST APIs", "proficiency": 0.9},
            {"category": "AI & Machine Learning", "name": "Computer Vision", "proficiency": 0.9},
            {"category": "AI & Machine Learning", "name": "Generative Adversarial Networks (GANs)", "proficiency": 0.75},
            {"category": "AI & Machine Learning", "name": "Keras", "proficiency": 0.0},
            {"category": "AI & Machine Learning", "name": "Natural Language Processing (NLP)", "proficiency": 0.85},
            {"category": "AI & Machine Learning", "name": "OpenCV", "proficiency": 0.0},
            {"category": "AI & Machine Learning", "name": "PyTorch", "proficiency": 0.9},
            {"category": "AI & Machine Learning", "name": "scikit-learn", "proficiency": 0.85},
            {"category": "AI & Machine Learning", "name": "TensorFlow", "proficiency": 0.85},
            {"category": "AI & Machine Learning", "name": "Transformers", "proficiency": 0.85},
            {"category": "AI & Machine Learning", "name": "AI Agent Orchestration", "proficiency": 0.8},
            {"category": "AI & Machine Learning", "name": "OCR & Information Retrieval", "proficiency": 0.8},
            {"category": "AI & Machine Learning", "name": "Prompt Engineering", "proficiency": 0.85},
            {"category": "AI & Machine Learning", "name": "Retrieval-Augmented Generation (RAG)", "proficiency": 0.9},
            {"category": "Data Engineering & MLOps", "name": "Airflow", "proficiency": 0.8},
            {"category": "Data Engineering & MLOps", "name": "BigQuery", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "Matplotlib", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "MLflow", "proficiency": 0.85},
            {"category": "Data Engineering & MLOps", "name": "NumPy", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "Pandas", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "Power BI", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "Reproducible ML Training", "proficiency": 0.8},
            {"category": "Data Engineering & MLOps", "name": "ZenML", "proficiency": 0.8},
            {"category": "Cloud & DevOps", "name": "Amazon Web Services (AWS)", "proficiency": 0.75},
            {"category": "Cloud & DevOps", "name": "CI/CD Workflows", "proficiency": 0.8},
            {"category": "Cloud & DevOps", "name": "Container Networking", "proficiency": 0.0},
            {"category": "Cloud & DevOps", "name": "Docker", "proficiency": 0.85},
            {"category": "Cloud & DevOps", "name": "Pulumi", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "MongoDB", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "PostgreSQL", "proficiency": 0.8},
            {"category": "Data Engineering & MLOps", "name": "RabbitMQ", "proficiency": 0.0},
            {"category": "Data Engineering & MLOps", "name": "Redis", "proficiency": 0.0},
            {"category": "Engineering & Productivity Tools", "name": "Adobe Photoshop", "proficiency": 0.0},
            {"category": "Engineering & Productivity Tools", "name": "Cisco Packet Tracer", "proficiency": 0.0},
            {"category": "Engineering & Productivity Tools", "name": "DaVinci Resolve", "proficiency": 0.0},
            {"category": "Engineering & Productivity Tools", "name": "VS Code", "proficiency": 0.0},
            {"category": "Engineering & Productivity Tools", "name": "LaTeX", "proficiency": 0.0},
            {"category": "Engineering & Productivity Tools", "name": "Microsoft PowerPoint", "proficiency": 0.0},
            {"category": "Engineering & Productivity Tools", "name": "Microsoft Word", "proficiency": 0.0},
        ]
        for s in skills_data:
            session.add(Skill(**s))

        # Seed Research
        research_data = [
            {
                "title": "B.Sc. thesis: Hallucination detection/mitigation in LLMs",
                "status": "Ongoing",
                "year": 2024,
            },
            {
                "title": "CNN-based defect recognition for silicon wafer maps",
                "venue": "ICAEEE 2024, IEEE",
                "year": 2024,
            },
            {
                "title": "Vision Transformer for breast ultrasound classification",
                "venue": "SPICSCON 2025",
                "year": 2025,
            },
            {
                "title": "Prompt-engineering with AI tutors",
                "venue": "BEA 2025 / ACL workshop",
                "year": 2025,
            },
        ]
        for r in research_data:
            session.add(Research(**r))

        await session.commit()

