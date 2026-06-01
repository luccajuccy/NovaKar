# NovaKar

NovaKar is a local web system for dealership operations, built with Flask, Flask-Login, Flask-SQLAlchemy, SQLite, HTML templates, and CSS. It centralizes vehicle inventory, purchase and sale processes, inspections, maintenance workflows, document search, uploads, users, and audit logs.

The project is designed for controlled local-network use and for presentation as a maintainable internal operations platform.

## Screenshots

### Login

[Insira o print aqui]

### Dashboard

[Insira o print aqui]

### Vehicle Management

[Insira o print aqui]

### Process Management

[Insira o print aqui]

### Document Search

[Insira o print aqui]

### Administration

[Insira o print aqui]

## Main Features

- Secure login with password hashes through Werkzeug and Flask-Login.
- Role-based access with administrator-only screens.
- Vehicle CRUD with plate, model, year, engine, chassis, Renavam, status, ownership, and flow details.
- Vehicle history page prepared for A4-style printing.
- Observations linked to each vehicle with timestamp and user.
- Process management for purchase, sale, inspection, and maintenance.
- Automatic vehicle status updates from process status changes.
- Activity logs for authentication, vehicle changes, process changes, user management, and uploads.
- Document search over a controlled upload directory and local desktop directory.
- Upload support for PDFs, text files, Markdown, images, documents, and spreadsheets.
- SQLite persistence for local deployments.

## Architecture Flow

```mermaid
flowchart TD
    User["Operator / Admin"] --> UI["Flask + Jinja2 UI"]
    UI --> Auth["Authentication and Sessions"]
    UI --> Vehicles["Vehicle Management"]
    UI --> Processes["Process Management"]
    UI --> Search["Document Search and Upload"]
    UI --> Admin["Admin Panel"]

    Auth --> DB["SQLite via SQLAlchemy"]
    Vehicles --> DB
    Processes --> DB
    Admin --> DB
    Search --> Uploads["Local Upload Storage"]

    Vehicles --> Logs["Activity Logs"]
    Processes --> Logs
    Auth --> Logs
    Admin --> Logs
    Search --> Logs
    Logs --> DB
```

## Data Model

```mermaid
erDiagram
    USER ||--o{ OBSERVATION : writes
    USER ||--o{ ACTIVITY_LOG : generates
    VEHICLE ||--o{ OBSERVATION : has
    VEHICLE ||--o{ PROCESS : has

    USER {
        int id
        string username
        string password_hash
        string role
        boolean active
    }

    VEHICLE {
        int id
        string placa
        string fabricante
        string modelo
        string status
        string chassi
        string renavam
    }

    PROCESS {
        int id
        int vehicle_id
        string tipo
        string status
        string responsavel
    }

    OBSERVATION {
        int id
        int vehicle_id
        int user_id
        text texto
    }

    ACTIVITY_LOG {
        int id
        int user_id
        string action
        text details
        string ip_address
    }
```

## Quick Start on Arch Linux

```bash
git clone git@github.com:luccajuccy/NovaKar.git
cd NovaKar
chmod +x start.sh
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export NOVAKAR_ADMIN_PASSWORD="change-this-before-first-run"
./start.sh
```

Open `http://127.0.0.1:5000`.

## Manual Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export NOVAKAR_ADMIN_PASSWORD="change-this-before-first-run"
python app.py
```

## Environment Variables

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Flask session signing key | development fallback |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///data/novakar.db` |
| `NOVAKAR_ADMIN_USERNAME` | Bootstrap admin username | `admin` |
| `NOVAKAR_ADMIN_PASSWORD` | Bootstrap admin password | unset |
| `NOVAKAR_HOST` | Server host | `127.0.0.1` |
| `NOVAKAR_PORT` | Server port | `5000` |
| `NOVAKAR_DEBUG` | Enables debug mode when `1` | `0` |

The application only creates the first admin user when `NOVAKAR_ADMIN_PASSWORD` is set and the configured admin username does not exist.

## Security Notes

- Do not commit `.env`, SQLite databases, uploads, local logs, virtual environments, or production secrets.
- `novakar.db` from local development is ignored and should not be uploaded.
- Change the bootstrap admin password immediately after initial access.
- Keep the service bound to `127.0.0.1` for local-only use, or place it behind a proper reverse proxy and authentication boundary for shared deployments.
- The document search feature can inspect local desktop files for authenticated users. Review this behavior before deploying in a company network.

## Documentation

- `docs/ARCHITECTURE.md`: system architecture and component responsibilities.
- `docs/OPERATIONS.md`: setup, execution, and maintenance.
- `docs/SECURITY.md`: upload safety checklist and production guidance.
- `docs/TEST_REPORT.md`: validation performed before upload.
