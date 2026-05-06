import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        yield client

@pytest.mark.asyncio
async def test_valid_user_data(client):
    user_data = {
        "username": "john_doe",
        "age": 25,
        "email": "john@example.com",
        "password": "secure123",
        "phone": "+123456789"
    }
    response = await client.post("/users/validate", json=user_data)
    assert response.status_code == 201
    assert response.json()["username"] == "john_doe"

@pytest.mark.asyncio
async def test_invalid_age(client):
    user_data = {
        "username": "john_doe",
        "age": 17,  # Меньше 18
        "email": "john@example.com",
        "password": "secure123"
    }
    response = await client.post("/users/validate", json=user_data)
    assert response.status_code == 422  # Validation error

@pytest.mark.asyncio
async def test_invalid_email(client):
    user_data = {
        "username": "john_doe",
        "age": 25,
        "email": "not-an-email",
        "password": "secure123"
    }
    response = await client.post("/users/validate", json=user_data)
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_short_password(client):
    user_data = {
        "username": "john_doe",
        "age": 25,
        "email": "john@example.com",
        "password": "short"
    }
    response = await client.post("/users/validate", json=user_data)
    assert response.status_code == 422