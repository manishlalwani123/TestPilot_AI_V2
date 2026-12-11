# TestPilot AI

A browser-powered website QA dashboard built around the Selenium work in the original `Testing_agent` project. It scans a public website, discovers links/buttons/forms, checks HTTP link responses, captures a screenshot and creates HTML, CSV and JSON reports. Gemini-powered failure explanations are optional.

> Only scan websites you own or are explicitly authorized to test. The API blocks localhost and non-public IP targets by default. Do not use this as a high-volume crawler or submit real customer data through forms.

## What is included

- React + Vite dashboard with responsive layout, scan status, history, result table and report links.
- FastAPI backend with asynchronous scan kickoff and polling endpoints.
- Selenium Chrome browser automation in headless mode.
- Link checks with PASS / FAIL / ERROR / SKIPPED statuses.
- Button and form discovery, screenshot capture and downloadable HTML / CSV / JSON reports.
- Optional Gemini failure explanation. The app works without a Gemini key.
- Dockerfiles and Docker Compose for a local container deployment.

## Requirements

- Python 3.11 recommended for the backend (the original script may have run on an earlier Python version).
- Node.js 20+ and npm for the frontend.
- Google Chrome locally for a non-Docker backend, or Docker with Chromium for the container route.

## Run locally (Windows PowerShell)

### 1. Backend

```powershell
cd backend
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

For Command Prompt activation use `.venv\Scripts\activate.bat`.

Open the API docs at `http://127.0.0.1:8000/docs` and health check at `http://127.0.0.1:8000/api/health`.

### 2. Frontend (new terminal)

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173`.

### 3. Optional Gemini setup

Edit `backend/.env`:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.0-flash
ALLOW_PRIVATE_TARGETS=false
```

Restart the backend after changing environment variables. Never commit `.env` or expose the API key in frontend code.

## Run with Docker Compose

From the project root, with Docker Desktop running:

```bash
docker compose up --build
```

- Dashboard: `http://localhost:3000`
- API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

The Compose frontend build uses `VITE_API_URL=http://localhost:8000`, which is suitable for local access. For a hosted frontend, build it with the publicly reachable backend URL instead.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health |
| POST | `/api/scans` | Start a scan; returns a `run_id` |
| GET | `/api/scans/{run_id}` | Poll scan status and retrieve result |
| GET | `/api/scans` | List scans in the current backend process |
| GET | `/api/reports/{filename}` | Download HTML, CSV or JSON report |
| GET | `/api/screenshots/{filename}` | View the screenshot |

## Scan lifecycle

`queued → running → completed` (or `failed`). The frontend polls the run endpoint while the scan is active. The current history store is in memory: restarting the backend clears history. Reports and screenshots remain on disk in `backend/reports` and `backend/screenshots` unless the deployment filesystem is ephemeral.

## Deployment notes

The frontend can be deployed to Vercel or another static host. Set `VITE_API_URL` to the deployed backend's public HTTPS URL at build time. The backend must run on a host that supports Docker/Chromium and outbound HTTP requests (for example, a Docker-capable app service). Configure:

- `CORS_ORIGINS` to the exact deployed frontend origin(s), comma-separated.
- `GEMINI_API_KEY` only if AI analysis is required.
- Persistent storage for `/app/reports` and `/app/screenshots` if report retention is required.
- HTTPS, request limits, authentication, and a durable database before exposing this to multiple users.

Do not deploy the current API publicly as a multi-user production service without authentication, rate limiting, durable job storage, and stricter network egress controls. The in-memory queue and report endpoints are a starter deployment foundation, not a hardened SaaS backend.

## Known limitations in this first rebuild

- The scan tests link HTTP responses and discovers buttons/forms; it does not yet automatically click arbitrary buttons or submit forms. Doing so can trigger purchases, account changes or data deletion, so safe interaction tests need explicit user-defined steps and test accounts.
- Visual regression comparison, login workflows, persistent database history, authentication and multi-user workspaces are not included yet.
- Some sites block automation, require login, or render content only after complex interactions. A failed browser launch usually means Chrome/ChromeDriver is missing or incompatible.
- A scan is limited to the initial page; it does not recursively crawl the entire site.
- URL validation reduces SSRF exposure but does not replace production-grade network isolation.

## Project structure

```text
TestPilot_AI/
├── backend/
│   ├── api/                 # reserved for route modules
│   ├── automation/          # Selenium browser and scanner
│   ├── services/            # link checks, AI, reports, URL safety
│   ├── reports/
│   ├── screenshots/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/services/        # API client
│   ├── src/App.jsx          # dashboard
│   └── src/styles.css
├── tests/
├── docker-compose.yml
└── README.md
```
"# TestPilot_AI_V2" 
