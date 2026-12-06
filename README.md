<div align="center">
  <img src="frontend/oracle.svg" alt="PROJECT ORACLE Logo" width="72" height="72" />
  <h1>PROJECT ORACLE</h1>
  <p><strong>AI-Powered Code Intelligence, Static Analysis, Architectural Impact Simulation &amp; Approval-Gated Docker Testing Platform</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20Vanilla%20JS-0ea5e9?style=flat-square" alt="Frontend" />
    <img src="https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.11%2B-10b981?style=flat-square" alt="Backend" />
    <img src="https://img.shields.io/badge/Database-Supabase%20PostgreSQL%20%2B%20RLS-6366f1?style=flat-square" alt="Database" />
    <img src="https://img.shields.io/badge/Sandbox-Isolated%20Docker-a855f7?style=flat-square" alt="Docker Sandbox" />
    <img src="https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square" alt="MIT License" />
  </p>
</div>

---

## Overview

**PROJECT ORACLE** turns any software repository into an observable, verifiable engineering workspace. Import a public GitHub repository or upload a `.zip` archive, and PROJECT ORACLE automatically indexes files and line statistics, runs deterministic static analysis, maps dependency graphs, simulates architectural change scenarios, generates intelligent test plans, and executes approved test suites inside an isolated, network-disabled Docker sandbox.

### Key Highlights
- **Automatic Project Initialization & Line Counting:** Immediately indexes discovered/supported files, language breakdown, file extensions, total lines, code lines, comment lines, and blank lines upon import.
- **Deterministic Static Analysis + Local/Cloud AI:** Python AST + heuristic JS/TS/Java scanning with exact line provenance, health scoring (`0–100`), prioritized findings, localized AI fix previews, and persistent fix history with one-click revert.
- **Six Real-Data Dashboard Charts:** Issues by Severity (doughnut), Issues Distribution (bar), Programming Languages (doughnut), Files by Extension (bar), Analysis Trajectory (line), and Code Quality / Health History (line).
- **Approval-Gated Docker Sandbox:** Generates project-specific test plans (`pytest` / `node --test`), requires human review and explicit approval before execution, and runs tests inside `--network=none`, `--read-only`, `--cap-drop=ALL` containers.
- **GitHub Auto-Sync & Webhooks:** Tracks remote `HEAD` commits via background polling or signed `X-Hub-Signature-256` webhooks, updates snapshots atomically, flags `reanalysis_required`, and preserves all historical analyses, improvements, test plans, and run history.
- **Supabase PostgreSQL + RLS:** Persistent data stored in Supabase PostgreSQL with Alembic migrations (`0001`–`0004`) and Row Level Security enabled on all `public` tables.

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

## Architecture

```mermaid
flowchart LR
    U[Browser / Vanilla JS SPA<br/>HTML + CSS + ES Modules] -->|HTTPS Bearer JWT| API[FastAPI Backend<br/>Python + SQLAlchemy]
    API -->|SSL Session Pooler| DB[(Supabase PostgreSQL<br/>RLS Enabled · Alembic)]
    API -->|git clone / ls-remote| GH[Public GitHub Repos]
    GH -->|HMAC-SHA256 Webhook| API
    API -->|Read-Only Mount · --network=none| DKR[Isolated Docker Sandbox<br/>pytest / node --test]
```

### Project Lifecycle

```mermaid
stateDiagram-v2
    [*] --> created: Empty Project
    created --> importing: GitHub URL / ZIP Upload
    importing --> indexing: Safe Clone / Extract
    indexing --> ready_for_analysis: File & Line Stats Indexed
    ready_for_analysis --> analyzing: Auto-Queued Background Analysis
    analyzing --> analyzed: Findings, Metrics & Health Score Saved
    analyzing --> analysis_failed: Error Recorded (Retry Available)
    analyzed --> ready_for_analysis: GitHub Sync / Source Replaced
```

---

## Features in Detail

### 1. Repository Management & Initialization
- **Create Projects:** Import directly via public GitHub HTTPS URL, upload a `.zip` archive, or create an empty workspace.
- **Safe Extraction & SSRF Protection:** ZIP archives block path traversal, symlinks, and zip bombs; Git imports allowlist public code hosts (`github.com`, `gitlab.com`, `bitbucket.org`, `codeberg.org`) and reject private/loopback IPs.
- **Automatic Indexing:** Recursively walks source files (excluding `.git`, `node_modules`, `venv`, `.venv`, `__pycache__`, `dist`, `build`, caches, and binaries) to persist `discovered_files`, `supported_files`, `unsupported_files`, `total_lines`, `code_lines`, `comment_lines`, `blank_lines`, `languages`, and `extensions`.

### 2. Static Code Analysis & Improvements
- **Deterministic Rules:** Python AST analysis and heuristic scanning for JavaScript, TypeScript, and Java.
- **Health Score (`0–100`):** Calculated deterministically from severity-weighted findings per analyzed file.
- **Persistent Improvements:** Generate prioritized improvement suggestions per analysis, track lifecycle statuses (`new`, `reviewed`, `approved`, `rejected`, `in_progress`, `completed`), and preview/apply localized fixes with diff validation and revert support.

### 3. Requirements & Architectural Scenarios
- **Requirements Traceability:** Define project requirements, generate/link test cases, and track approval and execution status.
- **Change Impact Scenarios:** Simulate proposed changes against the repository dependency graph to compare complexity, risk, maintainability, effort estimates, and affected files.

### 4. Intelligent Test Plans & Docker Sandbox Execution
- **Test Plan Generation:** Automatically generates project-specific `pytest` or `node --test` cases alongside discovered existing tests, marking unrunnable targets cleanly as non-executable.
- **Approval-Gated Execution:** Test runs start in `awaiting_approval` and execute **only** after explicit user approval inside an isolated Docker container (`--network=none`, `--read-only`, `--cap-drop=ALL`, CPU/memory/PID limits, strict timeout, no host fallback).

### 5. GitHub Synchronization
- **Automatic & Manual Sync:** Background polling (`GITHUB_SYNC_INTERVAL_SECONDS=60`) and `POST /api/v1/projects/{id}/sync` check remote `HEAD` via `git ls-remote` (or GitHub API fallback).
- **Signed Webhooks:** `POST /api/v1/webhooks/github` verifies `X-Hub-Signature-256` HMAC-SHA256 signatures and deduplicates `X-GitHub-Delivery` IDs.
- **History Preservation:** Syncing a new commit swaps snapshots atomically, re-indexes files/lines, sets `reanalysis_required=true`, and preserves all prior analyses, improvements, requirements, scenarios, test plans, and run history.

---

## Security Architecture
- **Authentication & Ownership:** `bcrypt` password hashing, `HS256` JWT bearer tokens, and strict `get_owned_project` ownership checks on every project-scoped route.
- **Supabase PostgreSQL RLS:** Row Level Security is enabled on all 13 `public` tables with zero `anon`/`authenticated` Data API privileges; backend connects over SSL (`sslmode=require`) using a least-privilege role (`oracle_app`).
- **No Secret Leakage:** `.env` files, database credentials, API keys, and raw Git stderr/filesystem paths are never exposed to the frontend. See [SECURITY.md](SECURITY.md).

---

## Local Development

### Prerequisites
- Python 3.11+
- Node.js 18+
- Supabase PostgreSQL database (or local SQLite fallback for isolated tests)
- Docker Desktop (optional, required for isolated test execution)

### 1. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env         # Configure DATABASE_URL, SECRET_KEY, and optional AI keys
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm start                    # Serves SPA at http://localhost:5173
```

---

## Testing

- **Backend Unit & Integration Tests** (isolated in-memory SQLite fixtures):
  ```bash
  cd backend
  pytest -v
  ```
- **Frontend Smoke Tests & Syntax Check**:
  ```bash
  cd frontend
  npm test && npm run typecheck
  ```

---

## Deployment Architecture (Vercel + Persistent Backend)

- **Frontend (Vercel):** Hosted as a static SPA from `frontend/` using [`frontend/vercel.json`](frontend/vercel.json) for client-side route rewrites (`/app/*`, `/login`, `/signup`). Configure `window.ORACLE_API_BASE` or `localStorage['oracle.apiBase']` to point to your production FastAPI URL.
- **Backend (Persistent Python Host):** Because the backend manages cloned repository snapshots (`UPLOAD_STORAGE_PATH`), background GitHub sync polling, and optional Docker sandbox execution, deploy `backend/` to a persistent container/VM host (e.g., via [`backend/Dockerfile`](backend/Dockerfile)) with `DATABASE_URL` pointing to Supabase PostgreSQL (`?sslmode=require`) and `CORS_ORIGINS` set to your Vercel domain.
- **Database (Supabase PostgreSQL):** Single persistent source of truth with Alembic migrations (`alembic upgrade head`).

---

## Supported Languages & Limitations
- **Full AST Analysis:** Python (`.py`)
- **Heuristic Static Analysis:** JavaScript (`.js`, `.jsx`, `.mjs`, `.cjs`), TypeScript (`.ts`, `.tsx`), Java (`.java`)
- **Test Runners:** `pytest` (Python) and `node --test` (Node.js)
- **Known Limitations:**
  - Private GitHub repositories require server-side GitHub App/OAuth integration (not enabled by default).
  - Docker sandbox execution requires a Docker daemon on the backend host; serverless environments without Docker cannot execute user tests.

---

## Documentation & License
- **Complete Project Guide (PDF):** [`docs/PROJECT_ORACLE_Complete_Project_Guide.pdf`](docs/PROJECT_ORACLE_Complete_Project_Guide.pdf)
- **Architecture Diagrams:** [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)
- **Contributing:** [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Security Policy:** [`SECURITY.md`](SECURITY.md)
- **License:** [MIT](LICENSE)
