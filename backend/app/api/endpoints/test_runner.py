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
from app.models import AnalysisJob, GeneratedTestCase, JobStatus, Project, TestPlan, TestRun, TestStatus, User
from app.schemas import (
    GeneratedTestCaseDecisionUpdate,
    GeneratedTestCaseResponse,
    TestPlanBulkDecisionUpdate,
    TestPlanGenerateRequest,
    TestPlanResponse,
    TestRunCreate,
    TestRunResponse,
)
from app.services import sandbox, test_generator

router = APIRouter()
_ACTIVE = {TestStatus.QUEUED, TestStatus.RUNNING}


@router.get("/projects/{project_id}/test-plan")
def test_plan(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    detected = sandbox.detect_frameworks(Path(project.repository_path)) if project.repository_path else []
    return {"detected": detected, "sandbox": sandbox.sandbox_status(), "limits": sandbox.limits(),
            "policy": "Only the commands shown are ever executed. Commands from repository files (package.json scripts, "
                      "Makefiles, README) or AI output are never run."}


@router.post("/projects/{project_id}/test-plans/generate", response_model=TestPlanResponse, status_code=201)
def generate_project_test_plan(
    project_id: int,
    body: TestPlanGenerateRequest = TestPlanGenerateRequest(),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(project_id, user, db)
    if not project.repository_path:
        raise HTTPException(status_code=400, detail="Upload or connect a repository first")
    job = None
    if body.analysis_id is not None:
        job = db.query(AnalysisJob).filter(AnalysisJob.id == body.analysis_id, AnalysisJob.project_id == project.id).first()
    if job is None:
        job = (
            db.query(AnalysisJob)
            .filter(AnalysisJob.project_id == project.id, AnalysisJob.status == JobStatus.COMPLETED)
            .order_by(AnalysisJob.id.desc())
            .first()
        )
    generated = test_generator.generate_test_plan(Path(project.repository_path), job)
    plan = TestPlan(
        project_id=project.id,
        analysis_id=job.id if job else None,
        title=generated["title"],
        framework=generated["framework"],
        summary=generated["summary"],
        source_snapshot=generated["source_snapshot"],
        status="ready_for_review",
    )
    db.add(plan)
    db.flush()
    for c in generated["cases"]:
        db.add(GeneratedTestCase(
            plan_id=plan.id,
            project_id=project.id,
            name=c["name"],
            description=c["description"],
            target_file=c["target_file"],
            target_symbol=c["target_symbol"],
            category=c["category"],
            priority=c["priority"],
            expected_behavior=c["expected_behavior"],
            reason=c["reason"],
            origin=c["origin"],
            executable=c["executable"],
            non_executable_reason=c["non_executable_reason"],
            assumptions=c["assumptions"],
            code=c["code"],
            nodeid=c["nodeid"],
            review_status=c["review_status"],
            execution_status="not_run" if c["executable"] else "not_executable",
        ))
    db.commit()
    db.refresh(plan)
    audit(db, user.id, "testplan.generate", project.id, {"plan_id": plan.id, "cases": len(plan.cases)})
    return plan


@router.get("/projects/{project_id}/test-plans", response_model=List[TestPlanResponse])
def list_project_test_plans(
    project_id: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(project_id, user, db)
    return db.query(TestPlan).filter(TestPlan.project_id == project.id).order_by(TestPlan.id.desc()).limit(25).all()


@router.patch("/projects/{project_id}/test-plans/{plan_id}/cases/{case_id}", response_model=GeneratedTestCaseResponse)
def update_generated_case_decision(
    project_id: int,
    plan_id: int,
    case_id: int,
    body: GeneratedTestCaseDecisionUpdate,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(project_id, user, db)
    case = (
        db.query(GeneratedTestCase)
        .filter(GeneratedTestCase.id == case_id, GeneratedTestCase.plan_id == plan_id, GeneratedTestCase.project_id == project.id)
        .first()
    )
    if not case:
        raise HTTPException(status_code=404, detail="Generated test case not found")
    if not case.executable and body.review_status == "approved":
        raise HTTPException(status_code=400, detail="Non-executable test cases cannot be approved for Docker execution")
    case.review_status = body.review_status
    plan = db.get(TestPlan, plan_id)
    if plan:
        approved_cnt = db.query(GeneratedTestCase).filter(
            GeneratedTestCase.plan_id == plan_id, GeneratedTestCase.review_status == "approved", GeneratedTestCase.executable.is_(True)
        ).count()
        plan.status = "approved" if approved_cnt > 0 else "ready_for_review"
    db.commit()
    db.refresh(case)
    audit(db, user.id, "testplan.case_decision", project.id, {"plan_id": plan_id, "case_id": case_id, "review_status": body.review_status})
    return case


@router.post("/projects/{project_id}/test-plans/{plan_id}/bulk-decision", response_model=TestPlanResponse)
def bulk_update_test_plan_cases(
    project_id: int,
    plan_id: int,
    body: TestPlanBulkDecisionUpdate,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(project_id, user, db)
    plan = db.query(TestPlan).filter(TestPlan.id == plan_id, TestPlan.project_id == project.id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")
    for case in plan.cases:
        if case.executable:
            case.review_status = body.review_status
    plan.status = "approved" if body.review_status == "approved" and any(c.executable for c in plan.cases) else "ready_for_review"
    db.commit()
    db.refresh(plan)
    audit(db, user.id, "testplan.bulk_decision", project.id, {"plan_id": plan_id, "review_status": body.review_status})
    return plan


@router.post("/projects/{project_id}/test-runs", response_model=TestRunResponse, status_code=201)
def create_run(project_id: int, body: TestRunCreate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Create a run plan. It does NOT execute until /approve is called."""
    project = get_owned_project(project_id, user, db)
    if not project.repository_path:
        raise HTTPException(status_code=400, detail="Upload or connect a repository first")
    fw = sandbox.FRAMEWORKS[body.framework]
    plan_meta = {"framework": fw.label, "command": fw.display, "limits": sandbox.limits()}
    if body.test_plan_id is not None:
        tplan = db.query(TestPlan).filter(TestPlan.id == body.test_plan_id, TestPlan.project_id == project.id).first()
        if not tplan:
            raise HTTPException(status_code=404, detail="Test plan not found")
        approved_exec = [c for c in tplan.cases if c.review_status == "approved" and c.executable]
        if not approved_exec:
            raise HTTPException(status_code=400, detail="Approve at least one executable test case before creating a test run")
        plan_meta["test_plan_id"] = tplan.id
        plan_meta["approved_cases"] = len(approved_exec)
    run = TestRun(project_id=project.id, framework=fw.key, command_display=fw.display, status=TestStatus.AWAITING_APPROVAL,
                  source_commit=project.repository_commit, plan=plan_meta)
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
        extra_files = {}
        tplan_id = (run.plan or {}).get("test_plan_id")
        if tplan_id:
            tplan = db.get(TestPlan, tplan_id)
            if tplan:
                approved_exec = [c for c in tplan.cases if c.review_status == "approved" and c.executable]
                extra_files = test_generator.build_extra_files_for_plan(run.framework, approved_exec)
        res = sandbox.run_tests(Path(repo_path), run.framework, extra_files=extra_files) if extra_files else sandbox.run_tests(Path(repo_path), run.framework)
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
        if tplan_id:
            tplan = db.get(TestPlan, tplan_id)
            if tplan:
                tplan.status = "executed"
                tplan.last_run_id = run.id
                by_node = {r.get("nodeid"): r.get("outcome") for r in (res.results or []) if r.get("nodeid")}
                for case in tplan.cases:
                    if case.review_status == "approved" and case.executable:
                        outcome = by_node.get(case.nodeid) or by_node.get(f"tests/test_oracle_generated.py::{case.name}")
                        if outcome:
                            case.execution_status = outcome
                        elif res.status in ("passed", "failed", "error", "blocked", "timeout"):
                            case.execution_status = res.status if res.status != "timeout" else "error"
                        case.last_run_id = run.id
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
