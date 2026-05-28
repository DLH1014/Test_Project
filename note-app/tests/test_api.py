def test_list_notes_api(client):
    resp = client.get("/api/notes")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_note_api(client):
    resp = client.post("/api/notes", json={"title": "API测试笔记"})
    assert resp.status_code == 200
    data = resp.json()
    assert "path" in data

    # Verify file was created
    resp = client.get("/api/notes")
    notes = resp.json()
    assert len(notes) == 1


def test_get_note_api(client):
    # Create first
    create_resp = client.post("/api/notes", json={"title": "获取测试"})
    path = create_resp.json()["path"]

    # Then get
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

    # Verify updated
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
