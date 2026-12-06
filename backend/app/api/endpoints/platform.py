"""
Settings (AI provider preferences, account), dashboard, and reports.
"""
import html
import shutil
from datetime import datetime, timezone
from pathlib import Path

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project, require_superuser
from app.api.endpoints.analysis import latest_completed
from app.core.audit import audit
from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import ai_limiter
from app.models import (
    AnalysisJob, AuditEvent, GeneratedTestCase, ImprovementSuggestion, Project,
    Requirement, Scenario, TestCase, TestPlan, TestRun, User,
)
from app.schemas import AISettingsUpdate, SandboxRepairRequest, UserResponse, UserUpdate
from app.services import sandbox
from app.services.ai.providers import (
    AIError,
    FindingExplanation,
    PROVIDER_MODELS,
    available_providers,
    get_provider,
    parse_json_output,
)

router = APIRouter()


# ---------------------------------------------------------------- settings

@router.get("/settings/ai")
def get_ai_settings(user: User = Depends(get_current_active_user)):
    """Provider list with configured=true/false. Never returns keys."""
    try:
        active = get_provider(user.ai_provider, user.ai_model)
        active_label = active.source_label
    except AIError:
        active_label = None
    return {
        "preference": {"provider": user.ai_provider or "auto", "model": user.ai_model, "send_source": user.ai_send_source},
        "providers": [p.__dict__ for p in available_providers()],
        "provider_models": PROVIDER_MODELS,
        "active": active_label,
        "limits": {"timeout_seconds": settings.AI_TIMEOUT_SECONDS, "max_retries": settings.AI_MAX_RETRIES,
                   "max_input_chars": settings.AI_MAX_INPUT_CHARS, "max_output_tokens": settings.AI_MAX_OUTPUT_TOKENS},
        "data_sent": "Change descriptions, requirement text, finding titles/paths/lines and dependency-graph facts. "
                     "Secrets are redacted first. Raw source files are not sent. Provider retention is governed by the provider's policy.",
        "key_location": "API keys are configured only as server environment variables (OPENAI_API_KEY / ANTHROPIC_API_KEY).",
    }


@router.put("/settings/ai")
def update_ai_settings(body: AISettingsUpdate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    data = body.model_dump(exclude_unset=True)
    if "provider" in data:
        user.ai_provider = None if data["provider"] == "auto" else data["provider"]
    if "model" in data:
        user.ai_model = data["model"] or None
    if "send_source" in data:
        user.ai_send_source = bool(data["send_source"])
    db.commit()
    return get_ai_settings(user)


@router.post("/settings/ai/test")
def test_ai(user: User = Depends(get_current_active_user)):
    ai_limiter.check(f"ai:{user.id}")
    try:
        p = get_provider(user.ai_provider, user.ai_model)
    except AIError as e:
        return {"ok": False, "provider": None, "error": str(e), "kind": e.kind}
    if getattr(p, "id", None) == "local":
        return {"ok": True, "provider": p.source_label,
                "message": "Local AI Engine is active offline (no external AI call was made)."}
    try:
        raw = p.complete_json('Return {"summary": "ok", "top_priorities": []} exactly.')
        parse_json_output(raw, FindingExplanation)
        return {"ok": True, "provider": p.source_label, "message": "Live call succeeded and output passed schema validation."}
    except AIError as e:
        return {"ok": False, "provider": p.source_label, "error": str(e), "kind": e.kind}


@router.patch("/account", response_model=UserResponse)
def update_account(body: UserUpdate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if body.full_name is not None:
        user.full_name = body.full_name
    db.commit()
    db.refresh(user)
    return user


@router.delete("/account", status_code=204)
def delete_account(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Delete user, all projects, analyses, runs and uploaded files."""
    root = Path(settings.UPLOAD_STORAGE_PATH).resolve() / str(user.id)
    db.delete(user)
    db.commit()
    shutil.rmtree(root, ignore_errors=True)


@router.get("/system/status")
def system_status(user: User = Depends(get_current_active_user)):
    try:
        p = get_provider(user.ai_provider, user.ai_model)
        ai = {"label": p.source_label}
    except AIError:
        ai = {"label": None}
    return {"ai": ai, "sandbox": sandbox.sandbox_status(), "git_integration": settings.GIT_INTEGRATION_ENABLED,
            "environment": settings.ENVIRONMENT}


@router.get("/system/sandbox/diagnostics")
def sandbox_diagnostics(
    project_id: Optional[int] = Query(default=None, ge=1),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    repo_path: Optional[Path] = None
    if project_id is not None:
        project = get_owned_project(project_id, user, db)
        if project.repository_path:
            repo_path = Path(project.repository_path)
    return sandbox.run_diagnostics(repo_path)


@router.post("/system/sandbox/repair", status_code=202)
def start_sandbox_repair(
    body: SandboxRepairRequest = SandboxRepairRequest(),
    user: User = Depends(require_superuser),
    db: Session = Depends(get_db),
):
    repo_path: Optional[Path] = None
    if body.project_id is not None:
        project = get_owned_project(body.project_id, user, db)
        if project.repository_path:
            repo_path = Path(project.repository_path)
    try:
        job = sandbox.start_repair_job(
            user_id=user.id,
            username=user.username,
            include_node=body.include_node,
            project_repo_path=repo_path,
        )
    except sandbox.RepairConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    audit(db, user.id, "sandbox.repair.requested", body.project_id, {"job_id": job["job_id"], "include_node": body.include_node})
    return job


@router.get("/system/sandbox/repair")
def latest_sandbox_repair(user: User = Depends(require_superuser)):
    job = sandbox.get_latest_repair_job()
    return {"job": job}


@router.get("/system/sandbox/repair/{job_id}")
def get_sandbox_repair_status(job_id: str, user: User = Depends(require_superuser)):
    job = sandbox.get_repair_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Sandbox repair job not found")
    return job


# ---------------------------------------------------------------- dashboard

def _compute_health_score(metrics: dict | None) -> float | None:
    if not metrics:
        return None
    sev = metrics.get("findings_by_severity") or {}
    files = max(1, int(metrics.get("files_analyzed") or 1))
    weighted = (
        sev.get("critical", 0) * 12.0
        + sev.get("high", 0) * 6.0
        + sev.get("medium", 0) * 2.5
        + sev.get("low", 0) * 0.8
        + sev.get("info", 0) * 0.2
    )
    return round(max(0.0, min(100.0, 100.0 - (weighted / files) * 10.0)), 1)


def _dashboard_data(db: Session, project: Project) -> dict:
    from sqlalchemy import func as sa_func
    from sqlalchemy.orm import load_only
    from app.api.endpoints.analysis import queue_initial_analysis
    from app.services.indexer import initialize_project_source

    # Ensure repositories are indexed with line stats & extensions
    if project.has_repository and (not project.source_metadata or "total_lines" not in project.source_metadata):
        initialize_project_source(project, Path(project.repository_path))
        if latest_completed(db, project) is not None and project.lifecycle_status == "ready_for_analysis":
            project.lifecycle_status = "analyzed"
        db.commit()

    job = latest_completed(db, project)
    latest_any = (
        db.query(AnalysisJob.id, AnalysisJob.status, AnalysisJob.error_message, AnalysisJob.completed_at)
        .filter(AnalysisJob.project_id == project.id)
        .order_by(AnalysisJob.id.desc())
        .first()
    )
    if project.has_repository and latest_any is None and (project.source_metadata or {}).get("supported_files", 0) > 0:
        queued = queue_initial_analysis(db, project, project.owner_id)
        if queued is not None:
            latest_any = (
                db.query(AnalysisJob.id, AnalysisJob.status, AnalysisJob.error_message, AnalysisJob.completed_at)
                .filter(AnalysisJob.id == queued.id)
                .first()
            )
    runs = db.query(TestRun).filter(TestRun.project_id == project.id).order_by(TestRun.id.desc()).limit(20).all()
    history = (
        db.query(AnalysisJob)
        .options(load_only(AnalysisJob.id, AnalysisJob.completed_at, AnalysisJob.metrics))
        .filter(AnalysisJob.project_id == project.id, AnalysisJob.metrics.isnot(None))
        .order_by(AnalysisJob.id)
        .limit(30)
        .all()
    )
    from sqlalchemy import select
    agg_row = db.execute(
        select(
            select(sa_func.count(Requirement.id)).where(Requirement.project_id == project.id).scalar_subquery(),
            select(sa_func.count(TestCase.id)).select_from(TestCase).join(Requirement, TestCase.requirement_id == Requirement.id).where(Requirement.project_id == project.id).scalar_subquery(),
            select(sa_func.count(TestCase.id)).select_from(TestCase).join(Requirement, TestCase.requirement_id == Requirement.id).where(Requirement.project_id == project.id, TestCase.status == "APPROVED").scalar_subquery(),
            select(sa_func.count(Scenario.id)).where(Scenario.project_id == project.id).scalar_subquery(),
            select(ImprovementSuggestion.health_score).where(ImprovementSuggestion.project_id == project.id, ImprovementSuggestion.health_score.isnot(None)).order_by(ImprovementSuggestion.id.desc()).limit(1).scalar_subquery(),
            select(sa_func.count(TestPlan.id)).where(TestPlan.project_id == project.id).scalar_subquery(),
            select(sa_func.count(GeneratedTestCase.id)).where(GeneratedTestCase.project_id == project.id).scalar_subquery(),
            select(sa_func.count(GeneratedTestCase.id)).where(GeneratedTestCase.project_id == project.id, GeneratedTestCase.review_status == "approved").scalar_subquery(),
            select(TestPlan.status).where(TestPlan.project_id == project.id).order_by(TestPlan.id.desc()).limit(1).scalar_subquery(),
        )
    ).one()
    req_count = agg_row[0] or 0
    n_tests = agg_row[1] or 0
    n_approved = agg_row[2] or 0
    scenarios = agg_row[3] or 0
    latest_health = agg_row[4]
    tp_count = agg_row[5] or 0
    tp_cases_total = agg_row[6] or 0
    tp_cases_approved = agg_row[7] or 0
    latest_tp_status = agg_row[8]

    imp_rows = (
        db.query(ImprovementSuggestion.status, sa_func.count(ImprovementSuggestion.id))
        .filter(ImprovementSuggestion.project_id == project.id)
        .group_by(ImprovementSuggestion.status)
        .all()
    )
    imp_by_status = {st: cnt for st, cnt in imp_rows}
    imp_total = sum(imp_by_status.values())

    return {
        "project": {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "has_repository": project.has_repository,
            "source_status": project.source_status,
            "lifecycle_status": project.lifecycle_status,
            "lifecycle_error": project.lifecycle_error,
            "repository_type": project.repository_type,
            "repository_url": project.repository_url,
            "repo_owner": project.repo_owner,
            "repo_name": project.repo_name,
            "branch": project.repository_branch,
            "commit": project.repository_commit,
            "last_synced_commit": project.last_synced_commit,
            "last_synced_at": project.last_synced_at,
            "sync_status": project.sync_status,
            "sync_error": project.sync_error,
            "remote_commit": project.remote_commit,
            "reanalysis_required": project.reanalysis_required,
            "last_indexed_at": project.last_indexed_at,
            "updated_at": project.updated_at,
        },
        "source_metadata": project.source_metadata,
        "latest_analysis": None if not job else {
            "id": job.id,
            "status": job.status.value,
            "completed_at": job.completed_at,
            "source_commit": job.source_commit,
            "metrics": job.metrics,
            "summary": job.summary,
            "ai_summary": job.ai_summary,
            "ai_source": job.ai_source,
            "top_findings": (job.findings or [])[:8],  # already sorted worst-first
            "coverage": {k: v for k, v in (job.coverage or {}).items() if k != "files"},
        },
        "latest_analysis_attempt": None if not latest_any else {
            "id": latest_any.id,
            "status": getattr(latest_any.status, "value", latest_any.status),
            "error_message": latest_any.error_message,
            "completed_at": latest_any.completed_at,
        },
        "analysis_history": [
            {
                "id": h.id,
                "at": h.completed_at,
                "files_analyzed": (h.metrics or {}).get("files_analyzed", 0),
                "total_lines": (h.metrics or {}).get("total_lines", 0),
                "graph_nodes": (h.metrics or {}).get("graph_nodes", 0),
                "graph_edges": (h.metrics or {}).get("graph_edges", 0),
                "external_packages": (h.metrics or {}).get("external_packages", 0),
                "findings_by_category": (h.metrics or {}).get("findings_by_category", {}),
                "total_findings": sum((h.metrics or {}).get("findings_by_severity", {}).values()),
                "health_score": _compute_health_score(h.metrics),
                **(h.metrics or {}).get("findings_by_severity", {}),
            }
            for h in history
        ],
        "health_score": latest_health if latest_health is not None else (_compute_health_score(job.metrics) if job else None),
        "improvements": {
            "total": imp_total,
            "by_status": imp_by_status,
            "latest_health_score": latest_health,
        },
        "test_plans": {
            "count": tp_count,
            "cases_count": tp_cases_total,
            "approved_cases_count": tp_cases_approved,
            "latest_status": latest_tp_status,
        },
        "test_runs": [{"id": r.id, "status": r.status.value, "framework": r.framework, "passed": r.tests_passed,
                       "failed": r.tests_failed, "total": r.tests_total, "duration": r.duration_seconds,
                       "source_commit": r.source_commit, "at": r.completed_at or r.created_at} for r in runs],
        "requirements": {"count": req_count, "test_cases": n_tests, "approved_tests": n_approved},
        "scenario_count": scenarios,
    }


@router.get("/projects/{project_id}/dashboard")
def dashboard(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return _dashboard_data(db, get_owned_project(project_id, user, db))


@router.get("/projects/{project_id}/audit")
def audit_log(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    ev = (db.query(AuditEvent).filter(AuditEvent.project_id == project.id, AuditEvent.user_id == user.id)
          .order_by(AuditEvent.id.desc()).limit(100).all())
    return [{"id": e.id, "action": e.action, "details": e.details, "at": e.created_at} for e in ev]


# ------------------------------------------------------------------ report

@router.get("/projects/{project_id}/report", response_class=HTMLResponse)
def report(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Self-contained HTML report. Every dynamic value is HTML-escaped."""
    project = get_owned_project(project_id, user, db)
    d = _dashboard_data(db, project)
    e = html.escape
    la = d["latest_analysis"]
    rows = ""
    if la:
        job = db.get(AnalysisJob, la["id"])
        for f in (job.findings or [])[:300]:
            loc = e(f["file_path"]) + (f":{f['line_start']}" if f.get("line_start") else "")
            rows += (f"<tr><td class='sev {e(f['severity'])}'>{e(f['severity'])}</td><td>{e(f['title'])}</td><td><code>{loc}</code></td>"
                     f"<td>{e(f['category'])}</td><td>{e(f['provenance']['detection'])} · {f['confidence']:.0%}</td><td>{e(f['recommendation'])}</td></tr>")
    runs = "".join(f"<tr><td>#{r['id']}</td><td>{e(r['status'])}</td><td>{e(r['framework'])}</td><td>{r['passed'] if r['passed'] is not None else '—'}/{r['total'] if r['total'] is not None else '—'}</td><td>{r['duration'] if r['duration'] is not None else '—'}</td></tr>" for r in d["test_runs"])
    sc = db.query(Scenario).filter(Scenario.project_id == project.id).order_by(Scenario.id.desc()).limit(15).all()
    scen = "".join(f"<tr><td>{e(s.title)}</td><td>{e(s.change_description[:120])}</td><td>{s.complexity:.1f}</td><td>{s.risk:.1f}</td><td>{s.confidence:.0%}</td><td>{e(s.source)}</td></tr>" for s in sc)
    m = (la or {}).get("metrics") or {}
    body = f"""<!doctype html><html><head><meta charset="utf-8"><title>PROJECT ORACLE report — {e(project.name)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;color:#111;padding:0 1rem}}h1{{color:#4c1d95}}
table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:13px}}td,th{{border:1px solid #ddd;padding:6px;text-align:left;vertical-align:top}}
th{{background:#f3f4f6}}.sev{{font-weight:600;text-transform:uppercase}}.critical{{color:#b91c1c}}.high{{color:#c2410c}}.medium{{color:#a16207}}
.note{{color:#555;font-size:13px}}code{{font-size:12px}}</style></head><body>
<h1>PROJECT ORACLE — {e(project.name)}</h1>
<p class="note">Generated {datetime.now(timezone.utc).isoformat(timespec='seconds')} UTC. Findings come from deterministic static analysis
(Python: AST; JS/TS/Java: heuristic). Scenario scores are estimates/hypotheses, not guarantees. Test results are measured outcomes of sandbox runs.</p>
<h2>Summary</h2><p>{e((la or {}).get('summary') or 'No analysis has been run.')}</p>
<p>Files analyzed: {m.get('files_analyzed', '—')} · Lines: {m.get('total_lines', '—')} · Graph: {m.get('graph_nodes', '—')} nodes / {m.get('graph_edges', '—')} edges</p>
<h3>AI summary <small>({e((la or {}).get('ai_source') or 'none')})</small></h3><pre style="white-space:pre-wrap">{e((la or {}).get('ai_summary') or '—')}</pre>
<h2>Findings</h2><table><tr><th>Severity</th><th>Title</th><th>Location</th><th>Category</th><th>Detection · confidence</th><th>Recommendation</th></tr>{rows or '<tr><td colspan=6>None</td></tr>'}</table>
<h2>Test runs</h2><table><tr><th>Run</th><th>Status</th><th>Framework</th><th>Passed/Total</th><th>Duration (s)</th></tr>{runs or '<tr><td colspan=5>None</td></tr>'}</table>
<h2>Scenarios (hypotheses)</h2><table><tr><th>Title</th><th>Change</th><th>Complexity /10</th><th>Risk /10</th><th>Confidence</th><th>Source</th></tr>{scen or '<tr><td colspan=6>None</td></tr>'}</table>
<h2>Requirements</h2><p>{d['requirements']['count']} requirements, {d['requirements']['test_cases']} test cases ({d['requirements']['approved_tests']} approved).</p>
</body></html>"""
    return HTMLResponse(body, headers={"Content-Disposition": f'attachment; filename="oracle-report-{project.id}.html"',
                                       "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'"})
