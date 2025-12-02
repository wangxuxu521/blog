import sqlite3
import re
from typing import List, Optional, Dict
from pathlib import Path
from uuid import uuid4

DB_PATH = Path(__file__).parent / "blog.db"


def get_conn():
    # increase timeout to allow waiting for brief locks
    # and allow connections to be used from different threads
    conn = sqlite3.connect(str(DB_PATH), timeout=30, check_same_thread=False)
    # set some pragmas per-connection to improve concurrency
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
    except Exception:
        # ignore if pragmas are not supported for some reason
        pass
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    # ensure WAL is enabled for better concurrent reads/writes
    try:
        cur.execute("PRAGMA journal_mode=WAL;")
    except Exception:
        pass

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


def _slugify(s: str) -> str:
    if not s:
        return ""
    s = s.lower()
    # remove characters not letters, numbers, dash or space
    s = re.sub(r"[^a-z0-9\-\s]", "", s)
    s = re.sub(r"[\s]+", "-", s).strip("-")
    return s


def create_post(title: str, content: str, slug: Optional[str], created_at: Optional[str]) -> Dict:
    conn = get_conn()
    cur = conn.cursor()

    # ensure we have a non-empty slug; generate from title or fallback to uuid
    base = slug or _slugify(title)
    if not base:
        base = f"post-{uuid4().hex[:8]}"

    candidate = base
    attempt = 0
    max_attempts = 10
    while attempt < max_attempts:
        try:
            cur.execute(
                "INSERT INTO posts (title, content, slug, created_at) VALUES (?, ?, ?, ?)",
                (title, content, candidate, created_at),
            )
            conn.commit()
            post_id = cur.lastrowid
            row = cur.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
            conn.close()
            return dict(row) if row else None
        except sqlite3.IntegrityError as e:
            # likely slug UNIQUE conflict; generate a new candidate and retry
            attempt += 1
            candidate = f"{base}-{attempt}"
            continue
    # if we exhausted attempts, raise the last integrity error
    conn.close()
    raise sqlite3.IntegrityError("failed to create unique slug after retries")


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
