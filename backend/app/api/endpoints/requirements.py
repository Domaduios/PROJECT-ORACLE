"""
Requirements → test-case traceability.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.core.audit import audit
from app.core.database import get_db
from app.core.rate_limit import ai_limiter
from app.models import Requirement, SuggestionStatus, TestCase, TestRun, TestStatus, User
from app.schemas import RequirementCreate, RequirementResponse, TestCaseCreate, TestCaseResponse, TestCaseReview
from app.services.ai.features import suggest_tests
from app.services.ai.providers import AIError, get_provider

router = APIRouter()


def _get_req(db: Session, project_id: int, req_id: int) -> Requirement:
    r = db.query(Requirement).filter(Requirement.id == req_id, Requirement.project_id == project_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Requirement not found")
    return r


def _get_tc(db: Session, project_id: int, tc_id: int) -> TestCase:
    tc = (db.query(TestCase).join(Requirement)
          .filter(TestCase.id == tc_id, Requirement.project_id == project_id).first())
    if not tc:
        raise HTTPException(status_code=404, detail="Test case not found")
    return tc


@router.get("/projects/{project_id}/requirements", response_model=List[RequirementResponse])
def list_requirements(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    return db.query(Requirement).filter(Requirement.project_id == project.id).order_by(Requirement.id).all()


@router.post("/projects/{project_id}/requirements", response_model=RequirementResponse, status_code=201)
def create_requirement(project_id: int, body: RequirementCreate, user: User = Depends(get_current_active_user),
                       db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    n = db.query(Requirement).filter(Requirement.project_id == project.id).count()
    req = Requirement(project_id=project.id, key=f"REQ-{n + 1}", **body.model_dump())
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.delete("/projects/{project_id}/requirements/{req_id}", status_code=204)
def delete_requirement(project_id: int, req_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    db.delete(_get_req(db, project.id, req_id))
    db.commit()


@router.post("/projects/{project_id}/requirements/{req_id}/suggest-tests", response_model=List[TestCaseResponse], status_code=201)
def suggest(project_id: int, req_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    req = _get_req(db, project.id, req_id)
    ai_limiter.check(f"ai:{user.id}")
    try:
        provider = get_provider(user.ai_provider, user.ai_model)
        result = suggest_tests(provider, req.title, req.description, req.acceptance_criteria)
    except AIError as e:
        raise HTTPException(status_code=502, detail=f"Test suggestion failed: {e} ({e.kind})") from None
    rows = [TestCase(requirement_id=req.id, title=t.title, kind=t.kind, steps=t.steps, expected_result=t.expected_result,
                     status=SuggestionStatus.SUGGESTED, source=provider.source_label, last_result="not_run") for t in result.tests]
    db.add_all(rows)
    db.commit()
    for r in rows:
        db.refresh(r)
    audit(db, user.id, "tests.suggest", project.id, {"requirement": req.id, "count": len(rows), "source": provider.source_label})
    return rows


@router.post("/projects/{project_id}/requirements/{req_id}/tests", response_model=TestCaseResponse, status_code=201)
def add_manual_test(project_id: int, req_id: int, body: TestCaseCreate, user: User = Depends(get_current_active_user),
                    db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    req = _get_req(db, project.id, req_id)
    tc = TestCase(requirement_id=req.id, source="manual", status=SuggestionStatus.APPROVED, last_result="not_run", **body.model_dump())
    db.add(tc)
    db.commit()
    db.refresh(tc)
    return tc


@router.patch("/projects/{project_id}/test-cases/{tc_id}", response_model=TestCaseResponse)
def review_test(project_id: int, tc_id: int, body: TestCaseReview, user: User = Depends(get_current_active_user),
                db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    tc = _get_tc(db, project.id, tc_id)
    data = body.model_dump(exclude_unset=True)
    if "status" in data and data["status"]:
        tc.status = SuggestionStatus(data.pop("status"))
    for k, v in data.items():
        setattr(tc, k, v or None)
    db.commit()
    db.refresh(tc)
    return tc


@router.delete("/projects/{project_id}/test-cases/{tc_id}", status_code=204)
def delete_test(project_id: int, tc_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    db.delete(_get_tc(db, project.id, tc_id))
    db.commit()


@router.get("/projects/{project_id}/traceability")
def traceability(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Requirement → test case → latest execution evidence.

    A requirement is only 'verified' if it has ≥1 APPROVED test linked to a real
    test id whose latest sandbox result was 'passed'. Generated suggestions never count.
    """
    project = get_owned_project(project_id, user, db)
    last_run = (db.query(TestRun).filter(TestRun.project_id == project.id,
                                         TestRun.status.in_([TestStatus.PASSED, TestStatus.FAILED]))
                .order_by(TestRun.id.desc()).first())
    outcome = {r["nodeid"]: r["outcome"] for r in (last_run.results or [])} if last_run else {}
    rows = []
    for req in db.query(Requirement).filter(Requirement.project_id == project.id).order_by(Requirement.id).all():
        tests = []
        for tc in req.test_cases:
            res, evidence = "not_run", None
            if tc.linked_test_id and last_run:
                matched = [v for k, v in outcome.items() if k == tc.linked_test_id or k.startswith(tc.linked_test_id + "::")]
                if matched:
                    res = "failed" if any(m in ("failed", "error") for m in matched) else "passed"
                    evidence = f"Test run #{last_run.id}: {tc.linked_test_id} → {res}"
                else:
                    res, evidence = "not_found", f"{tc.linked_test_id} not present in test run #{last_run.id}"
            tests.append({"id": tc.id, "title": tc.title, "kind": tc.kind, "status": tc.status.value, "source": tc.source,
                          "linked_test_id": tc.linked_test_id, "execution": res, "evidence": evidence})
        approved = [t for t in tests if t["status"] == "approved"]
        if not tests:
            state = "no_tests"
        elif not approved:
            state = "suggestions_only"
        elif any(t["execution"] == "failed" for t in approved):
            state = "failing"
        elif any(t["execution"] == "passed" for t in approved):
            state = "verified_by_tests"
        else:
            state = "not_executed"
        rows.append({"requirement": {"id": req.id, "key": req.key, "title": req.title, "priority": req.priority},
                     "state": state, "tests": tests})
    return {"last_run_id": last_run.id if last_run else None, "rows": rows,
            "definitions": {"verified_by_tests": "≥1 approved test linked to a real test id passed in the latest run. "
                            "This shows test evidence, not proof that the requirement is fully covered.",
                            "suggestions_only": "Only unreviewed suggestions exist — not counted as coverage."}}
