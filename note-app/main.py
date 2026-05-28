import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from pydantic import BaseModel
from notes_service import NotesService

app = FastAPI(title="本地笔记")

# Configuration — can be overridden (e.g., in tests)
NOTES_DIR = os.environ.get("NOTES_DIR", str(Path(__file__).parent / "notes"))

# Service
notes_service = NotesService(NOTES_DIR)

# Static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
(static_dir / "css").mkdir(exist_ok=True)
(static_dir / "js").mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Templates
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


class NoteCreate(BaseModel):
    title: str


class NoteUpdate(BaseModel):
    content: str


# ---- Page routes ----

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/edit/{path:path}", response_class=HTMLResponse)
async def edit_page(request: Request, path: str):
    return templates.TemplateResponse("editor.html", {"request": request, "path": path})


# ---- API routes ----

@app.get("/api/notes")
async def list_notes(prefix: str = ""):
    return notes_service.list_notes(prefix)


@app.post("/api/notes")
async def create_note(data: NoteCreate):
    path = notes_service.create_note(data.title)
    return {"path": path}


@app.get("/api/notes/{path:path}")
async def get_note(path: str):
    try:
        content = notes_service.get_note(path)
        return {"path": path, "content": content}
    except FileNotFoundError:
        raise HTTPException(404, "Note not found")


@app.put("/api/notes/{path:path}")
async def update_note(path: str, data: NoteUpdate):
    try:
        notes_service.update_note(path, data.content)
        return {"status": "ok"}
    except FileNotFoundError:
        raise HTTPException(404, "Note not found")


@app.delete("/api/notes/{path:path}")
async def delete_note(path: str):
    try:
        notes_service.delete_note(path)
        return {"status": "ok"}
    except FileNotFoundError:
        raise HTTPException(404, "Note not found")


@app.get("/api/search")
async def search(q: str = ""):
    return notes_service.search(q)
