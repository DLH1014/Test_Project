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
def client(notes_dir, monkeypatch):
    """创建一个使用临时笔记目录的测试客户端（通过环境变量注入）"""
    import sys
    monkeypatch.setenv("NOTES_DIR", notes_dir)
    # 清除缓存的 main 模块，强制重新导入读取新环境变量
    if "main" in sys.modules:
        del sys.modules["main"]
    import main
    return TestClient(main.app)
