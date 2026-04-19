# 📣 SocialApp — Mini Social Media Platform

A full-stack social media app built with **Django REST Framework** + **Vanilla JS**.

---

## 🗂 Project Structure

```
socialmedia/
├── backend/
│   ├── core/              ← Django settings & main URLs
│   │   ├── settings.py
│   │   └── urls.py
│   ├── users/             ← User auth, profiles, follow system
│   │   ├── models.py      (User, Follow)
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── posts/             ← Posts, comments, likes
│   │   ├── models.py      (Post, Comment, Like)
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── manage.py
│   └── requirements.txt
│
└── frontend/
    ├── index.html         ← Main feed
    ├── login.html         ← Login page
    ├── register.html      ← Registration page
    ├── profile.html       ← User profile (view & edit)
    ├── search.html        ← User search results
    ├── style.css          ← All styles
    └── app.js             ← Shared JS (API calls, auth, helpers)
```

---

## 🚀 Setup & Run

### Step 1 — Backend (run once)

```bash
# From the socialmedia/ folder:
chmod +x setup.sh
./setup.sh
```

This will:
- Create a Python virtual environment
- Install Django, DRF, and corsheaders
- Run database migrations (creates `db.sqlite3`)
- Ask you to create an admin account

### Step 2 — Start the server

```bash
cd backend
source venv/bin/activate       # On Windows: venv\Scripts\activate
python manage.py runserver
```

Server runs at: **http://127.0.0.1:8000**

### Step 3 — Open the frontend

Just open `frontend/index.html` in your browser.
(No build step needed — pure HTML/CSS/JS!)

---

## ✨ Features

| Feature | Details |
|---|---|
| **Register / Login** | Token-based auth (DRF AuthToken) |
| **User Profiles** | Avatar, bio, website, follower counts |
| **Edit Profile** | Update bio, photo, name |
| **Posts** | Create with optional image, delete your own |
| **Comments** | Add/view per post |
| **Likes** | Toggle like/unlike |
| **Follow System** | Follow/unfollow users |
| **Feed** | All posts OR posts from followed users |
| **Search** | Find users by username |
| **Admin Panel** | Django admin at `/admin` |

---

## 📡 API Reference

### Users

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/users/register/` | No | Create account |
| POST | `/api/users/login/` | No | Get token |
| POST | `/api/users/logout/` | Yes | Invalidate token |
| GET  | `/api/users/me/` | Yes | Get my profile |
| GET  | `/api/users/profile/<username>/` | No | View any profile |
| PATCH| `/api/users/profile/<username>/` | Yes | Edit own profile |
| POST | `/api/users/<username>/follow/` | Yes | Follow user |
| DELETE| `/api/users/<username>/follow/` | Yes | Unfollow user |
| GET  | `/api/users/?search=<q>` | No | Search users |

### Posts

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET  | `/api/posts/` | No | All posts |
| GET  | `/api/posts/?author=<username>` | No | Posts by user |
| GET  | `/api/posts/?feed=true` | Yes | Posts from followed |
| POST | `/api/posts/create/` | Yes | Create post |
| GET  | `/api/posts/<id>/` | No | Single post |
| PATCH| `/api/posts/<id>/` | Yes | Edit post |
| DELETE| `/api/posts/<id>/` | Yes | Delete post |
| POST | `/api/posts/<id>/like/` | Yes | Like |
| DELETE| `/api/posts/<id>/like/` | Yes | Unlike |
| GET  | `/api/posts/<id>/comments/` | No | List comments |
| POST | `/api/posts/<id>/comments/` | Yes | Add comment |
| DELETE| `/api/posts/comments/<id>/` | Yes | Delete comment |

---

## 🔐 Authentication

The API uses **Token Authentication**. After login/register, you receive a token. Send it with every authenticated request:

```
Authorization: Token abc123yourtokenhere
```

---

## 🗄 Database Models

```
User         — id, username, email, bio, avatar, website
Follow       — follower → followee (unique pair)
Post         — author, content, image, created_at
Comment      — post, author, body, created_at
Like         — post, user (unique pair)
```

---

## 🛠 Tech Stack

- **Backend**: Python 3, Django 4, Django REST Framework
- **Database**: SQLite (built-in, zero config)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (no React/Vue needed!)
- **Auth**: DRF Token Authentication

---

## 🔧 Common Issues

**CORS error in browser?**
→ Make sure the backend server is running on port 8000.

**Images not loading?**
→ Django serves media files automatically in debug mode.

**"Table not found" error?**
→ Run `python manage.py migrate` again.

**Can't log in?**
→ Make sure you registered first at `register.html`.

---

## 🌱 Next Steps (to grow this project)

1. **Deploy** — Put the backend on Railway/Render, frontend on Netlify
2. **Notifications** — Use Django signals + WebSockets (Django Channels)
3. **Stories** — 24h expiring posts
4. **Pagination** — Load posts in batches (DRF's PageNumberPagination)
5. **Direct Messages** — Add a Message model
6. **Switch to PostgreSQL** — Change `DATABASES` in settings.py
