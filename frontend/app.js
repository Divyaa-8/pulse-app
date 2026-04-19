const API = 'http://127.0.0.1:8000/api';

const Auth = {
  getToken: () => localStorage.getItem('token'),
  getUser:  () => JSON.parse(localStorage.getItem('user') || 'null'),
  save(token, user) { localStorage.setItem('token', token); localStorage.setItem('user', JSON.stringify(user)); },
  clear() { localStorage.removeItem('token'); localStorage.removeItem('user'); },
  isLoggedIn: () => !!localStorage.getItem('token'),
};

async function api(path, { method = 'GET', body, form } = {}) {
  const headers = {};
  if (Auth.getToken()) headers['Authorization'] = `Token ${Auth.getToken()}`;
  let bodyData;
  if (form) { bodyData = form; }
  else if (body) { headers['Content-Type'] = 'application/json'; bodyData = JSON.stringify(body); }
  const res = await fetch(`${API}${path}`, { method, headers, body: bodyData });
  if (res.status === 204) return {};
  const data = await res.json();
  if (!res.ok) throw data;
  return data;
}

function toast(msg, duration = 3000) {
  let el = document.getElementById('toast');
  if (!el) { el = document.createElement('div'); el.id = 'toast'; el.className = 'toast'; document.body.appendChild(el); }
  el.textContent = msg; el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), duration);
}

function timeAgo(dateStr) {
  const diff = (Date.now() - new Date(dateStr)) / 1000;
  if (diff < 60) return 'just now';
  if (diff < 3600) return `${Math.floor(diff/60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff/3600)}h ago`;
  return `${Math.floor(diff/86400)}d ago`;
}

function escHtml(str) {
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/\n/g,'<br>');
}

const AV_COLORS = ['#7c6dfa','#f472b6','#2dd4bf','#fbbf24','#6052e0','#e879f9'];
function avColor(username) { return AV_COLORS[username.charCodeAt(0) % AV_COLORS.length]; }

function avatarHTML(user, size = 'av-md') {
  const initial = (user.username || '?').charAt(0).toUpperCase();
  if (user.avatar) {
    return `<img class="av ${size}" src="http://127.0.0.1:8000${user.avatar}" alt="${user.username}" style="object-fit:cover">`;
  }
  return `<div class="av ${size}" style="background:${avColor(user.username)}">${initial}</div>`;
}

function renderNavbar() {
  const nav = document.getElementById('navbar');
  if (!nav) return;
  const user = Auth.getUser();
  const currentPage = location.pathname.split('/').pop() || 'index.html';

  nav.innerHTML = `
    <div class="navbar-inner">
      <a href="index.html" class="brand">
        <div class="brand-icon">✦</div>
        Pulse
      </a>
      <div class="search-wrap">
        <svg class="search-icon" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
        <input type="text" id="nav-search" placeholder="Search people…" autocomplete="off">
      </div>
      <div class="nav-links">
        ${user ? `
          <a href="messages.html" class="btn btn-ghost btn-sm">
            <svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
            DMs
          </a>
          <a href="profile.html?u=${user.username}" style="display:flex;align-items:center;gap:8px;padding:5px 12px;border-radius:99px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1)">
            ${avatarHTML(user, 'av-sm')}
            <span style="font-size:.86rem;font-weight:600">${user.username}</span>
          </a>
          <button class="btn btn-ghost btn-sm" onclick="logout()">
            <svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
          </button>
        ` : `
          <a href="login.html" class="btn btn-outline btn-sm">Log in</a>
          <a href="register.html" class="btn btn-primary btn-sm">Sign up</a>
        `}
      </div>
    </div>
  `;

  let searchTimeout;
  const searchInput = document.getElementById('nav-search');
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      clearTimeout(searchTimeout);
      searchTimeout = setTimeout(() => {
        const q = searchInput.value.trim();
        if (q.length > 0) window.location.href = `search.html?q=${encodeURIComponent(q)}`;
      }, 600);
    });
  }
}

async function logout() {
  try { await api('/users/logout/', { method: 'POST' }); } catch {}
  Auth.clear(); window.location.href = 'login.html';
}

function renderPost(post) {
  const me = Auth.getUser();
  const isOwn = me && me.username === post.author.username;

  const commentsHTML = (post.comments || []).slice(0, 3).map(c => `
    <div class="comment-item">
      ${avatarHTML(c.author, 'av-sm')}
      <div class="comment-bubble">
        <div class="comment-author"><a href="profile.html?u=${c.author.username}">${c.author.username}</a></div>
        <div class="comment-body">${escHtml(c.body)}</div>
        <div class="comment-time">${timeAgo(c.created_at)}</div>
      </div>
    </div>
  `).join('');

  return `
    <div class="post-card" data-id="${post.id}">
      <div class="post-header">
        <a href="profile.html?u=${post.author.username}">${avatarHTML(post.author, 'av-md')}</a>
        <div>
          <a href="profile.html?u=${post.author.username}" class="uname">${post.author.username}</a>
          <div class="umeta">${timeAgo(post.created_at)}</div>
        </div>
        ${isOwn ? `
          <div class="post-header-right dropdown">
            <button class="btn btn-ghost btn-sm" onclick="toggleMenu(${post.id})" style="padding:6px 10px;font-size:1.1rem">···</button>
            <div class="dropdown-menu" id="dropdown-${post.id}">
              <div class="dropdown-item danger" onclick="deletePost(${post.id})">Delete post</div>
            </div>
          </div>
        ` : ''}
      </div>

      <div class="post-content">${escHtml(post.content)}</div>
      ${post.image ? `<img class="post-image" src="http://127.0.0.1:8000${post.image}" alt="">` : ''}

      <div class="post-actions">
        <button class="action-btn ${post.is_liked ? 'liked' : ''}" onclick="toggleLike(${post.id}, this)">
          <svg viewBox="0 0 24 24" fill="${post.is_liked ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
          <span class="like-count">${post.likes_count}</span>
        </button>
        <button class="action-btn" onclick="toggleComments(${post.id})">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
          ${post.comments_count}
        </button>
        ${me && me.username !== post.author.username ? `
          <button class="action-btn" onclick="openDM('${post.author.username}')">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
            DM
          </button>
        ` : ''}
      </div>

      <div class="post-time">${new Date(post.created_at).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})}</div>

      <div class="comments-wrap hidden" id="comments-${post.id}">
        <div id="comment-list-${post.id}">${commentsHTML}</div>
        ${Auth.isLoggedIn() ? `
          <div class="comment-input-row">
            ${avatarHTML(me, 'av-sm')}
            <input type="text" placeholder="Add a comment…" id="cinput-${post.id}" onkeydown="if(event.key==='Enter')submitComment(${post.id})">
            <button class="btn btn-primary btn-sm" onclick="submitComment(${post.id})">Post</button>
          </div>
        ` : `<p style="font-size:.84rem;color:var(--text3);margin-top:8px"><a href="login.html" style="color:var(--accent2)">Log in</a> to comment</p>`}
      </div>
    </div>
  `;
}

async function toggleLike(postId, btn) {
  if (!Auth.isLoggedIn()) { window.location.href = 'login.html'; return; }
  const liked = btn.classList.contains('liked');
  try {
    await api(`/posts/${postId}/like/`, { method: liked ? 'DELETE' : 'POST' });
    btn.classList.toggle('liked', !liked);
    btn.querySelector('svg').setAttribute('fill', liked ? 'none' : 'currentColor');
    const post = await api(`/posts/${postId}/`);
    btn.querySelector('.like-count').textContent = post.likes_count;
  } catch(e) { toast('Could not update like'); }
}

async function submitComment(postId) {
  const input = document.getElementById(`cinput-${postId}`);
  const body = input.value.trim();
  if (!body) return;
  try {
    const comment = await api(`/posts/${postId}/comments/`, { method: 'POST', body: { body } });
    const me = Auth.getUser();
    document.getElementById(`comment-list-${postId}`).insertAdjacentHTML('beforeend', `
      <div class="comment-item">
        ${avatarHTML(me, 'av-sm')}
        <div class="comment-bubble">
          <div class="comment-author">${me.username}</div>
          <div class="comment-body">${escHtml(comment.body)}</div>
          <div class="comment-time">just now</div>
        </div>
      </div>
    `);
    input.value = '';
  } catch(e) { toast('Could not post comment'); }
}

function toggleComments(postId) {
  document.getElementById(`comments-${postId}`).classList.toggle('hidden');
}

async function deletePost(postId) {
  if (!confirm('Delete this post?')) return;
  try {
    await api(`/posts/${postId}/`, { method: 'DELETE' });
    document.querySelector(`.post-card[data-id="${postId}"]`).remove();
    toast('Post deleted');
  } catch(e) { toast('Could not delete'); }
}

function toggleMenu(postId) {
  const dd = document.getElementById(`dropdown-${postId}`);
  dd.classList.toggle('open');
  setTimeout(() => document.addEventListener('click', () => dd.classList.remove('open'), { once: true }), 0);
}

function openDM(username) {
  window.location.href = `messages.html?u=${username}`;
}

document.addEventListener('DOMContentLoaded', renderNavbar);
