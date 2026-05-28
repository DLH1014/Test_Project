import pytest
from notes_service import NotesService


def test_list_notes_empty(service: NotesService):
    """空目录时返回空列表"""
    assert service.list_notes() == []


def test_list_notes_with_files(service: NotesService, notes_dir: str):
    """创建几个 .md 文件，验证列表返回正确元数据"""
    import os
    for name in ["test1.md", "test2.md"]:
        path = os.path.join(notes_dir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# {name}\n\nSome content")

    notes = service.list_notes()
    assert len(notes) == 2
    names = [n["name"] for n in notes]
    assert "test1" in names
    assert "test2" in names
    for n in notes:
        assert "path" in n
        assert "modified" in n
        assert "summary" in n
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
