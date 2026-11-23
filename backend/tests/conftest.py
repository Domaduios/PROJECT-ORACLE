import io
import os
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("AUTO_CREATE_TABLES", "true")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("DEMO_MODE_ENABLED", "true")
os.environ.setdefault("SANDBOX_ENABLED", "false")
os.environ.setdefault("DEFAULT_AI_PROVIDER", "demo")
os.environ.pop("OPENAI_API_KEY", None)
os.environ.pop("ANTHROPIC_API_KEY", None)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    from app.core import config as cfg
    monkeypatch.setattr(cfg.settings, "UPLOAD_STORAGE_PATH", str(tmp_path / "storage"))
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    from app.core import database
    from app.core.rate_limit import ai_limiter, login_limiter, upload_limiter
    from app.main import app

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    database.Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def _db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[database.get_db] = _db
    monkeypatch.setattr(database, "SessionLocal", TestSession)
    import app.api.endpoints.test_runner as tr
    monkeypatch.setattr(tr, "SessionLocal", TestSession)
    for lim in (ai_limiter, login_limiter, upload_limiter):
        lim.reset()
    from fastapi.testclient import TestClient
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def signup(client, name="alice"):
    r = client.post("/api/v1/auth/signup", json={"email": f"{name}@example.com", "username": name, "password": "correct-horse-1"})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def alice(client):
    return signup(client, "alice")


@pytest.fixture()
def bob(client):
    return signup(client, "bob")


def make_zip(files: dict[str, bytes | str], symlinks: dict[str, str] | None = None) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
        for name, target in (symlinks or {}).items():
            info = zipfile.ZipInfo(name)
            info.external_attr = (0o120777 << 16)
            z.writestr(info, target)
    return buf.getvalue()


@pytest.fixture()
def demo_project(client, alice):
    r = client.post("/api/v1/demo/project", headers=alice)
    assert r.status_code == 201
    return r.json()["id"]
