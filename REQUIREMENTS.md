# Requirements & Setup Guide

This covers everything needed to run this project locally on Windows. It is written for someone who does not work with these tools daily — follow the steps in order.

## 1. Software you need to install

| Tool | Version needed | Why |
|---|---|---|
| Python | **3.11 or 3.12 recommended** | Runs both FastAPI backends (CCP and SAA-C03). |
| Node.js | **18.x or 20.x (LTS)** | Runs both Vite 5 / React 18 frontends. |
| Docker Desktop | Latest, **optional** | Only needed if/when you run the "Floci" labs (port 4566, LocalStack-style). Not required for day-to-day study-app usage. |
| PowerShell execution policy | See note below | Needed to run the launcher scripts (`scripts/start-all.ps1`, `scripts/stop-all.ps1`). |

### ⚠️ Python version flag — read this

Your currently installed Python (per an earlier `pip install` log in this session) is **Python 3.14**. This is a real compatibility concern for this project's pinned backend dependencies:

- `fastapi==0.111.0` (May 2024) pulls in an older `pydantic` v2 line, whose compiled dependency `pydantic-core` may **not ship a prebuilt wheel for Python 3.14** (3.14 is very new — released Oct 2025, after this FastAPI version). If no wheel is available, pip will try to compile `pydantic-core` from source, which requires a **Rust toolchain** — something a non-expert user won't have installed, and the install will fail with a cryptic error.
- `bcrypt>=4.0,<5.0` has historically needed updated wheels for new CPython versions; it may also lack a 3.14 wheel at install time, forcing a source build (and bcrypt's source build needs a Rust/C toolchain too).
- `sqlalchemy>=2.0.36` is unpinned on the upper bound and recent SQLAlchemy 2.0.x releases do support 3.14, so this one is lower risk.

**Recommendation:** Install **Python 3.12** (or 3.11) side-by-side with 3.14 and use it specifically for this project's virtual environments. Do not uninstall 3.14 if other tools depend on it — just point this project's `venv` at 3.12.

```powershell
# Check what's installed
py -0

# Create the venv with 3.12 explicitly (adjust if you installed a different minor version)
py -3.12 -m venv .venv
```

If you want to stay on 3.14, first try the installs as-is — pip may already find working wheels by the time you read this (wheel availability improves over time) — but be ready to fall back to 3.12 if `pip install -r requirements.txt` fails while building `pydantic-core` or `bcrypt`.

### Node.js

Vite 5 and React 18 (used by both frontends) require Node 18+ ("Vite 5 requires Node.js version 18+"). Node 20 LTS is the safest choice.

### PowerShell execution policy

The launcher scripts (`scripts/start-all.ps1`, `scripts/stop-all.ps1`) are `.ps1` files, which Windows blocks by default under the `Restricted` or `RemoteSigned` policy. Per the architecture doc (`ARCHITECTURE_LAUNCHER.md`), do **one** of:

- Run with a one-time bypass (does not change your system setting):
  ```powershell
  powershell -ExecutionPolicy Bypass -File scripts\start-all.ps1
  ```
- Or set your user policy once, permanently:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
  ```

## 2. Ports used

| App / Service | Port | Status |
|---|---|---|
| CCP backend (FastAPI) | 8000 | active |
| CCP frontend (Vite) | 5173 | active |
| SAA-C03 backend (FastAPI) | 8001 | active |
| SAA-C03 frontend (Vite) | 5174 | active |
| Floci (labs, Docker, optional) | 4566 | active (optional) |
| Developer Associate — backend | 8002 | pending — reserved in `certs.config.json`, no app yet |
| Developer Associate — frontend | 5175 | pending — reserved in `certs.config.json`, no app yet |
| CloudOps Associate — backend | 8003 | pending — reserved in `certs.config.json`, no app yet |
| CloudOps Associate — frontend | 5176 | pending — reserved in `certs.config.json`, no app yet |
| DevOps Professional — backend | 8004 | pending — reserved in `certs.config.json`, no app yet |
| DevOps Professional — frontend | 5177 | pending — reserved in `certs.config.json`, no app yet |
| Security Specialty — backend | 8005 | pending — reserved in `certs.config.json`, no app yet |
| Security Specialty — frontend | 5178 | pending — reserved in `certs.config.json`, no app yet |
| SAP-C03 (SA Professional) — backend | 8006 | pending — reserved in `certs.config.json`, no app yet |
| SAP-C03 (SA Professional) — frontend | 5179 | pending — reserved in `certs.config.json`, no app yet |

Port assignment rule (from `certs.config.json`'s own comment): backend = `8000 + n`, frontend = `5173 + n`, where `n` is the folder-creation order of the certification.

## 3. Disk / resource estimate (rough — not exact)

These are ballpark figures, not measured sizes. Actual usage will vary.

| Item | Rough estimate |
|---|---|
| `node_modules/` — CCP frontend | ~150–300 MB |
| `node_modules/` — SAA-C03 frontend | ~150–300 MB |
| Python venv + site-packages (FastAPI stack, shared pattern x2 if separate venvs) | ~150–250 MB each |
| SQLite DB files (`aws_study.db`, `aws_saa_study.db`) | a few MB, grows slowly with usage — negligible at this stage |
| `Documentation/` PDFs (study guides, flashcards, practice tests) | ~50–150 MB total, depending on how many PDFs accumulate |
| `community-content/` | highly variable — could be near-zero or grow to hundreds of MB depending on what's added |
| **Rough total (current 2 active certs)** | **~600 MB – 1.3 GB**, plus whatever lands in `community-content/` |

If all 5 pending certifications are eventually built out the same way, expect this to roughly scale toward **2–4 GB** for the whole repo (mostly `node_modules` x7 and Python envs x7 — consider a shared/cached node_modules strategy or workspaces if that becomes painful).

## 4. First-time setup steps

Do this once per machine, for **each** certification app (CCP and SAA-C03 shown; repeat for new ones as they go active).

### CCP

```powershell
# Backend
cd certifications\CCP\backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and fill in real values:
#   JWT_SECRET, ADMIN_PASSWORD, GMAIL_USER, GMAIL_APP_PASSWORD
#   DATABASE_URL (defaults to sqlite:///./aws_study.db — fine as-is)
#   FRONTEND_URL (defaults to http://localhost:5173 — fine as-is)

# Frontend
cd ..\frontend
npm install
```

### SAA-C03

```powershell
# Backend
cd certifications\SAA-C03\backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and fill in real values:
#   JWT_SECRET, ADMIN_PASSWORD, GMAIL_USER, GMAIL_APP_PASSWORD
#   DATABASE_URL (defaults to sqlite:///./aws_saa_study.db — fine as-is)
#   FRONTEND_URL (defaults to http://localhost:5174 — fine as-is)

# Frontend
cd ..\frontend
npm install
```

Notes:
- `.env` is git-ignored on purpose — never commit it. Only `.env.example` (with placeholder values) is tracked.
- `GMAIL_USER` / `GMAIL_APP_PASSWORD` need a Gmail **App Password**, not your normal Gmail password (required if email features — e.g. registration/verification — are used).
- If `start-all.ps1` finds a missing `.env`, it will print the exact `Copy-Item` command above and skip starting that backend rather than failing outright.

## 5. Running day-to-day

Once setup above is done once, you do **not** need to repeat the install steps. Start everything with the single launcher script from the repo root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start-all.ps1
```

This reads `certs.config.json`, starts the backend + frontend for every certification marked `"status": "active"` (currently CCP and SAA-C03), each in its own visible PowerShell window so you can see logs, and skips anything whose port is already in use or whose `.env` is missing (with a warning telling you how to fix it).

To stop everything:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\stop-all.ps1
```

Once running, open the portal (static landing page described in `ARCHITECTURE_LAUNCHER.md`, under `portal/index.html`) to see which apps are live and jump into each one, or go directly to:
- CCP frontend: http://localhost:5173
- SAA-C03 frontend: http://localhost:5174
