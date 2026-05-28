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


def test_create_note(service: NotesService, notes_dir: str):
    """创建笔记应生成 .md 文件并返回路径"""
    import os
    path = service.create_note("测试笔记")
    assert path.endswith(".md")
    full_path = os.path.join(notes_dir, path)
    assert os.path.exists(full_path)
    content = open(full_path, encoding="utf-8").read()
    assert "# 测试笔记" in content


def test_create_note_duplicate_name(service: NotesService, notes_dir: str):
    """同名笔记应自动追加编号"""
    import os
    p1 = service.create_note("测试")
    p2 = service.create_note("测试")
    assert p1 != p2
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
    import os
    path = service.create_note("更新测试")
    service.update_note(path, "新的内容")
    content = open(os.path.join(notes_dir, path), encoding="utf-8").read()
    assert content == "新的内容"


def test_update_note_not_found(service: NotesService):
    """更新不存在的笔记应抛异常"""
    with pytest.raises(FileNotFoundError):
        service.update_note("不存在的笔记.md", "内容")


def test_delete_note(service: NotesService, notes_dir: str):
    """删除笔记"""
    import os
    path = service.create_note("删除测试")
    service.delete_note(path)
    assert not os.path.exists(os.path.join(notes_dir, path))


def test_delete_note_not_found(service: NotesService):
    """删除不存在的笔记应抛异常"""
    with pytest.raises(FileNotFoundError):
        service.delete_note("不存在.md")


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
