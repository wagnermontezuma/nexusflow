import pytest
import httpx

from ..main import app
from ..database import engine
from ..models import Base

@pytest.fixture(autouse=True)
def setup_db():
    # Recreate tables before each test
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.mark.asyncio
async def test_signup_success():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://testserver") as client:
        payload = {"name": "Test User", "email": "test@example.com", "password": "password123"}
        response = await client.post("/api/auth/signup", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["email"] == payload["email"]

@pytest.mark.asyncio
async def test_duplicate_email():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://testserver") as client:
        payload = {"name": "Tester", "email": "dup@example.com", "password": "password123"}
        await client.post("/api/auth/signup", json=payload)
        response = await client.post("/api/auth/signup", json=payload)
        assert response.status_code == 409
        error = response.json()
        assert error["detail"] == "Email already registered"
