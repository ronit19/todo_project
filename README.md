# To-Do List Project (FastAPI) — sqlite3

## Overview
This project implements a To-Do list web application using **FastAPI**, **sqlite3**, and **Jinja2** templates. It provides RESTful JSON APIs for CRUD operations and web templates to interact with them.

## Features
- Create, retrieve, update, and delete tasks via JSON API endpoints using raw SQL queries.
- Web UI (templates) to view tasks and add new tasks that call the endpoints via server-side form handling.
- SQLite database (file: `todo.db`).
- Basic logging and HTTP exception handling.
- Tests using `pytest` and FastAPI TestClient.

## Project structure
```
todo_project_rawsql/
├─ app/
│  ├─ main.py
│  ├─ db.py
│  ├─ schemas.py
│  └─ templates/
│     ├─ index.html
│     ├─ add.html
│     └─ error.html
├─ tests/
│  └─ test_api.py
├─ requirements.txt
└─ README.md
```

## Setup (local)
1. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```
   The app will be available at http://127.0.0.1:8000

4. Open the web UI:
   - Home (tasks list): `http://127.0.0.1:8000/` (redirects to `/tasks`)
   - Add Task page: `http://127.0.0.1:8000/add`

## API Endpoints
- `GET /api/tasks` — list all tasks
- `POST /api/tasks` — create a task (JSON body)
- `GET /api/tasks/{id}` — get a single task
- `PUT /api/tasks/{id}` — update a task (JSON body)
- `DELETE /api/tasks/{id}` — delete a task

Example create task request:
```json
POST /api/tasks
{
  "title": "Buy milk",
  "description": "2 liters",
  "due_date": "2025-09-20",
  "status": "pending"
}
```

## Tests
Run tests with:
```bash
pytest -q
```

## Notes / Considerations
- This project is intentionally simple for assessment. For production consider:
  - Alembic for migrations.
  - Async DB driver or SQLModel for full async support.
  - Authentication (e.g., OAuth2) for protected APIs.
  - Front-end framework for richer UX.
