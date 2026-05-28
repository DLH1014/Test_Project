import pytest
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
    """创建一个使用临时笔记目录的测试客户端（通过重新导入使用新的 NOTES_DIR）"""
    import importlib
    import main
    main.NOTES_DIR = notes_dir
    importlib.reload(main)
    return TestClient(main.app)
