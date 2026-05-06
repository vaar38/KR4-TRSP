import pytest
from httpx import AsyncClient, ASGITransport
from main import app
from routers.users import clear_db
from faker import Faker

fake = Faker()


@pytest.fixture
async def client():
    async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
    ) as client:
        yield client


@pytest.fixture
def clean_db():
    clear_db()
    yield
    clear_db()


@pytest.mark.asyncio
async def test_create_user(client, clean_db):
    user_data = {
        "username": fake.name(),
        "age": fake.random_int(min=18, max=99)
    }
    response = await client.post("/api/users/", json=user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == user_data["username"]
    assert data["age"] == user_data["age"]
    assert "id" in data


@pytest.mark.asyncio
async def test_get_existing_user(client, clean_db):
    user_data = {
        "username": fake.name(),
        "age": fake.random_int(min=18, max=99)
    }
    create_response = await client.post("/api/users/", json=user_data)
    user_id = create_response.json()["id"]

    response = await client.get(f"/api/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["username"] == user_data["username"]


@pytest.mark.asyncio
async def test_get_nonexistent_user(client, clean_db):
    response = await client.get("/api/users/99999")
    assert response.status_code == 404
    assert "User not found" in response.text


@pytest.mark.asyncio
async def test_delete_existing_user(client, clean_db):
    user_data = {
        "username": fake.name(),
        "age": fake.random_int(min=18, max=99)
    }
    create_response = await client.post("/api/users/", json=user_data)
    user_id = create_response.json()["id"]

    delete_response = await client.delete(f"/api/users/{user_id}")
    assert delete_response.status_code == 204

    get_response = await client.get(f"/api/users/{user_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_user(client, clean_db):
    response = await client.delete("/api/users/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_twice(client, clean_db):
    user_data = {
        "username": fake.name(),
        "age": fake.random_int(min=18, max=99)
    }
    create_response = await client.post("/api/users/", json=user_data)
    user_id = create_response.json()["id"]

    response1 = await client.delete(f"/api/users/{user_id}")
    assert response1.status_code == 204

    response2 = await client.delete(f"/api/users/{user_id}")
    assert response2.status_code == 404