<div align="center">
  <img src="frontend/oracle.svg" alt="PROJECT ORACLE Logo" width="72" height="72" />
  <h1>PROJECT ORACLE</h1>
  <p><strong>AI-Assisted Code Intelligence, Deterministic Static Analysis, Architectural Impact Simulation &amp; Approval-Gated Docker Testing Platform</strong></p>

  <p>
    <a href="https://project-oracle-mauve.vercel.app"><img src="https://img.shields.io/badge/Frontend%20Demo-Vercel%20(Live)-0ea5e9?style=flat-square" alt="Live Frontend Demo" /></a>
    <img src="https://img.shields.io/badge/Frontend-HTML5%20%7C%20CSS3%20%7C%20Vanilla%20JS-38bdf8?style=flat-square" alt="Frontend" />
    <img src="https://img.shields.io/badge/Backend-FastAPI%200.159%20%7C%20Python%203.11%2B-10b981?style=flat-square" alt="Backend" />
    <img src="https://img.shields.io/badge/Database-Supabase%20PostgreSQL%20%2B%20RLS-6366f1?style=flat-square" alt="Database" />
    <img src="https://img.shields.io/badge/Sandbox-Isolated%20Docker-a855f7?style=flat-square" alt="Docker Sandbox" />
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square" alt="MIT License" /></a>
  </p>
</div>

**PROJECT ORACLE** transforms any public Git repository or uploaded `.zip` archive into an observable, verifiable engineering workspace. Upon import, it automatically indexes files and line metrics, runs deterministic static analysis, builds dependency graphs, simulates architectural change impact, tracks requirements, generates intelligent test plans, and executes approved test suites inside an isolated, network-disabled Docker sandbox backed by Supabase PostgreSQL.

---

## Table of Contents

- [Live Demo](#live-demo)
- [Project Overview, Problem Statement & Objectives](#project-overview-problem-statement--objectives)
- [Intended Users](#intended-users)
- [Main Features](#main-features)
- [Screenshots](#screenshots)
- [System Architecture](#system-architecture)
- [Technologies Used](#technologies-used)
- [Frontend, Backend & Database Architecture](#frontend-backend--database-architecture)
- [API Overview](#api-overview)
- [Authentication & Security](#authentication--security)
- [Docker Sandbox & Execution Workflow](#docker-sandbox--execution-workflow)
- [Installation, Environment & Local Run Guide](#installation-environment--local-run-guide)
- [Usage Guide](#usage-guide)
- [Testing Instructions & Supported Frameworks](#testing-instructions--supported-frameworks)
- [Diagrams & Comprehensive Technical Documentation](#diagrams--comprehensive-technical-documentation)
- [Project Structure](#project-structure)
- [Current Limitations & Future Improvements](#current-limitations--future-improvements)
- [Team Members](#team-members)
- [Credits & License](#credits--license)

---

## Live Demo

- **Frontend Demo (Vercel):** https://project-oracle-mauve.vercel.app

> [!IMPORTANT]
> **Deployment Architecture Notice:**
> - The Vercel URL above hosts **only the static frontend SPA** (`frontend/`).
> - The **FastAPI backend (`backend/`) currently runs locally** and is not yet deployed to a public server.
> - Because of this, backend-dependent workflows (user authentication, GitHub/ZIP project import, static analysis, improvements, requirements, scenarios, test plan generation, Docker sandbox execution, and GitHub sync) are **not automatically available** on the public Vercel URL alone and require a running local backend (`http://localhost:8000`).

---

## Project Overview, Problem Statement & Objectives

### Problem Statement
Software engineers auditing or onboarding unfamiliar repositories face fragmented tooling: line/language metrics, static analysis warnings, dependency graphs, requirements traceability, and test execution live in separate systems, while running unverified tests directly on a host machine introduces security and environment risks.

### Objectives
1. **Automatic Repository Intelligence:** Index discovered/supported files, line counts, and languages immediately upon GitHub import or `.zip` upload.
2. **Deterministic Static Analysis:** Provide repeatable Python AST and JavaScript/TypeScript/Java heuristic analysis with exact file/line provenance and a `0–100` health score.
3. **Safe Architectural Decision Support:** Visualize module dependencies and simulate change-impact scenarios before modifying source files.
4. **Approval-Gated Sandbox Testing:** Require explicit human approval before running allowlisted test commands inside a network-disabled, read-only Docker container.
5. **Persistent Engineering History:** Persist all projects, analyses, fixes, improvements, requirements, scenarios, test plans, and run logs in Supabase PostgreSQL with Row Level Security (RLS).

---

## Intended Users

- **Developer / Operator (`is_superuser = false`):** Registers/logs in, imports public Git or `.zip` repositories, inspects Mission Overview & 6 charts, runs static analysis, manages improvements and localized fixes, defines requirements and scenarios, approves test plans, executes sandboxed test runs, and reviews Run History.
- **Administrator (`is_superuser = true`):** Retains all Developer capabilities plus system sandbox diagnostics and repair endpoints (`/api/v1/system/sandbox/diagnostics`, `/api/v1/system/sandbox/repair`).

---

## Main Features

- **Repository Import & Automatic Indexing:** Supports public Git URLs (`github.com`, `gitlab.com`, `bitbucket.org`, `codeberg.org`) and `.zip` archives with SSRF, symlink, path-traversal, and zip-bomb protections. Immediately persists `discovered_files`, `supported_files`, `unsupported_files`, `total_lines`, `code_lines`, `comment_lines`, `blank_lines`, `languages`, and `extensions`.
- **Deterministic Static Analysis & Optional AI:** Python AST + JS/TS/Java heuristic scanning with severity-weighted `0–100` health scores, localized fix previews, diff application, and one-click fix revert.
- **Mission Control Dashboard & 6 Real-Data Charts:** Issues by Severity (doughnut), Issues Distribution (bar), Programming Languages (doughnut), Files by Extension (bar), Analysis Trajectory (line), and Code Quality / Health History (line).
- **Persistent Improvements, Requirements & Scenarios:** Grounded improvement suggestions (`new` → `completed`), requirement/test-case traceability, and dependency-graph change-impact simulation.
- **Intelligent Test Plans & Approval-Gated Docker Execution:** Generates `pytest` / `node --test` plans, stages `TestRun` jobs in `awaiting_approval`, executes only after approval inside Docker, and streams results to **Run History**.
- **GitHub Auto-Sync & Signed Webhooks:** Background polling (`GITHUB_SYNC_INTERVAL_SECONDS=60`), manual **Sync Now**, and `X-Hub-Signature-256` webhook handling with atomic snapshot updates and history preservation.

---

## Screenshots

### Main Dashboard & Repository Statistics
![Dashboard Overview](docs/screenshots/01-dashboard-overview.png)

### Real-Data Analytics & Telemetry Charts
![Dashboard Charts](docs/screenshots/02-dashboard-charts.png)

| Static Analysis & Findings | Persistent Improvements |
|---|---|
| ![Analysis Findings](docs/screenshots/03-analysis-findings.png) | ![Improvements](docs/screenshots/04-improvements.png) |

| Test Plan & Sandbox Diagnostics | Docker Execution & Run History |
|---|---|
| ![Test Plan & Diagnostics](docs/screenshots/06-test-plan-approval.png) | ![Docker Execution](docs/screenshots/07-docker-test-execution.png) |

| Projects & GitHub Sync | Settings & AI Configuration |
|---|---|
| ![Projects](docs/screenshots/08-projects-github-sync.png) | ![Settings](docs/screenshots/09-settings.png) |

---

## System Architecture

```mermaid
flowchart LR
    U[Developer / Admin<br/>Vanilla JS SPA · Vercel / :5173] -->|HTTPS / Bearer JWT| API[FastAPI Backend<br/>Python + SQLAlchemy · :8000]
    API -->|SSL Session Pooler| DB[(Supabase PostgreSQL<br/>13 Tables · RLS · Alembic)]
    API -->|git clone / ls-remote| GH[Public Git Hosts<br/>GitHub / GitLab / Bitbucket / Codeberg]
    GH -->|HMAC-SHA256 Webhook| API
    API -->|Read-Only Mount · --network=none| DKR[Local Docker Sandbox<br/>pytest / node --test]
```

---

## Technologies Used

| Layer | Technologies |
|---|---|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (ES Modules), custom SVG/Canvas charts, Node.js static server (`frontend/server.js`) |
| **Backend** | Python 3.11+, FastAPI `0.159.1`, Starlette `1.7.0`, Uvicorn `0.54.0`, Pydantic `2.14.1`, `pydantic-settings 2.15.0`, `httpx 0.28.1` |
| **Database** | Supabase PostgreSQL, SQLAlchemy `2.0.55`, Alembic `1.20.0`, `psycopg2-binary 2.9.13`, PostgreSQL RLS |
| **Security & Auth** | `pyjwt 2.15.1` (`HS256`), `bcrypt 5.0.0`, `ruff 0.8.4`, `bandit 1.8.0`, `pip-audit 2.7.3` |
| **Testing & Sandbox** | `pytest 9.1.1`, `node --test`, Docker Engine (`sandbox/Dockerfile.python`) |
| **Deployment** | Vercel (`frontend/vercel.json`), Docker (`backend/Dockerfile`), Git & GitHub |

---

## Frontend, Backend & Database Architecture

- **Frontend (`frontend/`):** Zero-build ES Module SPA (`index.html`, `app.js`, `api.js`, `styles.css`) with client-side routes (`/app`, `/app/projects`, `/app/analysis`, `/app/improvements`, `/app/graph`, `/app/scenarios`, `/app/tests`, `/app/requirements`, `/app/charts`, `/app/fixes`, `/app/settings`) and `window.ORACLE_API_BASE` / `localStorage['oracle.apiBase']` API targeting.
- **Backend (`backend/app/`):** Modular FastAPI application (`main.py`) with 7 API routers (`auth`, `projects`, `analysis`, `scenarios`, `requirements`, `test_runner`, `platform`), lifespan GitHub sync loop, security headers middleware, body-size limits, and sensitive-data log redaction.
- **Database (Supabase PostgreSQL):** 13 `public` tables (`users`, `audit_events`, `projects`, `analysis_jobs`, `requirements`, `test_cases`, `scenarios`, `test_runs`, `applied_fixes`, `improvement_suggestions`, `test_plans`, `generated_test_cases`, `alembic_version`) managed via Alembic (`0001`–`0004`), with Row Level Security (RLS) enabled on all 13 tables.

---

## API Overview

Interactive Swagger UI is served locally at `http://localhost:8000/docs` when running in development mode.

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| `GET` | `/health`, `/ready` | Public | Liveness & live Supabase database readiness |
| `POST` | `/api/v1/auth/signup`, `/login` | Public | User registration & JWT token issuance |
| `GET/POST` | `/api/v1/projects/` | Bearer JWT | List or create/import projects |
| `POST` | `/api/v1/projects/{id}/upload`, `/connect-git`, `/sync` | Owner JWT | ZIP upload, public Git clone, manual sync |
| `POST/GET` | `/api/v1/projects/{id}/analyses` | Owner JWT | Run or inspect static analysis jobs |
| `POST/GET` | `/api/v1/projects/{id}/improvements` | Owner JWT | Generate & track improvement suggestions |
| `POST/GET` | `/api/v1/projects/{id}/test-plans/generate` | Owner JWT | Generate & review intelligent test plans |
| `POST/GET` | `/api/v1/projects/{id}/test-runs`, `/{rid}/approve` | Owner JWT | Stage, approve & inspect sandboxed test runs |
| `POST` | `/api/v1/webhooks/github` | HMAC-SHA256 | Signed GitHub push webhook receiver |

---

## Authentication & Security

- **Password & Token Security:** `bcrypt` hashing and stateless `HS256` JWT bearer tokens (no cookies → zero CSRF surface).
- **Ownership & Rate Limiting:** Every project-scoped route enforces `get_owned_project`; login and AI endpoints enforce rate limits.
- **Supabase RLS & Redaction:** RLS is enabled on all 13 `public` tables; backend connects over SSL (`sslmode=require`) and scrubs sensitive values via `redact_sensitive_data()`. See [SECURITY.md](SECURITY.md).

---

## Docker Sandbox & Execution Workflow

1. Generate a test plan (`POST /api/v1/projects/{id}/test-plans/generate`) and approve individual test cases.
2. Stage a run (`POST /api/v1/projects/{id}/test-runs`) — starts in `awaiting_approval`.
3. Explicitly approve (`POST /api/v1/projects/{id}/test-runs/{run_id}/approve`) to execute inside Docker (`--network=none`, `--read-only`, `--cap-drop=ALL`, non-root UID `65534`, CPU/memory/PID caps, `300s` timeout, **no host fallback**).
4. Supported runners in `backend/app/services/sandbox.py`: **`pytest`** and **`node --test`**. Unsupported frameworks remain non-executable in the Intelligent Test Plan workflow.

---

## Installation, Environment & Local Run Guide

### Prerequisites
- Python 3.11+, Node.js 18+, Git, Supabase PostgreSQL connection string, and Docker Desktop (optional, for sandboxed test runs).

### 1. Clone & Configure Backend
```bash
git clone https://github.com/Domaduios/PROJECT-ORACLE.git
cd PROJECT-ORACLE/backend
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # Linux/macOS: cp .env.example .env
```

Set safe values in `backend/.env` (never commit `.env`):
```env
ENVIRONMENT=development
DATABASE_URL=postgresql+psycopg2://postgres.<PROJECT_REF>:<DB_PASSWORD>@aws-0-<REGION>.pooler.supabase.com:5432/postgres?sslmode=require
SECRET_KEY=<generate-with-secrets.token_hex(32)>
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Run migrations and start FastAPI:
```bash
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 2. Start Frontend
```bash
cd ../frontend
npm install
npm start
```

- **Frontend:** http://localhost:5173
- **Backend:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

---

## Usage Guide

1. Register and sign in at http://localhost:5173.
2. Open **Projects** to import a public GitHub URL or upload a `.zip` archive (file/line counts index automatically).
3. Inspect **Dashboard** and **Charts** for KPIs and all 6 real-data visualizations.
4. Review findings in **Analysis**, generate/apply localized fixes in **Improvements**, and simulate changes in **Dependency graph** & **Scenarios**.
5. In **Test runs**, generate a test plan, approve test cases, stage and **Approve** a run, and inspect results and logs in **Run History**.

---

## Testing Instructions & Supported Frameworks

- **Backend Automated Tests (`backend/`):** `pytest -v` (95 tests using isolated in-memory SQLite fixtures).
- **Frontend Tests & Syntax (`frontend/`):** `npm test && npm run typecheck` (`node --test` and `node --check`).
- **Supported Sandbox Frameworks:** `pytest` (Python) and `node --test` (Node.js).

---

## Diagrams & Comprehensive Technical Documentation

### Comprehensive Technical Documentation PDF
- **Complete Technical Documentation (PDF):** [`docs/Technical_Documentation/PROJECT_ORACLE_Complete_Technical_Documentation.pdf`](docs/Technical_Documentation/PROJECT_ORACLE_Complete_Technical_Documentation.pdf)
- **Editable HTML Source:** [`docs/Technical_Documentation/PROJECT_ORACLE_Complete_Technical_Documentation.html`](docs/Technical_Documentation/PROJECT_ORACLE_Complete_Technical_Documentation.html)
- **Final Audit Report:** [`docs/Reports/PROJECT_ORACLE_Final_Audit_Report.md`](docs/Reports/PROJECT_ORACLE_Final_Audit_Report.md)

### SRS Architecture & Design Diagrams (`Diagrams/`)
| # | Diagram | PDF Export | Editable Draw.io |
|---|---|---|---|
| 1 | **Context Diagram** | [PDF](Diagrams/Diagrams%20PDF/01_Context_Diagram.pdf) | [Draw.io](Diagrams/Diagrams%20Draw.io/01_Context_Diagram.drawio) |
| 2 | **Data Flow Diagram (Level 1)** | [PDF](Diagrams/Diagrams%20PDF/02_Data_Flow_Diagram.pdf) | [Draw.io](Diagrams/Diagrams%20Draw.io/02_Data_Flow_Diagram.drawio) |
| 3 | **Use Case Diagram** | [PDF](Diagrams/Diagrams%20PDF/03_Use_Case_Diagram.pdf) | [Draw.io](Diagrams/Diagrams%20Draw.io/03_Use_Case_Diagram.drawio) |
| 4 | **Class Diagram** | [PDF](Diagrams/Diagrams%20PDF/04_Class_Diagram.pdf) | [Draw.io](Diagrams/Diagrams%20Draw.io/04_Class_Diagram.drawio) |
| 5 | **Sequence Diagram** | [PDF](Diagrams/Diagrams%20PDF/05_Sequence_Diagram.pdf) | [Draw.io](Diagrams/Diagrams%20Draw.io/05_Sequence_Diagram.drawio) |
| 6 | **Collaboration Diagram** | [PDF](Diagrams/Diagrams%20PDF/06_Collaboration_Diagram.pdf) | [Draw.io](Diagrams/Diagrams%20Draw.io/06_Collaboration_Diagram.drawio) |

---

## Project Structure

```text
PROJECT-ORACLE/
├── backend/                 # FastAPI app, Alembic migrations, services & pytest suite
├── frontend/                # HTML/CSS/Vanilla JS SPA, server.js & vercel.json
├── Diagrams/
│   ├── Diagrams Draw.io/    # 6 editable .drawio SRS diagrams
│   ├── Diagrams PDF/        # 6 exported .pdf SRS diagrams
│   └── README.md            # Diagrams & architecture index
├── docs/
│   ├── Technical_Documentation/  # Comprehensive Technical PDF & HTML source
│   ├── Reports/             # Final Audit Report
│   ├── architecture/        # Architecture notes
│   ├── screenshots/         # Verified UI screenshots
│   └── README.md            # Documentation index
├── sandbox/                 # Hardened Dockerfiles (Dockerfile.python)
├── LICENSE                  # MIT License
├── SECURITY.md              # Security architecture & policy
└── README.md                # Repository root documentation
```

---

## Current Limitations & Future Improvements

- **Current Limitations:** Vercel hosts only the frontend SPA while FastAPI runs locally; private GitHub repositories are not supported without future GitHub App/OAuth tokens; full AST analysis targets Python (JS/TS/Java use heuristics); Docker execution supports `pytest` and `node --test` and requires a local Docker daemon.
- **Future Improvements:** Cloud deployment of `backend/` on a Docker-enabled container host, GitHub OAuth/App integration for private repositories, and expanded AST/test-runner language coverage.

---

## Team Members

| Name | Student ID | Role |
|---|---|---|
| **Domaduios Youssef Farag** | `24030159` | Team Leader |
| **Nada Magdy** | `24030024` | — |
| **Youssef Adel** | `24030021` | — |
| **Salma Ahmed** | `24030027` | — |

> *Note:* Team details reflect the supplied project submission list; Phase 1 / Phase 2 files were not present in the repository for independent cross-verification.

---

## Credits & License

- **Credits:** PROJECT ORACLE Contributors.
- **License:** [MIT License](LICENSE).
