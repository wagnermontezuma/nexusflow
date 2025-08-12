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
async def test_login_success():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://testserver") as client:
        # First, sign up the user
        signup_payload = {"name": "Login User", "email": "login@example.com", "password": "password123"}
        signup_response = await client.post("/api/auth/signup", json=signup_payload)
        assert signup_response.status_code == 200

        # Then, attempt to log in
        login_payload = {"name": "", "email": "login@example.com", "password": "password123"}
        response = await client.post("/api/auth/login", json=login_payload)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_login_invalid_credentials():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://testserver") as client:
        # Attempt login without signing up
        login_payload = {"name": "", "email": "no_user@example.com", "password": "wrongpass"}
        response = await client.post("/api/auth/login", json=login_payload)
        assert response.status_code == 401
        error = response.json()
        assert error["detail"] == "Incorrect email or password"
