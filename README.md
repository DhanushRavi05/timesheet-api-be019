# Timesheet API (`BE-019`)

RESTful backend service for logging daily employee work hours, querying filtered timesheet records, and generating weekly project-wise hour summaries. Built with **FastAPI**, **SQLAlchemy**, and **Pydantic v2** using synthetic business data.

## Tech Stack
- **Language:** Python 3.11+
- **Framework:** FastAPI + Uvicorn
- **ORM & Storage:** SQLAlchemy 2.0 + SQLite (PostgreSQL-ready via `DATABASE_URL`)
- **Validation & Testing:** Pydantic v2, Pytest, HTTPX

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check returning service and task status |
| `POST` | `/api/v1/timesheets` | Log a new timesheet entry (`0.25` hr increments, max `24.0` hrs/day, idempotent) |
| `GET` | `/api/v1/timesheets` | List entries filtered by `employee_id`, `project_code`, `start_date`, `end_date` |
| `GET` | `/api/v1/timesheets/weekly-summary` | Aggregate total hours and per-project breakdown across a 7-day window |
| `DELETE` | `/api/v1/timesheets/{entry_id}` | Delete a specific timesheet record by ID |

## Setup & Local Execution

```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
uvicorn app.main:app --reload
```

Interactive OpenAPI documentation is served at `/docs`.
