import json
import sys
import os
import pytest

# Ensure backend package root is on sys.path so imports like `from app import ...` work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from models import Task, Comment


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / 'test.db'
    app = create_app(test_config={'DATABASE_URI': f'sqlite:///{db_path}'})
    app.config['TESTING'] = True

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_add_edit_delete_comment(client):
    # create a task first
    rv = client.post('/api/tasks/', json={'title': 'T1'})
    assert rv.status_code == 201
    task = rv.get_json()
    task_id = task['id']

    # add comment
    rv = client.post(f'/api/tasks/{task_id}/comments', json={'content': 'hello', 'author': 'A'})
    assert rv.status_code == 201
    comment = rv.get_json()
    assert comment['content'] == 'hello'

    comment_id = comment['id']

    # edit comment
    rv = client.put(f'/api/tasks/{task_id}/comments/{comment_id}', json={'content': 'edited', 'author': 'B'})
    assert rv.status_code == 200
    edited = rv.get_json()
    assert edited['content'] == 'edited'
    assert edited['author'] == 'B'

    # list comments
    rv = client.get(f'/api/tasks/{task_id}/comments')
    assert rv.status_code == 200
    arr = rv.get_json()
    assert len(arr) == 1

    # delete comment
    rv = client.delete(f'/api/tasks/{task_id}/comments/{comment_id}')
    assert rv.status_code == 204

    # ensure deleted
    rv = client.get(f'/api/tasks/{task_id}/comments')
    assert rv.status_code == 200
    arr = rv.get_json()
    assert len(arr) == 0
