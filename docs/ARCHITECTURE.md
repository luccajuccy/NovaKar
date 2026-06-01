# Architecture

NovaKar is a Flask-based internal management system for a vehicle dealership. It keeps operational workflows simple while separating authentication, vehicles, processes, administration, search, persistence, and presentation.

## Components

- `app.py`: application setup, blueprint registration, dashboard, error pages, and database bootstrap.
- `auth.py`: login, logout, session handling, and authentication logging.
- `vehicles.py`: vehicle listing, creation, editing, history, and observations.
- `processes.py`: purchase, sale, inspection, and maintenance workflows.
- `admin.py`: administrator-only user management and activity logs.
- `search.py`: document search, upload, preview, raw file serving, and download.
- `models.py`: SQLAlchemy models for users, vehicles, processes, observations, and activity logs.
- `templates/`: Jinja2 HTML views.
- `static/`: CSS and frontend assets.

## Request Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Flask
    participant Login as Flask-Login
    participant DB as SQLite
    participant Files as Upload/Desktop Files

    User->>Browser: Open NovaKar
    Browser->>Flask: GET /login
    Flask-->>Browser: Login page
    User->>Browser: Submit credentials
    Browser->>Flask: POST /login
    Flask->>DB: Load user and verify hash
    Flask->>Login: Create session
    Flask->>DB: Write activity log
    Browser->>Flask: Open dashboard / workflows
    Flask->>DB: Query vehicles, processes, logs
    Flask->>Files: Search or serve allowed files
    Flask-->>Browser: Rendered Jinja2 page
```

## Persistence

The default database is SQLite at `data/novakar.db`. The path is intentionally ignored by Git. `DATABASE_URL` can be used to point the system at another SQLAlchemy-supported database.

## Access Control

- Authenticated users can access operational vehicle and process features.
- Only users with `role='admin'` can access user administration and full activity logs.
- Passwords are stored as hashes using Werkzeug.

## Deployment Model

The project is local-first. For a company environment, recommended hardening includes:

1. Run behind Gunicorn or uWSGI.
2. Use a reverse proxy with TLS.
3. Set `SECRET_KEY` through a secure environment.
4. Use PostgreSQL if multiple users or larger datasets are expected.
5. Restrict document search paths.
6. Add backup and retention policy for the database and uploaded files.
