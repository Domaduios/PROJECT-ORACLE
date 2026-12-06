# PROJECT ORACLE Architecture

## System Architecture

```mermaid
flowchart LR
    U[Browser / Vanilla JS SPA<br/>HTML + CSS + ES Modules] -->|HTTPS Bearer JWT| API[FastAPI Backend<br/>Python 3 + SQLAlchemy]
    API -->|SSL Session Pooler| DB[(Supabase PostgreSQL<br/>RLS Enabled · Alembic)]
    API -->|git clone / ls-remote| GH[Public GitHub Repos]
    GH -->|Signed HMAC-SHA256 Webhook| API
    API -->|Read-Only Mount · --network=none| DKR[Isolated Docker Sandbox<br/>pytest / node --test]
```

## Project Lifecycle & GitHub Sync Workflow

```mermaid
stateDiagram-v2
    [*] --> created: Empty Project
    created --> importing: GitHub URL / ZIP Upload
    importing --> indexing: Clone / Safe ZIP Extract
    indexing --> ready_for_analysis: File & Line Stats Indexed
    ready_for_analysis --> analyzing: Auto-Queued Background Analysis
    analyzing --> analyzed: Findings, Metrics & Health Score Saved
    analyzing --> analysis_failed: Error Recorded (Retry Available)
    analyzed --> ready_for_analysis: GitHub Sync (New Commit) / Source Replaced
```
