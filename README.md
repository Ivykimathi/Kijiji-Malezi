# Malezi Kijiji

Malezi Kijiji is a community-support prototype for expectant and new parents, with a React frontend and a separate Python API.

## Features

- **Kijiji Circles:** browse and join communities, create posts or questions, comment, report content, and review a basic moderation queue.
- **Circle events:** browse, schedule, and RSVP to community meetups in a separate view.
- **Mama Share:** browse and post donation listings, request resources, and manage requests.
- **Accounts:** register and sign in on this device. Your name, season, and circles stay with the account.
- **Mama Plus:** a Village account is free. Plus (KES 499 a month, or KES 3,990 a year) opens private circles, a private journal, saved items, and a 12-hour first look at new Mama Share listings. You can also gift a month or host a public circle for 30 days. Checkout on this prototype does not charge a card or send an M-Pesa prompt.

## Run locally

Requirements: Node.js 18+ and Python 3.10+.

Start the API in one terminal:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Start the frontend in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Demo mothers, so you can look around before creating an account:

- Amina, Village plan: `amina@malezi.test` / `welcome123`
- Njeri, Mama Plus: `njeri@malezi.test` / `welcome123`
- Care desk, moderation: `care@malezi.test` / `village-care`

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

This is a local prototype, not a medical service. Passwords are hashed and moderation is limited to the care desk, but this is not a production login system. Do not use it to store real personal or health information or expose it publicly without a proper review of authentication, payments, privacy, and security.
