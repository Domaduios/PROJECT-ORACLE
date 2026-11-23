"""
Settings (AI provider preferences, account), dashboard, reports, demo seeding.
"""
import html
import shutil
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.api.endpoints.analysis import latest_completed
from app.core.audit import audit
from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import ai_limiter
from app.models import AnalysisJob, AuditEvent, Project, Requirement, Scenario, TestRun, User
from app.schemas import AISettingsUpdate, UserResponse, UserUpdate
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
SAMPLE_REPO = Path(__file__).resolve().parents[3] / "sample_repos" / "demo-shop"


# ---------------------------------------------------------------- settings

@router.get("/settings/ai")
def get_ai_settings(user: User = Depends(get_current_active_user)):
    """Provider list with configured=true/false. Never returns keys."""
    try:
        active = get_provider(user.ai_provider, user.ai_model)
        active_label, active_demo = active.source_label, active.is_demo
    except AIError:
        active_label, active_demo = None, False
    return {
        "preference": {"provider": user.ai_provider or "auto", "model": user.ai_model, "send_source": user.ai_send_source},
        "providers": [p.__dict__ for p in available_providers()],
        "provider_models": PROVIDER_MODELS,
        "active": active_label, "active_is_demo": active_demo,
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
    if p.is_demo:
        return {"ok": True, "provider": "demo", "is_demo": True,
                "message": "Demo mode is active. No external AI call was made."}
    try:
        raw = p.complete_json('Return {"summary": "ok", "top_priorities": []} exactly.')
        parse_json_output(raw, FindingExplanation)
        return {"ok": True, "provider": p.source_label, "is_demo": False, "message": "Live call succeeded and output passed schema validation."}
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
        ai = {"label": p.source_label, "is_demo": p.is_demo}
    except AIError:
        ai = {"label": None, "is_demo": False}
    return {"ai": ai, "sandbox": sandbox.sandbox_status(), "git_integration": settings.GIT_INTEGRATION_ENABLED,
            "environment": settings.ENVIRONMENT}


# ---------------------------------------------------------------- dashboard

def _dashboard_data(db: Session, project: Project) -> dict:
    job = latest_completed(db, project)
    runs = db.query(TestRun).filter(TestRun.project_id == project.id).order_by(TestRun.id.desc()).limit(20).all()
    history = (db.query(AnalysisJob).filter(AnalysisJob.project_id == project.id, AnalysisJob.metrics.isnot(None))
               .order_by(AnalysisJob.id).limit(30).all())
    reqs = db.query(Requirement).filter(Requirement.project_id == project.id).all()
    n_tests = sum(len(r.test_cases) for r in reqs)
    n_approved = sum(1 for r in reqs for t in r.test_cases if t.status.value == "approved")
    scenarios = db.query(Scenario).filter(Scenario.project_id == project.id).count()
    return {
        "project": {"id": project.id, "name": project.name, "is_demo": project.is_demo,
                    "repository_type": project.repository_type, "repository_url": project.repository_url,
                    "branch": project.repository_branch, "commit": project.repository_commit},
        "latest_analysis": None if not job else {
            "id": job.id, "completed_at": job.completed_at, "metrics": job.metrics, "summary": job.summary,
            "ai_summary": job.ai_summary, "ai_source": job.ai_source,
            "top_findings": (job.findings or [])[:8],  # already sorted worst-first
            "coverage": {k: v for k, v in (job.coverage or {}).items() if k != "files"},
        },
        "analysis_history": [{"id": h.id, "at": h.completed_at, **(h.metrics or {}).get("findings_by_severity", {})} for h in history],
        "test_runs": [{"id": r.id, "status": r.status.value, "framework": r.framework, "passed": r.tests_passed,
                       "failed": r.tests_failed, "total": r.tests_total, "duration": r.duration_seconds,
                       "at": r.completed_at or r.created_at} for r in runs],
        "requirements": {"count": len(reqs), "test_cases": n_tests, "approved_tests": n_approved},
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
    demo = "<p class='demo'>DEMO PROJECT — contains seeded sample content.</p>" if project.is_demo else ""
    m = (la or {}).get("metrics") or {}
    body = f"""<!doctype html><html><head><meta charset="utf-8"><title>PROJECT ORACLE report — {e(project.name)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;color:#111;padding:0 1rem}}h1{{color:#4c1d95}}
table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:13px}}td,th{{border:1px solid #ddd;padding:6px;text-align:left;vertical-align:top}}
th{{background:#f3f4f6}}.sev{{font-weight:600;text-transform:uppercase}}.critical{{color:#b91c1c}}.high{{color:#c2410c}}.medium{{color:#a16207}}
.demo{{background:#fef3c7;padding:.5rem 1rem;border-radius:6px}}.note{{color:#555;font-size:13px}}code{{font-size:12px}}</style></head><body>
<h1>PROJECT ORACLE — {e(project.name)}</h1>{demo}
<p class="note">Generated {datetime.now(timezone.utc).isoformat(timespec='seconds')} UTC. Findings come from deterministic static analysis
(Python: AST; JS/TS/Java: heuristic). Scenario scores are estimates/hypotheses, not guarantees. Test results are measured outcomes of sandbox runs.</p>
<h2>Summary</h2><p>{e((la or {}).get('summary') or 'No analysis has been run.')}</p>
<p>Files analyzed: {m.get('files_analyzed', '—')} · Lines: {m.get('total_lines', '—')} · Graph: {m.get('graph_nodes', '—')} nodes / {m.get('graph_edges', '—')} edges</p>
<h3>AI / demo summary <small>({e((la or {}).get('ai_source') or 'none')})</small></h3><pre style="white-space:pre-wrap">{e((la or {}).get('ai_summary') or '—')}</pre>
<h2>Findings</h2><table><tr><th>Severity</th><th>Title</th><th>Location</th><th>Category</th><th>Detection · confidence</th><th>Recommendation</th></tr>{rows or '<tr><td colspan=6>None</td></tr>'}</table>
<h2>Test runs</h2><table><tr><th>Run</th><th>Status</th><th>Framework</th><th>Passed/Total</th><th>Duration (s)</th></tr>{runs or '<tr><td colspan=5>None</td></tr>'}</table>
<h2>Scenarios (hypotheses)</h2><table><tr><th>Title</th><th>Change</th><th>Complexity /10</th><th>Risk /10</th><th>Confidence</th><th>Source</th></tr>{scen or '<tr><td colspan=6>None</td></tr>'}</table>
<h2>Requirements</h2><p>{d['requirements']['count']} requirements, {d['requirements']['test_cases']} test cases ({d['requirements']['approved_tests']} approved).</p>
</body></html>"""
    return HTMLResponse(body, headers={"Content-Disposition": f'attachment; filename="oracle-report-{project.id}.html"',
                                       "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'"})


# -------------------------------------------------------------------- demo

@router.post("/demo/project", status_code=201)
def create_demo_project(user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Create an isolated, clearly-labelled demo project in the caller's own account."""
    if not settings.DEMO_MODE_ENABLED:
        raise HTTPException(status_code=403, detail="Demo mode is disabled")
    if not SAMPLE_REPO.is_dir():
        raise HTTPException(status_code=500, detail="Sample repository missing from deployment")
    project = Project(name="Demo Shop (sample)", description="DEMO CONTENT: seeded sample repository with intentional issues.",
                      owner_id=user.id, is_demo=True, repository_type="demo")
    db.add(project)
    db.commit()
    dest = Path(settings.UPLOAD_STORAGE_PATH).resolve() / str(user.id) / str(project.id) / "repo"
    shutil.copytree(SAMPLE_REPO, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    project.repository_path = str(dest)
    db.add_all([
        Requirement(project_id=project.id, key="REQ-1", title="Coupon WELCOME10 gives 10% off", priority="high",
                    description="Customers entering WELCOME10 at checkout get 10% off the pre-tax subtotal.",
                    acceptance_criteria="Discount applied before tax\nUnknown coupons give no discount\nTotal is rounded to whole cents"),
        Requirement(project_id=project.id, key="REQ-2", title="Product search must be injection-safe", priority="critical",
                    description="Searching products by name must not allow SQL injection.",
                    acceptance_criteria="Names with quotes are treated literally\nNo SQL errors leak to users"),
    ])
    db.commit()
    db.refresh(project)
    audit(db, user.id, "demo.create", project.id)
    return {"id": project.id, "name": project.name, "is_demo": True}
