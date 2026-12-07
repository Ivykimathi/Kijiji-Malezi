# Malezi Kijiji

Malezi Kijiji is a community-support prototype for expectant and new parents, with a React frontend and a separate Python API.

## Features

- **Kijiji Circles:** browse and join communities, create posts or questions, comment, report content, and review a basic moderation queue.
- **Circle events:** browse, schedule, and RSVP to community meetups in a separate view.
- **Mama Share:** browse and post donation listings, request resources, and manage requests.
- **Sign-in and registration previews:** the screens are UI-only and are not connected to authentication.

## Run locally

Requirements: Node.js 18+ and Python 3.10+.

Start the API in one terminal:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Start the frontend in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally <http://127.0.0.1:5173>). The API documentation is available at <http://127.0.0.1:8000/docs>.

The API stores local prototype data in SQLite. It creates and seeds the database on first run.

## Tests

Run the backend tests from `backend/`:

```powershell
python -m unittest discover -s tests -v
```

Build the frontend from `frontend/`:

```powershell
npm run build
```

## Safety and deployment

This is a local prototype, not a medical service. Authentication is not connected, and moderation actions are not role-protected. Do not use it to store real personal or health information or expose it publicly without implementing and reviewing authentication, authorization, privacy, and security controls.
