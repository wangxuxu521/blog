"""
Quick script to validate DB CRUD operations. Run with the project's python:

python test_db.py

This script is simple and uses asserts; it's not a pytest test to avoid adding test deps.
"""
import sys
from pathlib import Path

# Ensure backend folder is on path so we can import db when running this file directly
BASE = Path(__file__).parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

import db


def run():
    # Ensure fresh DB for test
    # Delete DB file if exists (safe for dev)
    try:
        import os
        p = db.DB_PATH
        if p.exists():
            os.remove(p)
    except Exception:
        pass

    db.init_db()

    # Create
    post = db.create_post('Test Title', 'Hello **world**', 'test-title', 'tag1,tag2')
    assert post['id'] > 0
    pid = post['id']

    # Read
    got = db.get_post_by_id(pid)
    assert got is not None and got['title'] == 'Test Title'

    # Update
    up = db.update_post(pid, 'Updated', 'New content')
    assert up is not None and up['title'] == 'Updated'

    # List
    listed = db.list_posts(limit=10, offset=0)
    assert any(p['id'] == pid for p in listed)

    # Delete
    ok = db.delete_post(pid)
    assert ok is True

    # Confirm deleted
    gone = db.get_post_by_id(pid)
    assert gone is None

    print('DB smoke tests passed')


if __name__ == '__main__':
    run()
