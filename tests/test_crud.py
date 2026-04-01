import sys
from pathlib import Path

# ensure tests can import the app module from repo root
sys.path.insert(0, Path(__file__).resolve().parents[1].as_posix())

import pytest
from app import app, TASKS

@pytest.fixture(autouse=True)
def reset_state():
    # per-test reset of in-memory storage
    TASKS.clear()
    app.NEXT_ID = 1

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

# 1) CREATE + READ

def test_create_task_and_verify_list(client):
    # Arrange
    new_title = 'Buy milk'

    # Act
    resp = client.post('/tasks', json={'title': new_title})

    # Assert
    assert resp.status_code == 201
    body = resp.get_json()
    assert body['title'] == new_title
    assert 'id' in body

    # READ/VERIFY list contains created task
    list_resp = client.get('/tasks')
    assert list_resp.status_code == 200
    all_tasks = list_resp.get_json()
    assert any(task['title'] == new_title for task in all_tasks)

# 2) UPDATE + READ

def test_update_task_and_verify(client):
    # Arrange
    create_resp = client.post('/tasks', json={'title': 'Old title'})
    assert create_resp.status_code == 201
    task_id = create_resp.get_json()['id']

    # Act
    update_resp = client.put(f'/tasks/{task_id}', json={'title': 'New title'})

    # Assert
    assert update_resp.status_code == 200
    assert update_resp.get_json()['title'] == 'New title'

    # READ/VERIFY list contains updated task
    list_resp = client.get('/tasks')
    assert list_resp.status_code == 200
    tasks = list_resp.get_json()
    assert any(task['id'] == task_id and task['title'] == 'New title' for task in tasks)

# 3) DELETE + READ

def test_delete_task_and_verify(client):
    # Arrange
    create_resp = client.post('/tasks', json={'title': 'To be deleted'})
    assert create_resp.status_code == 201
    task_id = create_resp.get_json()['id']

    # Act
    delete_resp = client.delete(f'/tasks/{task_id}')

    # Assert
    assert delete_resp.status_code == 204

    # READ/VERIFY task is gone
    list_resp = client.get('/tasks')
    assert list_resp.status_code == 200
    assert all(task['id'] != task_id for task in list_resp.get_json())
