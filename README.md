# Django Task Management

A full-stack task manager with a **Django REST Framework** API and a **React (Vite)** frontend.
Each user signs up, logs in with a session cookie, and manages only their own tasks.

I built it to practise the setup I later used in production: DRF viewsets, per-user data
access, session authentication with CSRF protection across two origins, and a React client
that talks to the API.

## Features

- **Sign up / log in** with Django session authentication (cookie-based, CSRF-protected)
- **Task CRUD**: create, edit, delete
- **Status workflow**: To Do → In Progress → Done, plus due dates
- **Archive / unarchive** tasks instead of deleting them
- **Per-user ownership**: the API only ever returns the logged-in user's tasks, and new tasks are assigned to that user on the server
- Confirmation modals for destructive actions

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, Django 5, Django REST Framework, django-cors-headers |
| Frontend | React 19, React Router 7, Vite |
| Database | SQLite (development) |
| Auth | Django sessions + CSRF tokens, `credentials: "include"` from the React client |

## How it works

```
React (Vite, :5173)  ──fetch + session cookie + X-CSRFToken──▶  Django / DRF (:8000)
                                                                   │
                                                     TaskViewSet (IsAuthenticated)
                                                     queryset = Task.objects.filter(owner=request.user)
                                                                   │
                                                                SQLite
```

**Ownership is enforced on the server, not in the UI.** `TaskViewSet.get_queryset()` filters by
`request.user`, and `perform_create()` sets `owner` from the session, so a user can't read or
change someone else's task by editing the request.

## API

All endpoints except sign-up and login require an authenticated session.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/signup/` | Create an account |
| POST | `/api/login/` | Log in (sets the session cookie) |
| GET | `/api/me/` | Current user |
| GET | `/api/tasks/` | List your tasks (newest first) |
| POST | `/api/tasks/` | Create a task |
| GET / PUT / PATCH / DELETE | `/api/tasks/<id>/` | Read, update or delete one of your tasks |

Task fields: `title`, `description`, `status` (`todo` · `in_progress` · `done`), `due_date`, `is_archived`.

## Run it locally

**Backend**

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # optional: set DJANGO_SECRET_KEY etc. in your shell
python manage.py migrate
python manage.py runserver         # http://127.0.0.1:8000
```

**Frontend**

```bash
cd task-frontend
npm install
npm run dev                        # http://localhost:5173
```

## Tests

```bash
python manage.py test
```

The tests check the security rules, not just the happy path: logged-out users are refused,
a user only sees their own tasks, and reading, editing or deleting another user's task
returns 404 and leaves it unchanged. They also cover sign-up and login.

## Project structure

```
config/              Django settings and root URLs
taskmanagement/      Task model, serializers, DRF viewset, auth views
task-frontend/       React app (pages, modals, API client)
```

## What I'd add next

- PostgreSQL instead of SQLite
- CI that runs the tests on every push
- Filtering and search on the task list
- Docker Compose for one-command setup
