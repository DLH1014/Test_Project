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
