# Operations

## Arch Linux

```bash
sudo pacman -S python python-pip git
git clone git@github.com:luccajuccy/NovaKar.git
cd NovaKar
chmod +x start.sh
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export NOVAKAR_ADMIN_PASSWORD="set-a-strong-password"
./start.sh
```

Open `http://127.0.0.1:5000`.

## Windows Development

```powershell
cd "K:\Phyra\MyProjects\NovaKar"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:NOVAKAR_ADMIN_PASSWORD = "set-a-strong-password"
python app.py
```

## First Admin User

NovaKar creates the first administrator only when `NOVAKAR_ADMIN_PASSWORD` is set and the configured admin username does not exist.

Defaults:

- `NOVAKAR_ADMIN_USERNAME=admin`
- `NOVAKAR_ADMIN_PASSWORD` unset

After the first login, change the password through the administration panel or set a strong bootstrap password before creating the database.

## Data Locations

- SQLite database: `data/novakar.db`
- Uploaded documents: `uploads/`
- Virtual environment: `.venv/`

These paths are ignored by Git.

## Screenshots

Use the placeholders in `README.md`:

- Login: `[Insira o print aqui]`
- Dashboard: `[Insira o print aqui]`
- Vehicle Management: `[Insira o print aqui]`
- Process Management: `[Insira o print aqui]`
- Document Search: `[Insira o print aqui]`
- Administration: `[Insira o print aqui]`

## Maintenance

- Back up `data/novakar.db` and `uploads/` before upgrades.
- Keep `requirements.txt` pinned for reproducible installs.
- Rotate the `SECRET_KEY` only with awareness that existing sessions will be invalidated.
- Review the activity log periodically for failed login attempts and administrative changes.
