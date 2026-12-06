# Contributing to PROJECT ORACLE

Thank you for your interest in contributing to PROJECT ORACLE!

## Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL / Supabase project (or SQLite fallback for isolated tests)
- Docker Desktop (optional, required for isolated test execution)

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows (or: source venv/bin/activate on Linux/macOS)
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Running Tests
- **Backend (`pytest`, isolated in-memory SQLite fixtures):**
  ```bash
  cd backend
  pytest -v
  ```
- **Frontend (`node --test` + syntax check):**
  ```bash
  cd frontend
  npm test && npm run typecheck
  ```

## Pull Request Guidelines
1. Keep changes focused and well-tested.
2. Never commit `.env` files, database dumps, credentials, or user repository snapshots.
3. Ensure all backend and frontend checks pass before submitting.
