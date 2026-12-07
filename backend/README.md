# Backend

The Python API uses FastAPI and SQLite. Feature code is organized under `app/modules/`; the running API currently includes the Circles and Resource Exchange modules.

## Run

From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The API is available at <http://127.0.0.1:8000>, with interactive documentation at <http://127.0.0.1:8000/docs>. Local prototype data is stored in SQLite and initialized on startup.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The API is a prototype: requests are not authenticated, and moderation actions are not role-protected.
