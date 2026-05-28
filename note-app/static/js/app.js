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
