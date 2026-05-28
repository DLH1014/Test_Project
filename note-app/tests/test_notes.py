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


def test_list_notes_summary_strips_hash(service: NotesService, notes_dir: str):
    """如果第一行以 # 开头，摘要应去除 # 前缀"""
    import os
    path = os.path.join(notes_dir, "hashed.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# My Great Note\n\nContent here")
    notes = service.list_notes()
    assert notes[0]["summary"] == "My Great Note"


def test_list_notes_prefix_traversal_prevention(service: NotesService):
    """prefix 参数应防止路径穿越"""
    with pytest.raises(ValueError):
        service.list_notes(prefix="../../etc")


def test_safe_path_valid(service: NotesService, notes_dir: str):
    """_safe_path 应返回合法路径"""
    import os
    os.makedirs(os.path.join(notes_dir, "sub"), exist_ok=True)
    p = service._safe_path("sub/note")
    assert p.name == "note.md"
    assert str(p.parent).endswith("sub")


def test_safe_path_traversal(service: NotesService):
    """_safe_path 应拒绝路径穿越"""
    with pytest.raises(ValueError):
        service._safe_path("../../etc/passwd")
    with pytest.raises(ValueError):
        service._safe_path("../secret.md")
