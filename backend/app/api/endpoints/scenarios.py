"""
Change Multiverse: scenario generation & comparison.
"""
import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.api.endpoints.analysis import latest_completed
from app.core.audit import audit
from app.core.database import get_db
from app.core.rate_limit import ai_limiter
from app.models import Scenario, User
from app.schemas import ScenarioBatchResponse, ScenarioRequest, ScenarioResponse
from app.services.ai.features import generate_scenarios
from app.services.ai.providers import AIError, get_provider

router = APIRouter()


@router.post("/projects/{project_id}/scenarios", response_model=ScenarioBatchResponse, status_code=201)
def create_scenarios(project_id: int, body: ScenarioRequest, user: User = Depends(get_current_active_user),
                     db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    ai_limiter.check(f"ai:{user.id}")
    job = latest_completed(db, project)
    try:
        provider = get_provider(user.ai_provider, user.ai_model)
        result, files = generate_scenarios(provider, body.change_description, job.graph if job else None)
    except AIError as e:
        raise HTTPException(status_code=502 if e.kind != "unavailable" else 503,
                            detail=f"Scenario generation failed: {e} ({e.kind}). No scenarios were saved.") from None
    evidence = {f["path"]: f["evidence"] for f in files}
    batch = uuid.uuid4().hex
    rows = []
    for s in result.scenarios:
        row = Scenario(
            project_id=project.id, batch_id=batch, change_description=body.change_description, title=s.title,
            approach=s.approach, complexity=s.complexity, risk=s.risk, maintainability=s.maintainability,
            performance_impact=s.performance_impact, effort_hours_low=s.effort_hours_low, effort_hours_high=s.effort_hours_high,
            pros=s.pros, cons=s.cons, assumptions=s.assumptions, test_impact=s.test_impact,
            affected_files=[{"path": p, "evidence": evidence.get(p, "suggested by model; path verified to exist")} for p in s.affected_files],
            confidence=s.confidence, confidence_reason=s.confidence_reason, source=provider.source_label,
        )
        db.add(row)
        rows.append(row)
    db.commit()
    for r in rows:
        db.refresh(r)
    reason = result.fewer_than_three_reason
    if len(rows) < 3 and not reason:
        reason = "The model returned fewer than three approaches without giving a reason."
    if job is None:
        reason = ((reason + " ") if reason else "") + "No analysis has been run, so affected files could not be estimated."
    audit(db, user.id, "scenario.generate", project.id, {"batch": batch, "source": provider.source_label})
    return ScenarioBatchResponse(batch_id=batch, source=provider.source_label, is_demo=provider.is_demo,
                                 fewer_than_three_reason=reason, scenarios=rows)


@router.get("/projects/{project_id}/scenarios", response_model=List[ScenarioResponse])
def list_scenarios(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    return db.query(Scenario).filter(Scenario.project_id == project.id).order_by(Scenario.id.desc()).limit(200).all()


@router.delete("/projects/{project_id}/scenarios/{batch_id}", status_code=204)
def delete_batch(project_id: int, batch_id: str, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    n = db.query(Scenario).filter(Scenario.project_id == project.id, Scenario.batch_id == batch_id).delete()
    if not n:
        raise HTTPException(status_code=404, detail="Scenario batch not found")
    db.commit()
