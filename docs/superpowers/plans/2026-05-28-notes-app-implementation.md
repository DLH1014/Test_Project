# 本地 Markdown 笔记 Web 应用 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个通过浏览器管理本地 .md 文件的轻量级笔记 Web 应用

**Architecture:** FastAPI 提供 REST API + Jinja2 模板渲染页面。笔记以 .md 文件形式存储在本地文件系统，通过 NotesService 模块进行统一管理。前端使用 marked.js 实现 Markdown 实时预览，纯 CSS 实现三栏布局。

**Tech Stack:** Python 3.10+, FastAPI, uvicorn, Jinja2, pytest, marked.js

---

### Task 1: 项目骨架与依赖

**Files:**
- Create: `/home/summer/桌面/Test/note-app/requirements.txt`
- Create: `/home/summer/桌面/Test/note-app/tests/conftest.py`

- [ ] **Step 1: 创建目录结构**

```bash
mkdir -p /home/summer/桌面/Test/note-app/{static/css,static/js,templates,tests}
```

- [ ] **Step 2: 创建 requirements.txt**

```text
fastapi>=0.110.0
uvicorn>=0.29.0
pytest>=8.0.0
httpx>=0.27.0
```

- [ ] **Step 3: 创建测试夹具 conftest.py**

```python
import pytest
import os
from fastapi.testclient import TestClient
from notes_service import NotesService


@pytest.fixture
def notes_dir(tmp_path):
    d = tmp_path / "notes"
    d.mkdir()
    return str(d)


@pytest.fixture
def service(notes_dir):
    """创建一个使用临时目录的 NotesService 实例"""
    return NotesService(notes_dir)


@pytest.fixture
def client(notes_dir):
    """创建一个使用临时笔记目录的测试客户端"""
    import main
    main.NOTES_DIR = notes_dir
    from main import app
    return TestClient(app)
```

---

### Task 2: NotesService 核心——笔记列表

**Files:**
- Create: `/home/summer/桌面/Test/note-app/notes_service.py`
- Create: `/home/summer/桌面/Test/note-app/tests/test_notes.py`

- [ ] **Step 1: 编写 NotesService 列表功能的测试**

```python
import pytest
from notes_service import NotesService


def test_list_notes_empty(service: NotesService):
    """空目录时返回空列表"""
    assert service.list_notes() == []


def test_list_notes_with_files(service: NotesService, notes_dir: str):
    """创建几个 .md 文件，验证列表返回正确元数据"""
    import os
    # 创建测试笔记
    for name in ["test1.md", "test2.md"]:
        path = os.path.join(notes_dir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# {name}\n\nSome content")

    notes = service.list_notes()
    assert len(notes) == 2
    names = [n["name"] for n in notes]
    assert "test1" in names
    assert "test2" in names
    # 验证元数据字段
    for n in notes:
        assert "path" in n
        assert "modified" in n
        assert "summary" in n
    # 验证摘要提取
    test1 = [n for n in notes if n["name"] == "test1"][0]
    assert test1["summary"] == "test1.md"


def test_list_notes_summary_first_line(service: NotesService, notes_dir: str):
    """摘要应取文件第一行（去除 # 符号）"""
    import os
    path = os.path.join(notes_dir, "test.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("这是第一行\n\n第二行")
    notes = service.list_notes()
    assert notes[0]["summary"] == "这是第一行"
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_notes.py::test_list_notes_empty -v
```
预期：失败，模块不存在

- [ ] **Step 3: 创建 NotesService 基础实现**

```python
import os
import re
from pathlib import Path
from typing import List, Dict
from datetime import datetime


class NotesService:
    """管理本地 .md 笔记文件的读写操作"""

    def __init__(self, notes_dir: str):
        self.notes_dir = Path(notes_dir).resolve()
        self.notes_dir.mkdir(exist_ok=True)

    def _safe_path(self, note_path: str) -> Path:
        """验证路径防止穿越，追加 .md 后缀"""
        clean = Path(note_path).as_posix().lstrip("/")
        if not clean.endswith(".md"):
            clean += ".md"
        full = (self.notes_dir / clean).resolve()
        if not str(full).startswith(str(self.notes_dir)):
            raise ValueError("Path traversal detected")
        return full

    def list_notes(self, prefix: str = "") -> List[Dict]:
        """列出所有笔记，返回元数据列表"""
        base = self.notes_dir
        if prefix:
            base = base / prefix
        if not base.exists():
            return []

        notes = []
        for f in sorted(base.rglob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
            rel = f.relative_to(self.notes_dir).as_posix()
            stat = f.stat()
            content = f.read_text(encoding="utf-8", errors="replace")
            first_line = content.strip().split("\n")[0] if content.strip() else ""
            summary = first_line.lstrip("#").strip() if first_line.startswith("#") else first_line[:60]

            notes.append({
                "path": rel,
                "name": f.stem,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "summary": summary,
            })
        return notes
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_notes.py::test_list_notes_empty tests/test_notes.py::test_list_notes_with_files tests/test_notes.py::test_list_notes_summary_first_line -v
```
预期：全部通过

- [ ] **Step 5: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/requirements.txt note-app/tests/conftest.py note-app/tests/test_notes.py note-app/notes_service.py
git -C /home/summer/桌面/Test commit -m "feat: 添加 NotesService 笔记列表功能

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```

---

### Task 3: NotesService CRUD——创建/读取/更新/删除

**Files:**
- Modify: `/home/summer/桌面/Test/note-app/tests/test_notes.py`
- Modify: `/home/summer/桌面/Test/note-app/notes_service.py`

- [ ] **Step 1: 编写 CRUD 测试**

```python
def test_create_note(service: NotesService, notes_dir: str):
    """创建笔记应生成 .md 文件并返回路径"""
    path = service.create_note("测试笔记")
    assert path.endswith(".md")
    full_path = os.path.join(notes_dir, path)
    assert os.path.exists(full_path)
    content = open(full_path, encoding="utf-8").read()
    assert "# 测试笔记" in content


def test_create_note_duplicate_name(service: NotesService, notes_dir: str):
    """同名笔记应自动追加编号"""
    p1 = service.create_note("测试")
    p2 = service.create_note("测试")
    assert p1 != p2
    # 两个文件都应存在
    assert os.path.exists(os.path.join(notes_dir, p1))
    assert os.path.exists(os.path.join(notes_dir, p2))


def test_get_note(service: NotesService):
    """获取笔记内容"""
    path = service.create_note("获取测试")
    content = service.get_note(path)
    assert "# 获取测试" in content


def test_get_note_not_found(service: NotesService):
    """不存在的笔记应抛异常"""
    with pytest.raises(FileNotFoundError):
        service.get_note("不存在的笔记.md")


def test_update_note(service: NotesService, notes_dir: str):
    """更新笔记内容"""
    path = service.create_note("更新测试")
    service.update_note(path, "新的内容")
    content = open(os.path.join(notes_dir, path), encoding="utf-8").read()
    assert content == "新的内容"


def test_delete_note(service: NotesService, notes_dir: str):
    """删除笔记"""
    path = service.create_note("删除测试")
    service.delete_note(path)
    assert not os.path.exists(os.path.join(notes_dir, path))


def test_delete_note_not_found(service: NotesService):
    """删除不存在的笔记应抛异常"""
    with pytest.raises(FileNotFoundError):
        service.delete_note("不存在.md")


def test_path_traversal_prevention(service: NotesService):
    """路径穿越应被拦截"""
    with pytest.raises(ValueError):
        service._safe_path("../../etc/passwd")
    with pytest.raises(ValueError):
        service._safe_path("../secret.md")
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_notes.py -v
```
预期：部分通过（列表测试），新增测试因未实现而失败

- [ ] **Step 3: 实现 CRUD 方法（追加到 NotesService）**

在 `notes_service.py` 的 `list_notes` 方法后追加：

```python
    def create_note(self, title: str) -> str:
        """创建新笔记，自动处理文件名冲突"""
        filename = re.sub(r'[^\w一-鿿\-]', '_', title.strip())
        if not filename:
            filename = "untitled"
        filename = filename[:50]

        p = self.notes_dir / f"{filename}.md"
        counter = 1
        while p.exists():
            p = self.notes_dir / f"{filename}_{counter}.md"
            counter += 1

        content = f"# {title}\n\n"
        p.write_text(content, encoding="utf-8")
        return p.relative_to(self.notes_dir).as_posix()

    def get_note(self, note_path: str) -> str:
        """读取笔记内容"""
        p = self._safe_path(note_path)
        if not p.exists():
            raise FileNotFoundError(f"Note not found: {note_path}")
        return p.read_text(encoding="utf-8")

    def update_note(self, note_path: str, content: str) -> None:
        """写入笔记内容"""
        p = self._safe_path(note_path)
        p.write_text(content, encoding="utf-8")

    def delete_note(self, note_path: str) -> None:
        """删除笔记文件"""
        p = self._safe_path(note_path)
        if not p.exists():
            raise FileNotFoundError(f"Note not found: {note_path}")
        p.unlink()
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_notes.py -v
```
预期：全部通过

- [ ] **Step 5: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/notes_service.py note-app/tests/test_notes.py
git -C /home/summer/桌面/Test commit -m "feat: 实现笔记 CRUD 功能

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```

---

### Task 4: NotesService 搜索功能

**Files:**
- Modify: `/home/summer/桌面/Test/note-app/tests/test_notes.py`
- Modify: `/home/summer/桌面/Test/note-app/notes_service.py`

- [ ] **Step 1: 编写搜索测试**

```python
def test_search(service: NotesService):
    """搜索应匹配笔记内容"""
    service.create_note("Python教程")
    service.create_note("Java教程")
    service.create_note("购物清单")

    results = service.search("教程")
    assert len(results) == 2
    assert all("教程" in r["summary"] for r in results)


def test_search_no_match(service: NotesService):
    """无匹配时返回空列表"""
    service.create_note("测试笔记")
    results = service.search("不存在的内容")
    assert results == []


def test_search_case_insensitive(service: NotesService):
    """搜索应忽略大小写"""
    service.create_note("API Documentation")
    results = service.search("api")
    assert len(results) == 1
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_notes.py::test_search tests/test_notes.py::test_search_no_match tests/test_notes.py::test_search_case_insensitive -v
```

- [ ] **Step 3: 实现搜索方法（追加到 NotesService）**

```python
    def search(self, query: str) -> List[Dict]:
        """全文搜索笔记内容（大小写不敏感）"""
        if not query.strip():
            return []
        results = []
        query_lower = query.lower()
        for note in self.list_notes():
            try:
                content = self.get_note(note["path"])
                if query_lower in content.lower():
                    results.append(note)
            except (FileNotFoundError, IOError):
                continue
        return results
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_notes.py -v
```
预期：全部通过

- [ ] **Step 5: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/notes_service.py note-app/tests/test_notes.py
git -C /home/summer/桌面/Test commit -m "feat: 实现笔记全文搜索功能

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```

---

### Task 5: FastAPI 应用与 API 路由

**Files:**
- Create: `/home/summer/桌面/Test/note-app/main.py`
- Create: `/home/summer/桌面/Test/note-app/tests/test_api.py`

- [ ] **Step 1: 编写 API 测试**

```python
def test_list_notes_api(client):
    resp = client.get("/api/notes")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_note_api(client):
    resp = client.post("/api/notes", json={"title": "API测试笔记"})
    assert resp.status_code == 200
    data = resp.json()
    assert "path" in data

    # 验证文件已创建
    resp = client.get("/api/notes")
    notes = resp.json()
    assert len(notes) == 1


def test_get_note_api(client):
    # 先创建
    create_resp = client.post("/api/notes", json={"title": "获取测试"})
    path = create_resp.json()["path"]

    # 再获取
    resp = client.get(f"/api/notes/{path}")
    assert resp.status_code == 200
    data = resp.json()
    assert "content" in data
    assert "# 获取测试" in data["content"]


def test_get_note_not_found_api(client):
    resp = client.get("/api/notes/不存在的笔记.md")
    assert resp.status_code == 404


def test_update_note_api(client):
    create_resp = client.post("/api/notes", json={"title": "更新测试"})
    path = create_resp.json()["path"]

    resp = client.put(f"/api/notes/{path}", json={"content": "新内容"})
    assert resp.status_code == 200

    # 验证已更新
    resp = client.get(f"/api/notes/{path}")
    assert resp.json()["content"] == "新内容"


def test_delete_note_api(client):
    create_resp = client.post("/api/notes", json={"title": "删除测试"})
    path = create_resp.json()["path"]

    resp = client.delete(f"/api/notes/{path}")
    assert resp.status_code == 200

    resp = client.get(f"/api/notes/{path}")
    assert resp.status_code == 404


def test_search_api(client):
    client.post("/api/notes", json={"title": "Python教程"})
    client.post("/api/notes", json={"title": "Java教程"})

    resp = client.get("/api/search?q=教程")
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) == 2


def test_page_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_api.py -v
```

- [ ] **Step 3: 创建 main.py**

```python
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

# 配置——测试时会覆盖此值
NOTES_DIR = os.environ.get("NOTES_DIR", str(Path(__file__).parent / "notes"))

# 初始化服务
notes_service = NotesService(NOTES_DIR)

# 静态文件
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
(static_dir / "css").mkdir(exist_ok=True)
(static_dir / "js").mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# 模板
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


class NoteCreate(BaseModel):
    title: str


class NoteUpdate(BaseModel):
    content: str


# ---- 页面路由 ----

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/edit/{path:path}", response_class=HTMLResponse)
async def edit_page(request: Request, path: str):
    return templates.TemplateResponse("editor.html", {"request": request, "path": path})


# ---- API 路由 ----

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
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/test_api.py tests/test_notes.py -v
```
预期：全部通过

- [ ] **Step 5: 安装依赖并手动验证**

```bash
cd /home/summer/桌面/Test/note-app && pip install -r requirements.txt
```

- [ ] **Step 6: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/main.py note-app/tests/test_api.py
git -C /home/summer/桌面/Test commit -m "feat: 实现 FastAPI 应用和 REST API 路由

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```

---

### Task 6: 基础模板与 CSS

**Files:**
- Create: `/home/summer/桌面/Test/note-app/templates/base.html`
- Create: `/home/summer/桌面/Test/note-app/static/css/style.css`

- [ ] **Step 1: 创建基础模板 base.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}笔记{% endblock %}</title>
    <link rel="stylesheet" href="/static/css/style.css">
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
</head>
<body>
    {% block content %}{% endblock %}
    <script src="/static/js/app.js"></script>
</body>
</html>
```

- [ ] **Step 2: 创建 CSS 样式**

完整的深色主题三栏布局 CSS，包含：

```css
/* Reset */
*, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }

:root {
  --bg-primary: #0f0f1a;
  --bg-secondary: #1a1a2e;
  --bg-tertiary: #16213e;
  --text-primary: #e0e0e0;
  --text-secondary: #888;
  --accent: #64ffda;
  --accent-dim: rgba(100, 255, 218, 0.1);
  --border: #2a2a3e;
  --danger: #ff6b6b;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans SC", sans-serif;
  background: var(--bg-primary);
  color: var(--text-primary);
  height: 100vh;
  overflow: hidden;
}

/* 三栏布局 */
.layout {
  display: grid;
  grid-template-columns: 260px 1fr 380px;
  height: 100vh;
}

/* 侧边栏 */
.sidebar {
  background: var(--bg-secondary);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.search-box {
  padding: 12px;
  border-bottom: 1px solid var(--border);
}

.search-box input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.search-box input:focus {
  border-color: var(--accent);
}

.dir-tree {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.dir-item {
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  color: var(--text-secondary);
  font-size: 14px;
  transition: all 0.15s;
}

.dir-item:hover { background: var(--accent-dim); color: var(--text-primary); }
.dir-item.active { background: var(--accent-dim); color: var(--accent); }

/* 主内容区 */
.main-content {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
}

.toolbar h1 { font-size: 18px; font-weight: 600; }

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.15s;
}

.btn-primary {
  background: var(--accent);
  color: var(--bg-primary);
}
.btn-primary:hover { opacity: 0.85; }

.btn-danger {
  background: var(--danger);
  color: white;
}
.btn-danger:hover { opacity: 0.85; }

/* 笔记列表 */
.note-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.note-item {
  padding: 14px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.15s;
  border-left: 3px solid transparent;
  margin-bottom: 4px;
}

.note-item:hover { background: var(--bg-tertiary); }
.note-item.active { background: var(--bg-tertiary); border-left-color: var(--accent); }

.note-item-title {
  font-size: 15px;
  font-weight: 500;
  margin-bottom: 4px;
}

.note-item-meta {
  font-size: 12px;
  color: var(--text-secondary);
}

.note-item-summary {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 预览区 */
.preview-pane {
  background: var(--bg-secondary);
  border-left: 1px solid var(--border);
  padding: 20px;
  overflow-y: auto;
}

.preview-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-secondary);
}

.preview-header {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 16px;
  text-transform: uppercase;
  letter-spacing: 1px;
}

/* Markdown 预览样式 */
.preview-content h1 { font-size: 24px; margin-bottom: 16px; color: var(--accent); }
.preview-content h2 { font-size: 20px; margin: 20px 0 12px; color: var(--accent); }
.preview-content h3 { font-size: 16px; margin: 16px 0 8px; }
.preview-content p { line-height: 1.7; margin-bottom: 12px; }
.preview-content code {
  background: var(--bg-primary);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
}
.preview-content pre {
  background: var(--bg-primary);
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 12px 0;
}
.preview-content ul, .preview-content ol { padding-left: 20px; margin-bottom: 12px; }
.preview-content li { margin-bottom: 4px; line-height: 1.6; }
.preview-content blockquote {
  border-left: 3px solid var(--accent);
  padding-left: 12px;
  color: var(--text-secondary);
  margin: 12px 0;
}
.preview-content a { color: var(--accent); }
.preview-content hr { border: none; border-top: 1px solid var(--border); margin: 20px 0; }

/* 编辑器页面 */
.editor-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  height: 100vh;
}

.editor-pane {
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--border);
}

.editor-toolbar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
}

.editor-toolbar .btn { padding: 6px 14px; font-size: 13px; }

.back-link {
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 13px;
  margin-left: auto;
}
.back-link:hover { color: var(--accent); }

.save-status {
  font-size: 12px;
  color: var(--text-secondary);
  margin-left: 8px;
}

.editor {
  flex: 1;
  width: 100%;
  border: none;
  outline: none;
  resize: none;
  padding: 20px;
  font-family: "JetBrains Mono", "Fira Code", "Consolas", monospace;
  font-size: 15px;
  line-height: 1.7;
  background: var(--bg-primary);
  color: var(--text-primary);
}

/* 编辑器中的预览 */
.preview-pane.editor-preview {
  border-left: none;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-secondary);
  gap: 12px;
}

.empty-state p { font-size: 14px; }
```

- [ ] **Step 3: 手动确认页面正常**

启动应用确认无报错：

```bash
cd /home/summer/桌面/Test/note-app && python -c "from main import app; print('App loaded OK')"
```

- [ ] **Step 4: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/templates/base.html note-app/static/css/style.css
git -C /home/summer/桌面/Test commit -m "feat: 添加基础模板和深色主题 CSS

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```

---

### Task 7: 笔记列表页面

**Files:**
- Create: `/home/summer/桌面/Test/note-app/templates/index.html`

- [ ] **Step 1: 创建 index.html**

```html
{% extends "base.html" %}
{% block title %}我的笔记{% endblock %}
{% block content %}
<div class="layout">
  <aside class="sidebar">
    <div class="search-box">
      <input type="text" id="search-input" placeholder="搜索笔记..." autocomplete="off">
    </div>
    <nav class="dir-tree">
      <div class="dir-item active" data-prefix="">📁 所有笔记</div>
    </nav>
  </aside>

  <main class="main-content">
    <header class="toolbar">
      <h1>我的笔记</h1>
      <button class="btn btn-primary" id="new-note-btn">+ 新建笔记</button>
    </header>
    <div id="note-list" class="note-list">
      <div class="empty-state">
        <p>还没有笔记，点击"新建笔记"开始吧</p>
      </div>
    </div>
  </main>

  <aside class="preview-pane" id="preview-pane">
    <div class="preview-placeholder">
      <p>选择一篇笔记查看内容</p>
    </div>
  </aside>
</div>
{% endblock %}
```

- [ ] **Step 2: 实现前端 JS（app.js）——笔记列表与预览**

```javascript
// app.js - 笔记应用前端逻辑

const API = {
  list: (prefix = '') => fetch(`/api/notes?prefix=${prefix}`).then(r => r.json()),
  get: (path) => fetch(`/api/notes/${encodeURIComponent(path)}`).then(r => {
    if (!r.ok) throw new Error('Not found');
    return r.json();
  }),
  create: (title) => fetch('/api/notes', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({title})
  }).then(r => r.json()),
  update: (path, content) => fetch(`/api/notes/${encodeURIComponent(path)}`, {
    method: 'PUT',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({content})
  }).then(r => r.json()),
  delete: (path) => fetch(`/api/notes/${encodeURIComponent(path)}`, {
    method: 'DELETE'
  }).then(r => r.json()),
  search: (q) => fetch(`/api/search?q=${encodeURIComponent(q)}`).then(r => r.json())
};

// 时间格式化
function timeAgo(iso) {
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return '刚刚';
  if (mins < 60) return `${mins}分钟前`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}小时前`;
  const days = Math.floor(hours / 24);
  return `${days}天前`;
}

// 渲染笔记列表
async function renderList(notes) {
  const container = document.getElementById('note-list');
  if (!notes || notes.length === 0) {
    container.innerHTML = `<div class="empty-state"><p>还没有笔记，点击"新建笔记"开始吧</p></div>`;
    return;
  }
  container.innerHTML = notes.map(n => `
    <div class="note-item" data-path="${n.path}">
      <div class="note-item-title">${n.name}</div>
      <div class="note-item-meta">${timeAgo(n.modified)}</div>
      ${n.summary ? `<div class="note-item-summary">${escapeHtml(n.summary)}</div>` : ''}
    </div>
  `).join('');

  // 点击笔记加载预览
  container.querySelectorAll('.note-item').forEach(el => {
    el.addEventListener('click', () => {
      container.querySelectorAll('.note-item').forEach(i => i.classList.remove('active'));
      el.classList.add('active');
      loadPreview(el.dataset.path);
    });
  });
}

// 加载笔记预览
async function loadPreview(path) {
  const pane = document.getElementById('preview-pane');
  try {
    const data = await API.get(path);
    pane.innerHTML = `
      <div class="preview-header">
        ${escapeHtml(data.path)}
        <a href="/edit/${encodeURIComponent(data.path)}" style="float:right;color:var(--accent);font-size:13px;text-decoration:none">编辑 →</a>
      </div>
      <div class="preview-content">${marked.parse(data.content)}</div>
    `;
  } catch (e) {
    pane.innerHTML = `<div class="preview-placeholder"><p>笔记加载失败</p></div>`;
  }
}

// 搜索
let searchTimer;
document.getElementById('search-input')?.addEventListener('input', (e) => {
  clearTimeout(searchTimer);
  const q = e.target.value.trim();
  searchTimer = setTimeout(async () => {
    if (!q) { loadNotes(); return; }
    const results = await API.search(q);
    renderList(results);
  }, 300);
});

// 新建笔记
document.getElementById('new-note-btn')?.addEventListener('click', async () => {
  const title = prompt('笔记标题：');
  if (!title || !title.trim()) return;
  const data = await API.create(title.trim());
  window.location.href = `/edit/${encodeURIComponent(data.path)}`;
});

// 加载笔记列表
async function loadNotes() {
  const notes = await API.list();
  renderList(notes);
}

// HTML 转义
function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', loadNotes);
```

- [ ] **Step 3: 启动并验证页面**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/ -v
```
预期：全部测试通过

- [ ] **Step 4: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/templates/index.html note-app/static/js/app.js
git -C /home/summer/桌面/Test commit -m "feat: 实现笔记列表页面与预览功能

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```

---

### Task 8: 编辑器页面

**Files:**
- Create: `/home/summer/桌面/Test/note-app/templates/editor.html`
- Modify: `/home/summer/桌面/Test/note-app/static/js/app.js`（追加编辑器逻辑）

- [ ] **Step 1: 创建 editor.html**

```html
{% extends "base.html" %}
{% block title %}编辑笔记{% endblock %}
{% block content %}
<div class="editor-layout">
  <div class="editor-pane">
    <div class="editor-toolbar">
      <button class="btn btn-primary" id="save-btn">保存</button>
      <button class="btn" id="preview-toggle">预览</button>
      <button class="btn btn-danger" id="delete-btn">删除</button>
      <a href="/" class="back-link">← 返回列表</a>
      <span id="save-status" class="save-status"></span>
    </div>
    <textarea id="editor" class="editor" placeholder="在此输入 Markdown 内容..."></textarea>
  </div>
  <aside class="preview-pane editor-preview" id="preview-pane">
    <div class="preview-header">预览</div>
    <div id="preview-content" class="preview-content"></div>
  </aside>
</div>
{% endblock %}
```

- [ ] **Step 2: 追加编辑器 JS 逻辑（在 app.js 末尾）**

```javascript
// ---- 编辑器页面逻辑 ----

if (document.getElementById('editor')) {
  const editor = document.getElementById('editor');
  const previewPane = document.getElementById('preview-pane');
  const previewContent = document.getElementById('preview-content');
  const saveBtn = document.getElementById('save-btn');
  const previewToggle = document.getElementById('preview-toggle');
  const saveStatus = document.getElementById('save-status');
  const path = window.location.pathname.replace('/edit/', '');

  let isDirty = false;
  let saveTimer;

  // 加载笔记内容
  async function loadNote() {
    try {
      const data = await API.get(decodeURIComponent(path));
      editor.value = data.content;
      updatePreview();
    } catch (e) {
      editor.value = '# 新笔记\n\n开始写作...';
      updatePreview();
    }
  }

  // 更新预览
  function updatePreview() {
    previewContent.innerHTML = marked.parse(editor.value);
  }

  // 保存笔记
  async function saveNote() {
    try {
      saveStatus.textContent = '保存中...';
      await API.update(decodeURIComponent(path), editor.value);
      isDirty = false;
      saveStatus.textContent = '已保存';
      setTimeout(() => { saveStatus.textContent = ''; }, 2000);
    } catch (e) {
      saveStatus.textContent = '保存失败';
    }
  }

  // 自动保存（防抖 2 秒）
  editor.addEventListener('input', () => {
    updatePreview();
    if (!isDirty) {
      isDirty = true;
      saveStatus.textContent = '未保存';
    }
    clearTimeout(saveTimer);
    saveTimer = setTimeout(saveNote, 2000);
  });

  // 手动保存
  saveBtn.addEventListener('click', saveNote);

  // 切换纯预览模式
  let previewOnly = false;
  previewToggle.addEventListener('click', () => {
    previewOnly = !previewOnly;
    if (previewOnly) {
      editor.style.display = 'none';
      previewToggle.textContent = '编辑';
      previewPane.style.width = '100%';
    } else {
      editor.style.display = '';
      previewToggle.textContent = '预览';
      previewPane.style.width = '';
    }
  });

  // 删除笔记
  document.getElementById('delete-btn')?.addEventListener('click', async () => {
    if (!confirm('确定要删除这篇笔记吗？此操作不可撤销。')) return;
    try {
      await API.delete(decodeURIComponent(path));
      window.location.href = '/';
    } catch (e) {
      saveStatus.textContent = '删除失败';
    }
  });

  // 页面离开前提示
  window.addEventListener('beforeunload', (e) => {
    if (isDirty) {
      e.preventDefault();
      e.returnValue = '';
    }
  });

  // 初始化
  loadNote();
}
```

- [ ] **Step 3: 集成测试验证**

```bash
cd /home/summer/桌面/Test/note-app && python -m pytest tests/ -v
```

预期：全部通过

- [ ] **Step 4: 手动启动验证（可选）**

```bash
cd /home/summer/桌面/Test/note-app && python -c "
from main import app
import os
print('App ready, run with: uvicorn main:app --reload')
"
```

- [ ] **Step 5: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/templates/editor.html note-app/static/js/app.js
git -C /home/summer/桌面/Test commit -m "feat: 实现笔记编辑器页面及自动保存

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```

---

### Task 9: 启动脚本与 README

**Files:**
- Create: `/home/summer/桌面/Test/note-app/run.py`
- Create: `/home/summer/桌面/Test/note-app/README.md`

- [ ] **Step 1: 创建启动脚本 run.py**

```python
import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

- [ ] **Step 2: 创建 README.md**

```markdown
# 本地笔记

基于文件的 Markdown 笔记 Web 应用。笔记以 `.md` 文件形式存储在本地，通过浏览器管理。

## 启动

```bash
cd note-app
pip install -r requirements.txt
python run.py
```

浏览器打开 http://127.0.0.1:8000

## 功能

- Markdown 笔记管理（创建/编辑/删除）
- 实时预览
- 全文搜索
- 自动保存

## 存储

所有笔记存储在 `notes/` 目录中，每个笔记是一个独立的 `.md` 文件。
```

- [ ] **Step 3: 提交**

```bash
git -C /home/summer/桌面/Test add note-app/run.py note-app/README.md
git -C /home/summer/桌面/Test commit -m "docs: 添加启动脚本和项目说明

Co-Authored-By: Claude Opus 4.7 <noreply@anthropic.com>"
```
