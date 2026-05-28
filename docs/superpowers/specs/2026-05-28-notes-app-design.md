# 本地 Markdown 笔记 Web 应用 — 设计文档

## 概述

一个轻量级的本地 Markdown 笔记 Web 应用。用户通过浏览器管理存储在本地文件系统中的 `.md` 笔记文件。基于 Python FastAPI + Jinja2 模板构建，无需数据库，笔记即文件。

## 技术栈

- **后端**: Python 3.10+, FastAPI, uvicorn
- **前端**: Jinja2 模板, HTML/CSS/JS, marked.js（Markdown 渲染）
- **存储**: 本地文件系统（.md 文件）
- **测试**: pytest, FastAPI TestClient

## 目标功能

| 功能 | 说明 |
|------|------|
| 笔记列表 | 浏览所有 .md 笔记，显示文件名、修改时间、首行摘要 |
| 创建笔记 | 新建 .md 文件，支持指定标题和子目录 |
| 编辑笔记 | 在浏览器中编辑 Markdown 内容，保存即写回文件 |
| 实时预览 | 编辑时同步渲染 Markdown 为 HTML（marked.js） |
| 全文搜索 | 按标题和内容搜索笔记 |
| 目录管理 | 基于文件系统的目录树，支持子文件夹 |
| 删除/重命名 | 基本的文件管理操作 |

## 项目结构

```
note-app/
├── main.py              # FastAPI 入口和路由
├── requirements.txt     # Python 依赖
├── notes/               # 笔记存储目录（.md 文件）
├── static/
│   ├── css/
│   │   └── style.css    # 全局样式
│   └── js/
│       └── app.js       # 前端交互逻辑
├── templates/
│   ├── base.html        # 基础布局模板
│   ├── index.html       # 笔记列表页
│   └── editor.html      # 笔记编辑/预览页
├── tests/
│   ├── test_api.py      # API 接口测试
│   ├── test_notes.py    # 笔记操作测试
│   └── conftest.py      # 测试夹具
└── README.md
```

## 界面布局

三栏布局：

- **左侧栏 (25%)**: 目录树 + 搜索框
- **中间栏 (45%)**: 笔记列表（标题 + 摘要 + 时间，按修改时间倒序）
- **右侧 (30%)**: 预览/编辑区（支持编辑模式、预览模式、分屏模式切换）

## API 设计

| 方法 | 路由 | 说明 |
|------|------|------|
| GET | `/` | 首页 — 笔记列表页（Jinja2 渲染） |
| GET | `/api/notes` | 获取所有笔记列表（含元数据） |
| POST | `/api/notes` | 创建新笔记 |
| GET | `/api/notes/{path}` | 获取单篇笔记内容 |
| PUT | `/api/notes/{path}` | 更新笔记内容 |
| DELETE | `/api/notes/{path}` | 删除笔记 |
| GET | `/api/search?q=xxx` | 全文搜索笔记 |

## 数据流

### 读取笔记
浏览器 → GET /api/notes → FastAPI 扫描 `notes/` 目录 → 读取 .md 文件元数据 → 返回 JSON → 浏览器渲染列表

### 编辑笔记
用户在编辑区写入 Markdown 内容 → 点击保存/自动保存（2 秒防抖）→ PUT /api/notes/{path} → FastAPI 写入 .md 文件 → 返回成功

### Markdown 预览
预览模式通过 marked.js 在浏览器端完成渲染，不消耗服务器资源。

## 错误处理

| 场景 | 处理方式 |
|------|----------|
| 笔记文件不存在 | 返回 404，页面提示"笔记不存在" |
| 文件名冲突 | 创建时检测重复，自动追加编号 |
| 非法文件名 | 过滤 `\/:*?"<>|` 字符，前后端双重校验 |
| 保存失败 | 捕获 IO 异常，返回 500，前端 toast 提示 |
| 空内容保存 | 允许保存空文件，但创建时要求标题非空 |
| 大文件 | 超过 1MB 提示可能变慢 |
| 目录不存在 | 启动时自动创建 `notes/` 目录 |

## 安全

- **路径穿越防护**: `{path}` 参数校验，拦截 `../`
- **XSS 防护**: Markdown 渲染时转义 HTML 标签
- **文件类型限制**: 只允许操作 `.md` 文件

## 测试策略

- **单元测试**: 文件操作工具函数、路径校验
- **API 测试**: FastAPI TestClient 测试所有接口
- **集成测试**: 临时目录中验证完整 CRUD 流程

## 非目标（明确不做）

- 无用户认证/登录系统
- 无多人协作
- 无云端同步
- 无富文本编辑器（仅 Markdown）
