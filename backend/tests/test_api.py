import pytest
from httpx import AsyncClient, ASGITransport
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set test environment variables BEFORE importing the app.
# Use the in-memory asyncpg-compatible engine (Neon provides this via DATABASE_URL
# in CI). For local tests, set DATABASE_URL in the environment to a Postgres URL
# (e.g. a local docker postgres) — SQLite is no longer supported because the
# real architecture uses asyncpg + pgvector.
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./test_portfolio.db")
os.environ.setdefault("TESTING", "true")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("CLOUDINARY_CLOUD_NAME", "test-cloud")
os.environ.setdefault("CLOUDINARY_API_KEY", "test-key")
os.environ.setdefault("CLOUDINARY_API_SECRET", "test-secret")

from main import app
from database import Base, engine
from services import rag_pipeline
from services.seed_data import seed_database


@pytest.fixture(autouse=True)
async def setup_db():
    """Initialize database and the in-memory RAG store before tests.

    The SQL schema is created by Alembic migrations in production; for tests we
    just ensure the RAG pipeline has a corpus loaded. In production the
    ``main.py`` lifespan does this automatically — here we repeat it so tests
    can run standalone (no server boot required).
    """
    from config import settings as _settings
    pdf_path = _settings.PDF_PATH
    if os.path.exists(pdf_path):
        await rag_pipeline.initialize_from_pdf(pdf_path)
    else:
        # PDF is not bundled with the test environment; skip the RAG load.
        # Tests that depend on chat/RAG responses should be skipped separately.
        pass
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    await seed_database()
    yield
    # Cleanup test database
    if os.path.exists("./test_portfolio.db"):
        try:
            os.remove("./test_portfolio.db")
        except OSError:
            pass
    await engine.dispose()


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_health_check():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.anyio
async def test_login_success():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Use default credentials
        response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.anyio
async def test_login_failure():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "wrongpassword"},
        )
    assert response.status_code == 401


@pytest.mark.anyio
async def test_admin_route_requires_auth():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.put(
            "/api/admin/about",
            json={"bio": "test", "title": "test"},
        )
    assert response.status_code == 403


@pytest.mark.anyio
async def test_get_about():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/about")
    assert response.status_code == 200
    data = response.json()
    assert "bio" in data
    assert "title" in data


@pytest.mark.anyio
async def test_admin_about_update_preserves_unsubmitted_fields():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        first_update = await client.put(
            "/api/admin/about",
            json={
                "bio": "Portfolio bio",
                "title": "Portfolio title",
                "photo_url": "https://example.com/profile.png",
                "cv_file_path": "https://example.com/cv.pdf",
                "education": "Previous education text",
            },
            headers=headers,
        )
        assert first_update.status_code == 200

        education = (
            "A recent graduate student from Department of Electronics and "
            "Telecommunication Engineering (ETE) at Chittagong University "
            "of Engineering and Technology (CUET)."
        )
        update_response = await client.put(
            "/api/admin/about",
            json={
                "bio": "Updated portfolio bio",
                "title": "Updated portfolio title",
                "education": education,
            },
            headers=headers,
        )
        assert update_response.status_code == 200
        assert update_response.json()["education"] == education

        about_response = await client.get(
            "/api/admin/about",
            headers=headers,
        )
        assert about_response.status_code == 200
        assert about_response.json()["photo_url"] == "https://example.com/profile.png"
        assert about_response.json()["cv_file_path"] == "https://example.com/cv.pdf"


@pytest.mark.anyio
async def test_get_projects():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/projects")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.anyio
async def test_get_skills():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/skills")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.anyio
async def test_get_research():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/research")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.anyio
async def test_chat_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/chat",
            json={"message": "Tell me about Muhammad Junayed"},
        )
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert isinstance(data["response"], str)
    assert len(data["response"]) > 0


@pytest.mark.anyio
async def test_verify_token_invalid():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/api/auth/verify",
            headers={"Authorization": "Bearer invalid-token"},
        )
    assert response.status_code == 401


@pytest.mark.anyio
async def test_verify_token_valid():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Login first
        login_response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        token = login_response.json()["access_token"]

        # Verify token
        response = await client.get(
            "/api/auth/verify",
            headers={"Authorization": f"Bearer {token}"},
        )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "valid"


@pytest.mark.anyio
async def test_get_experiences():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/experiences")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.anyio
async def test_post_contact():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/contact",
            json={
                "name": "Test User",
                "email": "test@example.com",
                "message": "Hello, this is a test message.",
            },
        )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test User"
    assert data["email"] == "test@example.com"
    assert data["message"] == "Hello, this is a test message."
    assert "id" in data


@pytest.mark.anyio
async def test_get_admin_database():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Login first
        login_response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        token = login_response.json()["access_token"]

        # Get database info
        response = await client.get(
            "/api/admin/database",
            headers={"Authorization": f"Bearer {token}"},
        )
    assert response.status_code == 200
    data = response.json()
    assert "tables" in data
    assert isinstance(data["tables"], list)
    # Should have at least the core tables
    table_names = [t["name"] for t in data["tables"]]
    assert "projects" in table_names
    assert "contact_messages" in table_names
    assert "documents" in table_names


@pytest.mark.anyio
async def test_admin_experiences_crud():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Login first
        login_response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Create experience
        response = await client.post(
            "/api/admin/experiences",
            json={
                "title": "Software Engineer",
                "organization": "Test Corp",
                "company_url": "https://test.example",
                "period": "2022-2023",
                "description": "Built things",
            },
            headers=headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Software Engineer"
        assert data["experience_type"] == "professional"
        assert data["company_url"] == "https://test.example"
        exp_id = data["id"]

        # Update experience
        response = await client.put(
            f"/api/admin/experiences/{exp_id}",
            json={
                "title": "Senior Software Engineer",
                "organization": "Test Corp",
                "experience_type": "volunteer",
                "company_url": "https://test.example/careers",
                "period": "2022-2024",
                "description": "Built more things",
            },
            headers=headers,
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Senior Software Engineer"
        assert response.json()["experience_type"] == "volunteer"
        assert response.json()["company_url"] == "https://test.example/careers"

        public_response = await client.get("/api/experiences")
        public_experience = next(
            item for item in public_response.json() if item["id"] == exp_id
        )
        assert public_experience["experience_type"] == "volunteer"

        legacy_update = await client.put(
            f"/api/admin/experiences/{exp_id}",
            json={
                "title": "Senior Software Engineer",
                "organization": "Test Corp",
                "period": "2022-2024",
                "description": "Updated by an older admin form",
            },
            headers=headers,
        )
        assert legacy_update.status_code == 200
        assert legacy_update.json()["experience_type"] == "volunteer"
        assert legacy_update.json()["company_url"] == "https://test.example/careers"

        # Delete experience
        response = await client.delete(
            f"/api/admin/experiences/{exp_id}",
            headers=headers,
        )
        assert response.status_code == 200


@pytest.mark.anyio
async def test_certificate_issuer_website_url():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = await client.post(
            "/api/admin/certificates",
            json={
                "name": "Test Certificate",
                "issuer": "Test Issuer",
                "issuer_url": "https://issuer.example",
                "date": "2025",
            },
            headers=headers,
        )
        assert response.status_code == 200
        certificate_id = response.json()["id"]
        assert response.json()["issuer"] == "Test Issuer"
        assert response.json()["issuer_url"] == "https://issuer.example"
        assert response.json()["file_path"] is None

        public_response = await client.get("/api/certificates")
        certificate = next(
            item for item in public_response.json() if item["id"] == certificate_id
        )
        assert certificate["issuer_url"] == "https://issuer.example"

        delete_response = await client.delete(
            f"/api/admin/certificates/{certificate_id}",
            headers=headers,
        )
        assert delete_response.status_code == 200


@pytest.mark.anyio
async def test_admin_messages():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # First create a contact message
        await client.post(
            "/api/contact",
            json={
                "name": "Msg User",
                "email": "msg@example.com",
                "message": "Test message for admin",
            },
        )

        # Login
        login_response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # List messages
        response = await client.get("/api/admin/messages", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

        # Delete message
        msg_id = data[0]["id"]
        response = await client.delete(
            f"/api/admin/messages/{msg_id}", headers=headers
        )
        assert response.status_code == 200


@pytest.mark.anyio
async def test_admin_settings_get():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Login
        login_response = await client.post(
            "/api/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Get settings
        response = await client.get("/api/admin/settings", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "hf_model_id" in data
        assert "has_token" in data
