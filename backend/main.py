from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import logging
import traceback
from datetime import datetime
import re
import db as _db
from fastapi import UploadFile, File, Request
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from uuid import uuid4
import logging
import llm as _llm

# configure simple file logging for debugging
logging.basicConfig(
    filename=str(Path(__file__).parent / "error.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

# prepare static upload directory and mount
STATIC_DIR = Path(__file__).parent / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Blog API")

# serve uploaded files at /media/
app.mount("/media", StaticFiles(directory=str(STATIC_DIR)), name="media")

# 开发阶段放宽 CORS，允许常见的本地 Vite 端口
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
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
    tags: Optional[List[str]] = None


class LLMRequest(BaseModel):
    prompt: str
    max_tokens: Optional[int] = 150
    temperature: Optional[float] = 0.2


# 简单内存存储
posts: List[Post] = []
next_id = 1


# initialize sqlite DB (creates file if missing)
_db.init_db()




def slugify(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9\-\s]", "", s)
    s = re.sub(r"[\s]+", "-", s).strip("-")
    return s


@app.get("/posts", response_model=List[Post])
def list_posts():
    # return persisted posts from sqlite
    rows = _db.list_posts(limit=1000)
    return [Post(**r) for r in rows]


@app.post("/posts", response_model=Post)
def create_post(p: PostCreate):
    # persist to sqlite
    try:
        created_at = datetime.utcnow().isoformat() + "Z"
        slug = slugify(p.title) or None
        row = _db.create_post(p.title, p.content, slug, created_at)
        return Post(**row)
    except Exception as e:
        # log the traceback for debugging
        logging.error("Error creating post: %s", e)
        logging.error(traceback.format_exc())
        # return a 500 with detail for easier frontend debugging
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    """Accept an uploaded file (image) and return a public absolute URL under /media/uploads/"""
    # sanitize extension
    suffix = Path(file.filename).suffix
    if not suffix:
        suffix = ""
    filename = f"{uuid4().hex}{suffix}"
    dest = UPLOAD_DIR / filename
    contents = await file.read()
    dest.write_bytes(contents)
    # build absolute URL based on request base URL so frontend can load it correctly
    base = str(request.base_url).rstrip("/")
    abs_url = f"{base}/media/uploads/{filename}"
    return {"url": abs_url}


@app.get("/posts/{post_id}", response_model=Post)
def get_post(post_id: int):
    row = _db.get_post_by_id(post_id)
    if row:
        return Post(**row)
    raise HTTPException(status_code=404, detail="Post not found")


@app.get("/posts/slug/{slug}", response_model=Post)
def get_post_by_slug(slug: str):
    row = _db.get_post_by_slug(slug)
    if row:
        return Post(**row)
    raise HTTPException(status_code=404, detail="Post not found")


@app.put("/posts/{post_id}", response_model=Post)
def update_post(post_id: int, p: PostCreate):
    row = _db.update_post(post_id, p.title, p.content)
    if row:
        return Post(**row)
    raise HTTPException(status_code=404, detail="Post not found")


@app.delete("/posts/{post_id}")
def delete_post(post_id: int):
    ok = _db.delete_post(post_id)
    if ok:
        return {"ok": True}
    raise HTTPException(status_code=404, detail="Post not found")


@app.post("/llm/generate")
def llm_generate(req: LLMRequest):
    """Generate text using the LangChain OpenAI wrapper.

    Requires `OPENAI_API_KEY` in environment. Returns `{"text": "..."}`.
    """
    try:
        text = _llm.generate_text(req.prompt, max_tokens=req.max_tokens or 150, temperature=req.temperature or 0.2)
        return {"text": text}
    except RuntimeError as e:
        # missing API key or config
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logging.error("LLM endpoint error: %s", e)
        raise HTTPException(status_code=500, detail="LLM generation failed")
