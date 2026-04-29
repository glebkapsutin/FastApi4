import pytest
from faker import Faker
from httpx import ASGITransport, AsyncClient

from app.main import app, reset_user_store

fake = Faker('ru_RU')


@pytest.fixture(autouse=True)
def _reset_store() -> None:
    reset_user_store()


@pytest.mark.asyncio
async def test_create_user_async() -> None:
    payload = {
        'username': fake.user_name(),
        'age': fake.random_int(min=19, max=70),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
        response = await client.post('/users', json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data['id'] == 1
    assert data['username'] == payload['username']


@pytest.mark.asyncio
async def test_get_existing_user_async() -> None:
    payload = {
        'username': fake.user_name(),
        'age': fake.random_int(min=19, max=70),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
        created = await client.post('/users', json=payload)
        user_id = created.json()['id']

        response = await client.get(f'/users/{user_id}')

    assert response.status_code == 200
    assert response.json()['username'] == payload['username']


@pytest.mark.asyncio
async def test_get_missing_user_async() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
        response = await client.get('/users/999')

    assert response.status_code == 404
    assert response.json()['detail'] == 'User not found'


@pytest.mark.asyncio
async def test_delete_existing_user_async() -> None:
    payload = {
        'username': fake.user_name(),
        'age': fake.random_int(min=19, max=70),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
        created = await client.post('/users', json=payload)
        user_id = created.json()['id']

        delete_resp = await client.delete(f'/users/{user_id}')

    assert delete_resp.status_code == 204


@pytest.mark.asyncio
async def test_delete_same_user_twice_async() -> None:
    payload = {
        'username': fake.user_name(),
        'age': fake.random_int(min=19, max=70),
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
        created = await client.post('/users', json=payload)
        user_id = created.json()['id']

        first_delete = await client.delete(f'/users/{user_id}')
        second_delete = await client.delete(f'/users/{user_id}')

    assert first_delete.status_code == 204
    assert second_delete.status_code == 404


@pytest.mark.asyncio
async def test_invalid_payload_async() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
        response = await client.post('/users', json={'age': 30})

    assert response.status_code == 422
