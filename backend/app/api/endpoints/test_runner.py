"""
Test runner endpoints: plan → explicit user approval → sandboxed execution.
"""
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.core.audit import audit
from app.core.config import settings
from app.core.database import SessionLocal, get_db
from app.models import Project, TestRun, TestStatus, User
from app.schemas import TestRunCreate, TestRunResponse
from app.services import sandbox

router = APIRouter()
_ACTIVE = {TestStatus.QUEUED, TestStatus.RUNNING}


@router.get("/projects/{project_id}/test-plan")
def test_plan(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    detected = sandbox.detect_frameworks(Path(project.repository_path)) if project.repository_path else []
    return {"detected": detected, "sandbox": sandbox.sandbox_status(), "limits": sandbox.limits(),
            "policy": "Only the commands shown are ever executed. Commands from repository files (package.json scripts, "
                      "Makefiles, README) or AI output are never run."}


@router.post("/projects/{project_id}/test-runs", response_model=TestRunResponse, status_code=201)
def create_run(project_id: int, body: TestRunCreate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Create a run plan. It does NOT execute until /approve is called."""
    project = get_owned_project(project_id, user, db)
    if not project.repository_path:
        raise HTTPException(status_code=400, detail="Upload or connect a repository first")
    fw = sandbox.FRAMEWORKS[body.framework]
    run = TestRun(project_id=project.id, framework=fw.key, command_display=fw.display, status=TestStatus.AWAITING_APPROVAL,
                  plan={"framework": fw.label, "command": fw.display, "limits": sandbox.limits()})
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def _execute(run_id: int, repo_path: str) -> None:
    db = SessionLocal()
    try:
        run = db.get(TestRun, run_id)
        if run is None or run.status != TestStatus.QUEUED:
            return
        run.status = TestStatus.RUNNING
        run.started_at = datetime.now(timezone.utc)
        db.commit()
        res = sandbox.run_tests(Path(repo_path), run.framework)
        db.refresh(run)
        if run.status == TestStatus.CANCELLED:
            return
        run.status = TestStatus(res.status)
        run.exit_code = res.exit_code
        run.stdout, run.stderr = res.stdout, res.stderr
        run.output_truncated = res.truncated
        run.duration_seconds = round(res.duration, 2)
        run.tests_total = res.counts.get("total")
        run.tests_passed = res.counts.get("passed")
        run.tests_failed = res.counts.get("failed")
        run.tests_skipped = res.counts.get("skipped")
        run.results = res.results
        run.blocked_reason = res.blocked_reason
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception:
        db.rollback()
        run = db.get(TestRun, run_id)
        if run:
            run.status = TestStatus.ERROR
            run.blocked_reason = "Internal error while running the sandbox."
            run.completed_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        db.close()


def _get_run(db: Session, project: Project, run_id: int) -> TestRun:
    run = db.query(TestRun).filter(TestRun.id == run_id, TestRun.project_id == project.id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Test run not found")
    return run


@router.post("/projects/{project_id}/test-runs/{run_id}/approve", response_model=TestRunResponse)
def approve_run(project_id: int, run_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    run = _get_run(db, project, run_id)
    if run.status != TestStatus.AWAITING_APPROVAL:
        raise HTTPException(status_code=409, detail="Run is not awaiting approval")
    run.approved_at = datetime.now(timezone.utc)
    st = sandbox.sandbox_status()
    if not st["available"]:
        run.status = TestStatus.BLOCKED
        run.blocked_reason = st["reason"]
        run.runner = "disabled"
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(run)
        audit(db, user.id, "testrun.blocked", project.id, {"run": run.id})
        return run
    active = (db.query(TestRun).join(Project).filter(Project.owner_id == user.id, TestRun.status.in_(_ACTIVE)).count())
    if active >= settings.MAX_CONCURRENT_TESTS_PER_USER:
        raise HTTPException(status_code=429, detail="You already have a test run in progress")
    run.status = TestStatus.QUEUED
    run.runner = "docker"
    db.commit()
    db.refresh(run)
    audit(db, user.id, "testrun.approve", project.id, {"run": run.id, "framework": run.framework})
    threading.Thread(target=_execute, args=(run.id, project.repository_path), daemon=True).start()
    return run


@router.post("/projects/{project_id}/test-runs/{run_id}/cancel", response_model=TestRunResponse)
def cancel_run(project_id: int, run_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    run = _get_run(db, project, run_id)
    if run.status not in (_ACTIVE | {TestStatus.AWAITING_APPROVAL}):
        raise HTTPException(status_code=409, detail="Run is already finished")
    run.status = TestStatus.CANCELLED
    run.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(run)
    return run


@router.get("/projects/{project_id}/test-runs", response_model=List[TestRunResponse])
def list_runs(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    return db.query(TestRun).filter(TestRun.project_id == project.id).order_by(TestRun.id.desc()).limit(50).all()


@router.get("/projects/{project_id}/test-runs/{run_id}", response_model=TestRunResponse)
def get_run(project_id: int, run_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return _get_run(db, get_owned_project(project_id, user, db), run_id)
