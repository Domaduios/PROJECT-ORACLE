<div align="center">
  <h1>PROJECT ORACLE</h1>
  <p><strong>AI-Assisted Code Intelligence, Deterministic Static Analysis, Architectural Impact Simulation &amp; Approval-Gated Docker Test Execution Platform</strong></p>

  <p>
    <a href="https://project-oracle-mauve.vercel.app"><img src="https://img.shields.io/badge/Frontend%20Demo-Vercel%20(Live)-0ea5e9?style=flat-square" alt="Frontend Demo" /></a>
    <img src="https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20Vanilla%20JS-38bdf8?style=flat-square" alt="Frontend Stack" />
    <img src="https://img.shields.io/badge/Backend-FastAPI%200.159%20%7C%20Python%203.11%2B-10b981?style=flat-square" alt="Backend Stack" />
    <img src="https://img.shields.io/badge/Database-Supabase%20PostgreSQL%20%2B%20RLS-6366f1?style=flat-square" alt="Database" />
    <img src="https://img.shields.io/badge/Sandbox-Isolated%20Docker-a855f7?style=flat-square" alt="Docker Sandbox" />
    <a href="../LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square" alt="MIT License" /></a>
  </p>
</div>

**PROJECT ORACLE** transforms any software repository into an observable, verifiable engineering workspace. By combining deterministic static analysis, automated repository indexing, dependency graph mapping, architectural change-impact simulation, and approval-gated Docker test execution backed by Supabase PostgreSQL, it helps developers and engineering teams evaluate code health and verify changes safely before merging or deploying.

---

## Table of Contents

- [Live Demo](#live-demo)
- [Project Overview](#project-overview)
- [Main Features](#main-features)
- [System Architecture](#system-architecture)
- [Technologies Used](#technologies-used)
- [Diagrams Documentation](#diagrams-documentation)
- [Team Members](#team-members)
- [Installation and Local Setup](#installation-and-local-setup)
- [Usage Guide](#usage-guide)
- [Testing and Security](#testing-and-security)
- [Project Structure](#project-structure)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [Credits and License](#credits-and-license)

---

## Live Demo

- **Frontend Demo (Vercel):** https://project-oracle-mauve.vercel.app

> [!IMPORTANT]
> **Deployment Scope & Backend Requirement:** The Vercel deployment currently hosts **only the static frontend SPA** (`frontend/`). The **FastAPI backend (`backend/`) runs locally** and is not yet hosted on a public server.
>
> Consequently, while the UI loads online at Vercel, interactive workflows that depend on API calls require a running local backend (`http://localhost:8000`):
> - User registration, sign-in, and JWT authentication
> - Importing public GitHub repositories or uploading `.zip` archives
> - Repository indexing, static analysis, and health score calculation
> - Generating improvements, localized fix previews, requirements, and scenarios
> - Generating test plans, approving test cases, and executing tests in the local Docker sandbox
> - Automatic/manual GitHub synchronization and webhook processing

---

## Project Overview

### Problem Statement
Software teams frequently struggle with fragmented tooling when onboarding or auditing unfamiliar repositories: file metrics, static analysis warnings, dependency relationships, requirements traceability, and test execution live in separate tools, while running untrusted test suites directly on a developer's host poses security and environment risks.

### Main Objectives
1. **Unify Repository Intelligence:** Automatically index files, line counts, languages, and extensions immediately upon GitHub import or `.zip` upload.
2. **Deliver Deterministic Static Analysis:** Provide repeatable Python AST and multi-language heuristic analysis with exact file/line provenance and a `0–100` health score.
3. **Support Safe Architectural Decisions:** Visualize dependency topology and simulate change-impact scenarios before modifying code.
4. **Enforce Human-in-the-Loop Test Execution:** Generate intelligent test plans and require explicit user approval before executing tests inside an isolated, network-disabled Docker sandbox.
5. **Preserve Persistent Engineering History:** Store all projects, analyses, improvements, fixes, requirements, scenarios, test plans, and run logs in Supabase PostgreSQL with Row Level Security (RLS).

### Intended Users
- **Developer / Operator (`is_superuser = false`):** Imports repositories, inspects dashboard telemetry and charts, runs static analysis, reviews improvements and fixes, manages requirements and scenarios, approves test plans, and inspects Run History.
- **Administrator (`is_superuser = true`):** Retains all Developer capabilities plus sandbox diagnostics and environment repair operations.

### Main Workflow
`Import Repo (GitHub URL / ZIP)` → `Automatic File & Line Indexing` → `Static Analysis & Health Scoring` → `Telemetry Dashboard, Dependency Graph & Improvements` → `Requirements & Scenario Simulation` → `Test Plan Generation & Human Approval` → `Isolated Docker Sandbox Execution` → `Run History & GitHub Sync`

---

## Main Features

| Feature Area | Implemented Capabilities |
|---|---|
| **Repository Import & Indexing** | Import public Git/GitHub URLs (`github.com`, `gitlab.com`, `bitbucket.org`, `codeberg.org`) or upload `.zip` archives (with SSRF, symlink, path-traversal, and zip-bomb protections). Recursively indexes `discovered_files`, `supported_files`, `unsupported_files`, `total_lines`, `code_lines`, `comment_lines`, `blank_lines`, `languages`, and `extensions`. |
| **Deterministic Static Analysis** | Runs Python AST checks and heuristic scans for JavaScript, TypeScript, and Java, producing severity-ranked findings (`critical`, `high`, `medium`, `low`), exact file/line references, and a deterministic `0–100` health score. |
| **Mission Control Dashboard & 6 Charts** | Displays project KPIs, repository snapshot, priority findings, requirements traceability, recent test runs, and 6 real-data charts: *Issues by Severity*, *Issues Distribution*, *Programming Languages*, *Files by Extension*, *Analysis Trajectory*, and *Code Quality / Health History*. |
| **Improvements & Localized Fix History** | Generates persistent improvement suggestions grounded in analysis findings, tracks review statuses (`new`, `reviewed`, `approved`, `rejected`, `in_progress`, `completed`), previews localized fixes with diff validation, and records `AppliedFix` entries with one-click revert. |
| **Dependency Graph & Scenarios** | Builds interactive dependency graphs from repository imports/edges and simulates architectural change scenarios (`complexity`, `risk`, `maintainability`, `confidence`, and affected files). |
| **Requirements & Test Case Traceability** | Manages project `Requirement` items and linked `TestCase` records with priority and status tracking. |
| **Intelligent Test Plans & Approval Gate** | Generates project-specific `TestPlan` and `GeneratedTestCase` entries (`pytest` / `node --test`), marks unrunnable targets as non-executable, and stages `TestRun` jobs in `awaiting_approval` until explicitly approved by the user. |
| **Isolated Docker Sandbox** | Executes approved runs inside ephemeral Docker containers with `--network=none`, `--read-only` root filesystem, `--cap-drop=ALL`, CPU/memory/PID caps, strict timeouts, secret redaction in logs, and **no host fallback**. |
| **GitHub Auto-Sync & Webhooks** | Background polling (`GITHUB_SYNC_INTERVAL_SECONDS=60`) and manual `POST /api/v1/projects/{id}/sync` check remote `HEAD` via `git ls-remote` (with GitHub API fallback). Also supports `POST /api/v1/webhooks/github` with `X-Hub-Signature-256` verification and delivery deduplication, preserving all prior history upon commit updates. |

---

## System Architecture

PROJECT ORACLE follows a decoupled client–server architecture:

1. **Frontend (`frontend/`):** Static Single Page Application built with semantic HTML, CSS, and modular Vanilla JavaScript (`app.js`, `api.js`), served locally via Node.js (`server.js`) or hosted on Vercel (`vercel.json` SPA rewrites). Communicates with the backend via REST JSON over `Authorization: Bearer <JWT>`.
2. **Backend (`backend/`):** FastAPI application (`app/main.py`) exposing versioned `/api/v1/*` endpoints (`auth`, `projects`, `analysis`, `requirements`, `scenarios`, `test_runner`, `platform`), security middleware (CSP, HSTS in production, request size caps, sensitive-data log redaction), and a background GitHub sync loop.
3. **Database (Supabase PostgreSQL):** Single source of truth accessed by FastAPI through SQLAlchemy 2.0 + `psycopg2-binary` over SSL (`sslmode=require`), managed by Alembic migrations (`0001`–`0004`), with Row Level Security (RLS) enabled across all 13 `public` tables.
4. **Execution Sandbox (Docker Engine):** Local Docker daemon invoked strictly for approved `TestRun` execution with read-only repository bind mounts and zero network access.

```mermaid
flowchart LR
    U[Developer / Admin<br/>HTML + CSS + Vanilla JS SPA] -->|HTTPS / Bearer JWT| API[FastAPI Backend<br/>Python + SQLAlchemy]
    API -->|SSL Pooler| DB[(Supabase PostgreSQL<br/>13 Tables · RLS · Alembic)]
    API -->|git clone / ls-remote| GH[Public Git Hosts<br/>GitHub / GitLab / Bitbucket / Codeberg]
    GH -->|HMAC-SHA256 Webhook| API
    API -->|Read-Only Mount · --network=none| DKR[Local Docker Sandbox<br/>pytest / node --test]
    API -.->|Optional Redacted Context| AI[External AI Providers<br/>OpenAI / Anthropic / Gemini]
```

---

## Technologies Used

| Category | Technologies Verified in Repository |
|---|---|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (ES Modules), custom SVG/Canvas visualizations, Node.js static dev server (`frontend/server.js`) |
| **Backend** | Python 3.11+, FastAPI `0.159.1`, Starlette `1.7.0`, Uvicorn `0.54.0`, Pydantic `2.14.1`, `pydantic-settings 2.15.0`, `httpx 0.28.1`, `python-multipart` |
| **Database** | Supabase PostgreSQL, SQLAlchemy `2.0.55`, Alembic `1.20.0`, `psycopg2-binary 2.9.13`, PostgreSQL Row Level Security (RLS) |
| **Testing & Execution** | `pytest 9.1.1` (backend tests), `node --test` (frontend smoke tests), Docker Engine (`--network=none` isolated sandbox) |
| **Security & Auth** | `pyjwt 2.15.1` (`HS256`), `bcrypt 5.0.0`, `ruff 0.8.4`, `bandit 1.8.0`, `pip-audit 2.7.3` |
| **Infrastructure & Deployment** | Vercel (`frontend/vercel.json` static SPA), Docker (`backend/Dockerfile`), GitHub Actions / Git |
| **Development Tools** | Draw.io (`.drawio` XML diagrams), Microsoft Edge headless CDP (PDF export), Git & GitHub CLI |

---

## Diagrams Documentation

All six Software Requirements Specification (SRS) architecture and design diagrams are maintained in editable `.drawio` format and exported `.pdf` format:

| # | Diagram | Purpose | PDF Export | Editable Source |
|---|---|---|---|---|
| 1 | **Context Diagram** | Defines the `0.0 PROJECT ORACLE` system boundary, human actors (*Developer / Operator*, *Administrator*), external systems (*Public Git Hosts*, *Supabase PostgreSQL*, *Docker Engine*, *External AI Providers*), and bidirectional data flows. | [Context Diagram — PDF](Diagrams%20PDF/01_Context_Diagram.pdf) | [Context Diagram — Draw.io](Diagrams%20Draw.io/01_Context_Diagram.drawio) |
| 2 | **Data Flow Diagram (Level 1)** | Decomposes the platform into 7 core processes (`1.0` Authenticate through `7.0` Execute Docker Tests & Dashboard), 6 persistent data stores (`D1`–`D6`), and data flows across external entities. | [Data Flow Diagram — PDF](Diagrams%20PDF/02_Data_Flow_Diagram.pdf) | [Data Flow Diagram — Draw.io](Diagrams%20Draw.io/02_Data_Flow_Diagram.drawio) |
| 3 | **Use Case Diagram** | Maps actor interactions, system boundary, 14 core use cases, actor generalization (`Administrator` extends `Developer / Operator`), and UML `<<include>>` / `<<extend>>` relationships. | [Use Case Diagram — PDF](Diagrams%20PDF/03_Use_Case_Diagram.pdf) | [Use Case Diagram — Draw.io](Diagrams%20Draw.io/03_Use_Case_Diagram.drawio) |
| 4 | **Class Diagram** | Models the SQLAlchemy ORM domain entities (`User`, `AuditEvent`, `Project`, `AnalysisJob`, `ImprovementSuggestion`, `AppliedFix`, `Scenario`, `Requirement`, `TestCase`, `TestPlan`, `GeneratedTestCase`, `TestRun`), attributes, methods, and multiplicities. | [Class Diagram — PDF](Diagrams%20PDF/04_Class_Diagram.pdf) | [Class Diagram — Draw.io](Diagrams%20Draw.io/04_Class_Diagram.drawio) |
| 5 | **Sequence Diagram** | Traces the chronological end-to-end execution flow from repository import and indexing through static analysis, test plan generation, case approval, Docker sandbox execution (`alt` frame), and Run History rendering. | [Sequence Diagram — PDF](Diagrams%20PDF/05_Sequence_Diagram.pdf) | [Sequence Diagram — Draw.io](Diagrams%20Draw.io/05_Sequence_Diagram.drawio) |
| 6 | **Collaboration Diagram** | Illustrates participating objects (`:Developer`, `:FrontendSPA`, `:ProjectsController`, `:IndexerAndAnalyzer`, `:TestRunnerController`, `:DockerSandbox`, `:SupabasePostgreSQL`), communication links, and numbered chronological messages (`1–12`). | [Collaboration Diagram — PDF](Diagrams%20PDF/06_Collaboration_Diagram.pdf) | [Collaboration Diagram — Draw.io](Diagrams%20Draw.io/06_Collaboration_Diagram.drawio) |

---

## Team Members

| Name | Student ID | Role |
|---|---|---|
| **Domaduios Youssef Farag** | `24030159` | Team Leader |
| **Nada Magdy** | `24030024` | — |
| **Youssef Adel** | `24030021` | — |
| **Salma Ahmed** | `24030027` | — |

> [!NOTE]
> *Verification Note:* The names, student IDs, and Team Leader designation above match the project submission brief. Phase 1 / Phase 2 documents were not present inside the repository at the time of this documentation update for independent file-level cross-verification, and no unverified roles were invented for other members.

---

## Installation and Local Setup

### Prerequisites
- **Python 3.11+**
- **Node.js 18+**
- **Git**
- **Supabase PostgreSQL** connection string (or local SQLite fallback for isolated development/tests)
- **Docker Desktop** (optional; required only for isolated test execution)

### 1. Clone the Repository
```bash
git clone https://github.com/Domaduios/PROJECT-ORACLE.git
cd "PROJECT-ORACLE"
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Linux / macOS: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # Linux / macOS: cp .env.example .env
```

Edit `backend/.env` with safe configuration values (never commit `.env` to Git):
```env
ENVIRONMENT=development
DATABASE_URL=postgresql+psycopg2://postgres.<PROJECT_REF>:<DB_PASSWORD>@aws-0-<REGION>.pooler.supabase.com:5432/postgres?sslmode=require
SECRET_KEY=<generate-with-secrets.token_hex(32)>
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
GITHUB_SYNC_ENABLED=true
GITHUB_SYNC_INTERVAL_SECONDS=60
```

Run database migrations and start the FastAPI server:
```bash
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup
Open a new terminal from the repository root:
```bash
cd frontend
npm install
npm start
```

### 4. Local Service URLs
- **Frontend Application:** http://localhost:5173
- **Backend API Base:** http://localhost:8000
- **Interactive API Docs (Development only):** http://localhost:8000/docs

---

## Usage Guide

1. **Create an Account & Sign In:** Open http://localhost:5173, register a user account, and sign in (JWT bearer token is stored for API requests).
2. **Create or Import a Project:** Open **Projects** (`+ Projects`) and import a public GitHub repository URL or upload a `.zip` archive. PROJECT ORACLE immediately indexes discovered/supported files and line counts.
3. **Inspect Mission Overview & Charts:** View **Dashboard** for KPI cards, repository snapshot, priority findings, and **Charts** for all 6 real-data engineering charts.
4. **Review Static Analysis & Improvements:** Open **Analysis** to inspect severity-ranked findings and exact line numbers, then visit **Improvements** to generate suggestions, preview localized fixes, apply changes, or revert from **Fix history**.
5. **Explore Topology & Scenarios:** Use **Dependency graph** to inspect module coupling and **Scenarios** / **Requirements** to simulate change impact and track requirement coverage.
6. **Approve & Execute Tests in Docker:** Open **Test runs**, generate a test plan, review and approve individual test cases, stage a test run, and click **Approve** to execute inside the isolated Docker sandbox and view live logs in **Run History**.

---

## Testing and Security

### Automated Verification
- **Backend Test Suite (`backend/tests/`):** Run `pytest -v` inside `backend/` (uses isolated in-memory SQLite fixtures).
- **Frontend Verification (`frontend/`):** Run `npm test && npm run typecheck` inside `frontend/` (`node --test` and `node --check`).

### Docker Sandbox Restrictions
- Runs only after explicit user approval (`awaiting_approval` → `queued` → `running`).
- Supported test frameworks: **`pytest`** (Python) and **`node --test`** (Node.js).
- Enforces `--network=none`, `--read-only`, `--cap-drop=ALL`, CPU/memory/PID limits, and `SANDBOX_TIMEOUT_SECONDS=300`.
- **No host fallback:** if Docker is unavailable, runs fail safely with diagnostic status rather than executing untrusted code on the host.

### Authentication & Database Security
- Passwords hashed with `bcrypt`; stateless `HS256` JWT bearer tokens (no cookies, eliminating CSRF surface).
- Strict `get_owned_project` authorization checks on every project-scoped endpoint.
- Rate limiting on login and AI endpoints; SSRF validation on Git URLs; path-traversal/zip-bomb checks on archive uploads.
- Supabase PostgreSQL Row Level Security (RLS) enabled on all 13 `public` tables with SSL (`sslmode=require`) and automated log redaction (`redact_sensitive_data`).

---

## Project Structure

```text
PROJECT-ORACLE/
├── backend/
│   ├── alembic/                 # PostgreSQL schema migrations (0001–0004)
│   ├── app/
│   │   ├── api/endpoints/       # FastAPI routes (auth, projects, analysis, test_runner, etc.)
│   │   ├── core/                # Config, database session, security & redaction
│   │   ├── models/              # SQLAlchemy ORM entities & audit models
│   │   └── services/            # Indexer, analyzer, GitHub sync, Docker runner, AI helpers
│   ├── tests/                   # Pytest unit & integration tests
│   ├── Dockerfile               # Persistent backend container definition
│   ├── requirements.txt         # Pinned runtime dependencies
│   └── .env.example             # Safe environment variable template
├── frontend/
│   ├── app.js                   # Vanilla JS SPA router, state, views & charts
│   ├── api.js                   # Fetch API client & token management
│   ├── index.html               # SPA shell
│   ├── styles.css               # Dark-cosmic UI theme
│   ├── server.js                # Local Node.js static server
│   └── vercel.json              # Vercel SPA rewrite configuration
├── Diagrams/
│   ├── Diagrams Draw.io/        # 6 editable .drawio source diagrams
│   ├── Diagrams PDF/            # 6 exported .pdf diagrams
│   └── README.md                # Comprehensive project & diagrams documentation
├── docs/
│   ├── architecture/            # Architecture notes
│   ├── screenshots/             # UI screenshots
│   └── PROJECT_ORACLE_Complete_Project_Guide.pdf
├── LICENSE                      # MIT License
└── README.md                    # Repository root overview
```

---

## Limitations and Future Improvements

- **Backend Hosting:** Only the frontend SPA is currently deployed to Vercel (`https://project-oracle-mauve.vercel.app`); deploying the FastAPI backend to a persistent container/VM host with Docker support is required for full online execution.
- **Private Repositories:** Currently supports public Git hosts (`github.com`, `gitlab.com`, `bitbucket.org`, `codeberg.org`); private repositories will require GitHub App / OAuth token integration.
- **Language & Runner Coverage:** Full AST analysis is implemented for Python, while JavaScript, TypeScript, and Java use heuristic scanning. Automated sandbox execution currently supports `pytest` and `node --test`.
- **Docker Dependency:** Sandbox test execution requires an operational Docker daemon on the backend host.

---

## Credits and License

- **Credits:** Developed by the PROJECT ORACLE Team (Innovation University SRS architecture & full-stack engineering).
- **License:** Distributed under the **MIT License**. See [`LICENSE`](../LICENSE) for full terms.
