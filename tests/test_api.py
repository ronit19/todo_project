import sqlite3, pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import init_db, get_connection

client = TestClient(app)

@pytest.fixture(autouse=True)
def prepare_db():
    init_db()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM tasks;')
    conn.commit()
    conn.close()
    yield

def test_create_and_get_task():
    resp = client.post('/api/tasks', json={
        'title': 'Test Task',
        'description': 'desc',
        'due_date': '2025-09-30',
        'status': 'pending'
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data['title'] == 'Test Task'
    task_id = data['id']

    resp2 = client.get(f'/api/tasks/{task_id}')
    assert resp2.status_code == 200
    got = resp2.json()
    assert got['id'] == task_id
    assert got['title'] == 'Test Task'

def test_list_and_delete():
    client.post('/api/tasks', json={'title':'A'})
    client.post('/api/tasks', json={'title':'B'})
    r = client.get('/api/tasks')
    assert r.status_code == 200
    assert len(r.json()) >= 2

    tasks = r.json()
    tid = tasks[0]['id']
    d = client.delete(f'/api/tasks/{tid}')
    assert d.status_code == 200
    assert d.json()['ok'] is True
