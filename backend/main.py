from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import re

app = FastAPI(title="Blog API")

# 开发阶段放宽 CORS，允许常见的本地 Vite 端口
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Post(BaseModel):
    id: int
    title: str
    content: str
    slug: Optional[str] = None
    created_at: Optional[str] = None


class PostCreate(BaseModel):
    title: str
    content: str


# 简单内存存储
posts: List[Post] = []
next_id = 1


def slugify(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9\-\s]", "", s)
    s = re.sub(r"[\s]+", "-", s).strip("-")
    return s


@app.get("/posts", response_model=List[Post])
def list_posts():
    return posts


@app.post("/posts", response_model=Post)
def create_post(p: PostCreate):
    global next_id
    post = Post(
        id=next_id,
        title=p.title,
        content=p.content,
        slug=slugify(p.title) or f"post-{next_id}",
        created_at=datetime.utcnow().isoformat() + "Z",
    )
    next_id += 1
    posts.append(post)
    return post


@app.get("/posts/{post_id}", response_model=Post)
def get_post(post_id: int):
    for p in posts:
        if p.id == post_id:
            return p
    raise HTTPException(status_code=404, detail="Post not found")


@app.get("/posts/slug/{slug}", response_model=Post)
def get_post_by_slug(slug: str):
    for p in posts:
        if p.slug == slug:
            return p
    raise HTTPException(status_code=404, detail="Post not found")


@app.put("/posts/{post_id}", response_model=Post)
def update_post(post_id: int, p: PostCreate):
    for idx, existing in enumerate(posts):
        if existing.id == post_id:
            post = Post(id=post_id, title=p.title, content=p.content)
            posts[idx] = post
            return post
    raise HTTPException(status_code=404, detail="Post not found")


@app.delete("/posts/{post_id}")
def delete_post(post_id: int):
    for idx, existing in enumerate(posts):
        if existing.id == post_id:
            posts.pop(idx)
            return {"ok": True}
    raise HTTPException(status_code=404, detail="Post not found")
