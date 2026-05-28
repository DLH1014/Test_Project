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

  container.querySelectorAll('.note-item').forEach(el => {
    el.addEventListener('click', () => {
      container.querySelectorAll('.note-item').forEach(i => i.classList.remove('active'));
      el.classList.add('active');
      loadPreview(el.dataset.path);
    });
  });
}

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

document.getElementById('new-note-btn')?.addEventListener('click', async () => {
  const title = prompt('笔记标题：');
  if (!title || !title.trim()) return;
  const data = await API.create(title.trim());
  window.location.href = `/edit/${encodeURIComponent(data.path)}`;
});

async function loadNotes() {
  const notes = await API.list();
  renderList(notes);
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

document.addEventListener('DOMContentLoaded', loadNotes);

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

  function updatePreview() {
    previewContent.innerHTML = marked.parse(editor.value);
  }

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

  editor.addEventListener('input', () => {
    updatePreview();
    if (!isDirty) {
      isDirty = true;
      saveStatus.textContent = '未保存';
    }
    clearTimeout(saveTimer);
    saveTimer = setTimeout(saveNote, 2000);
  });

  saveBtn.addEventListener('click', saveNote);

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

  document.getElementById('delete-btn')?.addEventListener('click', async () => {
    if (!confirm('确定要删除这篇笔记吗？此操作不可撤销。')) return;
    try {
      await API.delete(decodeURIComponent(path));
      window.location.href = '/';
    } catch (e) {
      saveStatus.textContent = '删除失败';
    }
  });

  window.addEventListener('beforeunload', (e) => {
    if (isDirty) {
      e.preventDefault();
      e.returnValue = '';
    }
  });

  loadNote();
}
