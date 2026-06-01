# Security Checklist

## Do Not Commit

- `.env` or `.env.*`
- SQLite databases
- uploads and customer documents
- virtual environments
- local logs
- credentials
- private keys
- production secrets

The repository `.gitignore` blocks the expected generated files and local-only directories.

## Authentication

- Passwords are stored as hashes.
- The first admin is created only when `NOVAKAR_ADMIN_PASSWORD` is set.
- Use a strong one-time bootstrap password and change it after first access.
- Disable inactive accounts through the administration panel.

## File Handling

The search module can inspect:

- the configured upload folder
- the authenticated user's desktop folder

Before company deployment, review whether desktop search is appropriate. For a stricter deployment, restrict search to `uploads/` only.

## Production Recommendations

1. Set `SECRET_KEY` through a secure secret manager or host-level environment.
2. Bind the app to `127.0.0.1` behind a reverse proxy.
3. Use TLS at the proxy.
4. Replace SQLite with PostgreSQL for concurrent company usage.
5. Add database and upload backups.
6. Apply file type and size policies based on company requirements.
7. Review logs for authentication failures and administrative changes.
