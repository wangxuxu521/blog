import sqlite3
from typing import List, Optional, Dict
from pathlib import Path

DB_PATH = Path(__file__).parent / "blog.db"


def get_conn():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        slug TEXT UNIQUE,
        created_at TEXT
    )
    """
    )
    conn.commit()
    conn.close()


def create_post(title: str, content: str, slug: Optional[str], created_at: Optional[str]) -> Dict:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO posts (title, content, slug, created_at) VALUES (?, ?, ?, ?)",
        (title, content, slug, created_at),
    )
    conn.commit()
    post_id = cur.lastrowid
    row = cur.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def list_posts(limit: int = 100, offset: int = 0) -> List[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    rows = cur.execute("SELECT * FROM posts ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_post_by_id(post_id: int) -> Optional[Dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_post_by_slug(slug: str) -> Optional[Dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM posts WHERE slug = ?", (slug,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_post(post_id: int, title: str, content: str) -> Optional[Dict]:
    conn = get_conn()
    conn.execute("UPDATE posts SET title = ?, content = ? WHERE id = ?", (title, content, post_id))
    conn.commit()
    row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def delete_post(post_id: int) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    affected = cur.rowcount
    conn.close()
    return affected > 0
