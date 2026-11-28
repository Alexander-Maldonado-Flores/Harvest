# Harvest Backend

Python Flask API and database services.

The tested Windows baseline is Python 3.14.3 (64-bit). Use an isolated virtual environment.

From this directory, set up and start the local server in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app run run
```

The health endpoint is `http://127.0.0.1:5000/health`.

Set optional overrides in the PowerShell process before starting Flask. For example, use `$env:DATABASE_URL = 'sqlite:///harvest.db'` for the default local filename. Relative SQLite paths resolve under `backend/instance/`. Only SQLite URLs are supported. An unset `SECRET_KEY` is permitted for this session-free scaffold. If a secret is needed, supply it through the process environment and keep it out of Git. The `.env.example` file documents the names. This setup does not install an automatic dotenv loader.

For the foundation tests, install the separate test requirements, then run pytest from this directory.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q tests/test_api.py
```

The testing factory always uses a private in-memory SQLite database. The configuration test uses a disposable synthetic file to verify development overrides and separation.
