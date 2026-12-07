# Frontend

The user interface is built with React and Vite. Feature pages and styles live under `src/modules/`.

## Run

From this directory:

```powershell
npm install
npm run dev
```

Open the URL printed by Vite (normally <http://127.0.0.1:5173>). The development server proxies `/api` requests to the Python API at <http://127.0.0.1:8000>; start the backend separately.

Create a production build with `npm run build`. Sign-in and registration are UI previews only and do not create or authenticate accounts.
