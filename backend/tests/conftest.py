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
os.environ.setdefault("DEMO_MODE_ENABLED", "false")
os.environ.setdefault("SANDBOX_ENABLED", "false")
os.environ.setdefault("DEFAULT_AI_PROVIDER", "local")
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
    from pathlib import Path
    sample_dir = Path(__file__).resolve().parents[1] / "sample_repos" / "demo-shop"
    files = {
        p.relative_to(sample_dir).as_posix(): p.read_text(encoding="utf-8")
        for p in sample_dir.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    p = client.post("/api/v1/projects/", headers=alice, json={"name": "Sample Shop Fixture", "description": "Test fixture"}).json()
    pid = p["id"]
    up = client.post(f"/api/v1/projects/{pid}/upload", headers=alice, files={"file": ("shop.zip", make_zip(files), "application/zip")})
    assert up.status_code == 200
    client.post(f"/api/v1/projects/{pid}/requirements", headers=alice, json={
        "title": "Coupon WELCOME10 gives 10% off",
        "description": "Customers entering WELCOME10 at checkout get 10% off the pre-tax subtotal.",
        "acceptance_criteria": "Discount applied before tax\nUnknown coupons give no discount\nTotal is rounded to whole cents",
        "priority": "high",
    })
    client.post(f"/api/v1/projects/{pid}/requirements", headers=alice, json={
        "title": "Product search must be injection-safe",
        "description": "Searching products by name must not allow SQL injection.",
        "acceptance_criteria": "Names with quotes are treated literally\nNo SQL errors leak to users",
        "priority": "critical",
    })
    return pid
