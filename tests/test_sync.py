from fastapi.testclient import TestClient

from app.main import app, reset_user_store

client = TestClient(app)


def setup_function() -> None:
    reset_user_store()


def test_custom_exception_a() -> None:
    response = client.get('/demo/custom-a')
    assert response.status_code == 409
    data = response.json()
    assert data['error_code'] == 'CUSTOM_A'
    assert 'Business rule A failed' in data['message']


def test_custom_exception_b_not_found() -> None:
    response = client.get('/demo/custom-b/777')
    assert response.status_code == 404
    data = response.json()
    assert data['error_code'] == 'CUSTOM_B'


def test_validation_error_for_payload() -> None:
    response = client.post(
        '/validate-user',
        json={
            'username': 'alex',
            'age': 16,
            'email': 'bad-email-format',
            'password': '123',
        },
    )
    assert response.status_code == 422
    data = response.json()
    assert data['error_code'] == 'VALIDATION_ERROR'
    assert isinstance(data['details'], list)


def test_validation_success() -> None:
    response = client.post(
        '/validate-user',
        json={
            'username': 'alex',
            'age': 21,
            'email': 'alex@example.com',
            'password': 'qwerty123',
        },
    )
    assert response.status_code == 200
    assert response.json()['username'] == 'alex'


def test_memory_users_crud_flow() -> None:
    create_resp = client.post('/users', json={'username': 'bob', 'age': 25})
    assert create_resp.status_code == 201
    user_id = create_resp.json()['id']

    get_resp = client.get(f'/users/{user_id}')
    assert get_resp.status_code == 200
    assert get_resp.json()['username'] == 'bob'

    del_resp = client.delete(f'/users/{user_id}')
    assert del_resp.status_code == 204

    second_del = client.delete(f'/users/{user_id}')
    assert second_del.status_code == 404
