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
        if prefix:
            clean = Path(prefix).as_posix().lstrip("/")
            base = (self.notes_dir / clean).resolve()
            if not str(base).startswith(str(self.notes_dir)):
                raise ValueError("Path traversal detected")
        else:
            base = self.notes_dir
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
