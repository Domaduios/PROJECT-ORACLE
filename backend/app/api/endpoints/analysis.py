"""
Analysis, dependency graph and impact endpoints.
"""
import ast
import difflib
import logging
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.core.audit import audit
from app.core.database import SessionLocal, get_db
from app.core.rate_limit import ai_limiter
from app.models import AnalysisJob, AppliedFix, ImprovementSuggestion, JobStatus, Project, User
from app.schemas import (
    AnalysisJobResponse,
    AnalysisJobSummary,
    ImprovementSuggestionResponse,
    ImprovementSuggestionStatusUpdate,
)
from app.services.ai.features import explain_findings, generate_fix, generate_improvements, validate_patch
from app.services.ai.providers import AIError, get_provider
from app.services.analyzer import analyze_repository, impact_set

router = APIRouter()
logger = logging.getLogger("oracle.analysis")

_FIX_JOBS_LOCK = threading.Lock()
_FIX_JOBS: dict[str, dict] = {}


def _build_fix_payload(finding: dict, file_path: str, file_content: str, fix_result: dict) -> dict:
    fixed_content = fix_result["fixed_content"]
    safety = fix_result.get("safety") or validate_patch(file_content, fixed_content, file_path, finding)
    syntax_warning = next((w for w in safety.get("warnings", []) if "syntax" in w.lower()), None)
    diff = list(difflib.unified_diff(
        file_content.splitlines(keepends=True),
        fixed_content.splitlines(keepends=True),
        fromfile=f"a/{file_path}",
        tofile=f"b/{file_path}",
        lineterm="",
    ))
    return {
        "finding": finding,
        "original_content": file_content,
        "fixed_content": fixed_content,
        "diff": "\n".join(diff),
        "explanation": fix_result["explanation"],
        "confidence": fix_result["confidence"],
        "source": fix_result.get("source", "unknown"),
        "file_path": file_path,
        "syntax_warning": syntax_warning,
        "safety": safety,
    }


def latest_completed(db: Session, project: Project) -> AnalysisJob | None:
    return (
        db.query(AnalysisJob)
        .filter(AnalysisJob.project_id == project.id, AnalysisJob.status == JobStatus.COMPLETED)
        .order_by(AnalysisJob.id.desc())
        .first()
    )


def _run_analysis_core(db: Session, project: Project, job: AnalysisJob, ai_provider: str | None = None, ai_model: str | None = None) -> AnalysisJob:
    """Execute deterministic static analysis + optional AI summary for `job` and persist results."""
    try:
        job.status = JobStatus.RUNNING
        job.started_at = job.started_at or datetime.now(timezone.utc)
        project.lifecycle_status = "analyzing"
        project.lifecycle_error = None
        db.commit()

        result = analyze_repository(Path(project.repository_path))
        job.findings = result["findings"]
        job.metrics = result["metrics"]
        job.graph = result["graph"]
        job.coverage = {**result["coverage"], "files": result["files"]}
        sev = result["metrics"]["findings_by_severity"]
        summary_parts = ", ".join(f"{v} {k}" for k, v in sev.items() if v)
        job.summary = f"Static analysis of {result['metrics']['files_analyzed']} files: " + (summary_parts or "0 findings")
        # AI summary is optional; failure never fails the deterministic analysis.
        try:
            provider = get_provider(ai_provider, ai_model)
            exp = explain_findings(provider, result["findings"], result["metrics"])
            job.ai_summary = exp.summary + ("\n\nPriorities:\n- " + "\n- ".join(exp.top_priorities) if exp.top_priorities else "")
            job.ai_source = provider.source_label
        except Exception:
            from app.services.ai.local_engine import LocalAIProvider, local_explain_findings
            local_p = LocalAIProvider()
            exp = local_explain_findings(result["findings"], result["metrics"])
            job.ai_summary = exp.summary + ("\n\nPriorities:\n- " + "\n- ".join(exp.top_priorities) if exp.top_priorities else "")
            job.ai_source = local_p.source_label
        job.status = JobStatus.COMPLETED
        project.lifecycle_status = "analyzed"
        project.lifecycle_error = None
        project.reanalysis_required = False
    except Exception as e:
        import traceback
        job.status = JobStatus.FAILED
        error_detail = str(e)
        job.error_message = f"Analysis failed: {error_detail}"
        project.lifecycle_status = "analysis_failed"
        project.lifecycle_error = job.error_message
        logger.error(f"Analysis failed for project {project.id}: {traceback.format_exc()}")
    job.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(job)
    return job


def queue_initial_analysis(db: Session, project: Project, user_id: int) -> AnalysisJob | None:
    """Queue a background initial analysis if the project has supported files and no active job."""
    if not project.has_repository:
        return None
    if (project.source_metadata or {}).get("supported_files", 0) <= 0:
        return None
    active = (
        db.query(AnalysisJob.id)
        .filter(AnalysisJob.project_id == project.id, AnalysisJob.status.in_([JobStatus.PENDING, JobStatus.RUNNING]))
        .first()
    )
    if active:
        return None

    job = AnalysisJob(
        project_id=project.id,
        status=JobStatus.PENDING,
        source_commit=project.repository_commit,
    )
    project.lifecycle_status = "analyzing"
    project.lifecycle_error = None
    db.add(job)
    db.commit()
    db.refresh(job)

    from app.core.config import settings as _cfg
    if _cfg.ENVIRONMENT == "test":
        return job

    import threading
    job_id = job.id
    proj_id = project.id

    def _bg_worker():
        with SessionLocal() as bg_db:
            bg_job = bg_db.get(AnalysisJob, job_id)
            bg_proj = bg_db.get(Project, proj_id)
            bg_user = bg_db.get(User, user_id)
            if not bg_job or not bg_proj or not bg_proj.has_repository:
                return
            _run_analysis_core(
                bg_db,
                bg_proj,
                bg_job,
                ai_provider=bg_user.ai_provider if bg_user else None,
                ai_model=bg_user.ai_model if bg_user else None,
            )
            audit(bg_db, user_id, "analysis.auto_run", bg_proj.id, {"job": bg_job.id, "status": bg_job.status.value})

    threading.Thread(target=_bg_worker, name=f"auto-analysis-{proj_id}", daemon=True).start()
    return job


@router.post("/projects/{project_id}/analyses", response_model=AnalysisJobResponse, status_code=201)
def run_analysis(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    if not project.repository_path or not Path(project.repository_path).is_dir():
        raise HTTPException(status_code=400, detail="Upload or connect a repository first")
    ai_limiter.check(f"analysis:{user.id}")
    job = AnalysisJob(
        project_id=project.id,
        status=JobStatus.RUNNING,
        source_commit=project.repository_commit,
        started_at=datetime.now(timezone.utc),
    )
    db.add(job)
    db.commit()
    _run_analysis_core(db, project, job, ai_provider=user.ai_provider, ai_model=user.ai_model)
    audit(db, user.id, "analysis.run", project.id, {"job": job.id, "status": job.status.value})
    return job


@router.get("/projects/{project_id}/analyses", response_model=List[AnalysisJobSummary])
def list_analyses(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    return db.query(AnalysisJob).filter(AnalysisJob.project_id == project.id).order_by(AnalysisJob.id.desc()).limit(50).all()


@router.get("/projects/{project_id}/analyses/{job_id}", response_model=AnalysisJobResponse)
def get_analysis(project_id: int, job_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id, AnalysisJob.project_id == project.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return job


@router.get("/projects/{project_id}/graph")
def get_graph(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    job = latest_completed(db, project)
    if not job:
        return {"analysis_id": None, "nodes": [], "edges": []}
    return {"analysis_id": job.id, **(job.graph or {"nodes": [], "edges": []})}


@router.get("/projects/{project_id}/impact")
def get_impact(project_id: int, path: str = Query(..., max_length=500), user: User = Depends(get_current_active_user),
               db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    job = latest_completed(db, project)
    if not job or not job.graph:
        raise HTTPException(status_code=404, detail="Run an analysis first")
    if path not in {n["id"] for n in job.graph["nodes"]}:
        raise HTTPException(status_code=404, detail="Unknown file")
    return {"path": path, "affected": impact_set(job.graph, path),
            "note": "Files that import this file directly or transitively (static imports only)."}


@router.post("/projects/{project_id}/analyses/{job_id}/fix/{finding_index}")
def generate_auto_fix(
    project_id: int,
    job_id: int,
    finding_index: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate an AI-powered fix for a specific finding."""
    project = get_owned_project(project_id, user, db)
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id, AnalysisJob.project_id == project.id).first()

    if not job or job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=404, detail="Analysis not found or not completed")

    if not job.findings or finding_index >= len(job.findings):
        raise HTTPException(status_code=404, detail="Finding not found")

    finding = job.findings[finding_index]
    file_path = finding.get("file_path")

    if not file_path:
        raise HTTPException(status_code=400, detail="Finding has no file path")

    full_path = _safe_repo_file(project, file_path)
    try:
        file_content = full_path.read_text(encoding="utf-8")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not read file: {e}")

    ai_limiter.check(f"fix:{user.id}")

    try:
        provider = get_provider(user.ai_provider, user.ai_model)
        fix_result = generate_fix(provider, finding, file_content)
        payload = _build_fix_payload(finding, file_path, file_content, fix_result)
        audit(db, user.id, "analysis.generate_fix", project.id, {
            "job": job.id,
            "finding_index": finding_index,
            "file": file_path
        })
        return payload
    except AIError as e:
        raise HTTPException(status_code=502, detail=f"AI fix generation failed: {e}")


@router.post("/projects/{project_id}/analyses/{job_id}/fix/{finding_index}/start", status_code=202)
def start_async_fix(
    project_id: int,
    job_id: int,
    finding_index: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Start an asynchronous AI fix generation job so the UI never hangs or times out."""
    project = get_owned_project(project_id, user, db)
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id, AnalysisJob.project_id == project.id).first()
    if not job or job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=404, detail="Analysis not found or not completed")
    if not job.findings or not 0 <= finding_index < len(job.findings):
        raise HTTPException(status_code=404, detail="Finding not found")
    finding = job.findings[finding_index]
    file_path = finding.get("file_path")
    if not file_path:
        raise HTTPException(status_code=400, detail="Finding has no file path")
    full_path = _safe_repo_file(project, file_path)
    try:
        file_content = full_path.read_text(encoding="utf-8")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not read file: {e}")

    ai_limiter.check(f"fix:{user.id}")

    task_id = uuid.uuid4().hex
    ai_prov, ai_mod = user.ai_provider, user.ai_model
    with _FIX_JOBS_LOCK:
        # Keep map bounded
        if len(_FIX_JOBS) > 200:
            for k in list(_FIX_JOBS.keys())[:50]:
                _FIX_JOBS.pop(k, None)
        _FIX_JOBS[task_id] = {
            "task_id": task_id,
            "user_id": user.id,
            "project_id": project.id,
            "job_id": job.id,
            "finding_index": finding_index,
            "status": "queued",
            "stage": "Preparing request…",
            "result": None,
            "error": None,
            "cancelled": False,
        }

    def _worker():
        with _FIX_JOBS_LOCK:
            entry = _FIX_JOBS.get(task_id)
            if not entry or entry["cancelled"]:
                return
            entry["status"] = "running"
            entry["stage"] = "Generating patch with AI…"
        try:
            provider = get_provider(ai_prov, ai_mod)
            fix_result = generate_fix(provider, finding, file_content)
            with _FIX_JOBS_LOCK:
                entry = _FIX_JOBS.get(task_id)
                if not entry or entry["cancelled"]:
                    return
                entry["stage"] = "Validating patch & building diff…"
            payload = _build_fix_payload(finding, file_path, file_content, fix_result)
            with SessionLocal() as wdb:
                audit(wdb, user.id, "analysis.generate_fix", project.id, {
                    "job": job.id, "finding_index": finding_index, "file": file_path, "task_id": task_id
                })
                wdb.commit()
            with _FIX_JOBS_LOCK:
                entry = _FIX_JOBS.get(task_id)
                if entry and not entry["cancelled"]:
                    entry["status"] = "completed"
                    entry["stage"] = "Ready for review"
                    entry["result"] = payload
        except Exception as exc:
            logger.warning("Async fix job %s failed: %s", task_id, exc)
            with _FIX_JOBS_LOCK:
                entry = _FIX_JOBS.get(task_id)
                if entry and not entry["cancelled"]:
                    entry["status"] = "failed"
                    entry["stage"] = "Failed"
                    entry["error"] = str(exc)

    threading.Thread(target=_worker, daemon=True).start()
    return {"task_id": task_id, "status": "queued", "stage": "Preparing request…"}


@router.get("/projects/{project_id}/fix-jobs/{task_id}")
def get_async_fix_status(project_id: int, task_id: str, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    get_owned_project(project_id, user, db)
    with _FIX_JOBS_LOCK:
        entry = _FIX_JOBS.get(task_id)
        if not entry or entry["user_id"] != user.id or entry["project_id"] != project_id:
            raise HTTPException(status_code=404, detail="Fix job not found")
        return {
            "task_id": entry["task_id"],
            "status": entry["status"],
            "stage": entry["stage"],
            "result": entry["result"],
            "error": entry["error"],
        }


@router.post("/projects/{project_id}/fix-jobs/{task_id}/cancel")
def cancel_async_fix(project_id: int, task_id: str, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    get_owned_project(project_id, user, db)
    with _FIX_JOBS_LOCK:
        entry = _FIX_JOBS.get(task_id)
        if not entry or entry["user_id"] != user.id or entry["project_id"] != project_id:
            raise HTTPException(status_code=404, detail="Fix job not found")
        entry["cancelled"] = True
        if entry["status"] in ("queued", "running"):
            entry["status"] = "cancelled"
            entry["stage"] = "Cancelled by user"
        return {"task_id": task_id, "status": entry["status"]}


_ALLOWED_IMP_TRANSITIONS = {
    "new": {"reviewed", "approved", "rejected", "in_progress", "completed"},
    "reviewed": {"new", "approved", "rejected", "in_progress", "completed"},
    "approved": {"reviewed", "in_progress", "completed", "rejected"},
    "in_progress": {"approved", "completed", "rejected"},
    "completed": {"new"},
    "rejected": {"new"},
}


def _persist_improvements(
    db: Session,
    project_id: int,
    job: AnalysisJob,
    improvements: dict,
    source_label: str,
) -> tuple[str, list[ImprovementSuggestion], int]:
    batch_id = uuid.uuid4().hex[:16]
    health_score = improvements.get("overall_health_score")
    recs = improvements.get("recommendations") or []
    existing_keys = {
        (r.title.strip().lower(), (r.linked_file or "").strip().lower())
        for r in db.query(ImprovementSuggestion).filter(ImprovementSuggestion.project_id == project_id).all()
    }
    saved_rows = []
    skipped_duplicates = 0
    findings_list = job.findings or []
    for idx, rec in enumerate(recs):
        title = str(rec.get("title") or rec.get("issue") or f"Recommendation {idx + 1}")[:300]
        desc = str(rec.get("recommendation") or rec.get("description") or rec.get("impact") or title)
        impact = str(rec.get("impact") or "") or None
        category = str(rec.get("category") or "general")[:60]
        priority = str(rec.get("priority") or "medium").lower()
        if priority not in ("low", "medium", "high", "critical"):
            priority = "medium"
        linked_file = rec.get("file_path")
        linked_rule = rec.get("rule_id")
        if not linked_file and idx < len(findings_list):
            f0 = findings_list[idx]
            linked_file = f0.get("file_path")
            linked_rule = linked_rule or f0.get("rule_id")
        dedupe_key = (title.strip().lower(), str(linked_file or "").strip().lower())
        if dedupe_key in existing_keys:
            skipped_duplicates += 1
            continue
        existing_keys.add(dedupe_key)
        row = ImprovementSuggestion(
            project_id=project_id,
            analysis_id=job.id,
            batch_id=batch_id,
            title=title,
            description=desc,
            impact=impact,
            category=category,
            priority=priority,
            health_score=float(health_score) if health_score is not None else None,
            linked_file=str(linked_file)[:500] if linked_file else None,
            linked_rule_id=str(linked_rule)[:80] if linked_rule else None,
            status="new",
            source=str(source_label)[:80],
        )
        db.add(row)
        saved_rows.append(row)
    db.commit()
    for r in saved_rows:
        db.refresh(r)
    return batch_id, saved_rows, skipped_duplicates


@router.post("/projects/{project_id}/analyses/{job_id}/improve")
def generate_improvements_endpoint(
    project_id: int,
    job_id: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate and persist AI-powered improvement suggestions for the project."""
    project = get_owned_project(project_id, user, db)
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id, AnalysisJob.project_id == project.id).first()

    if not job or job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=404, detail="Analysis not found or not completed")

    ai_limiter.check(f"improve:{user.id}")

    try:
        provider = get_provider(user.ai_provider, user.ai_model)
        improvements = generate_improvements(
            provider,
            job.findings or [],
            job.metrics or {},
            job.graph
        )
        source_label = getattr(provider, "source_label", "ai") or "ai"
        batch_id, saved_rows, skipped_dups = _persist_improvements(db, project.id, job, improvements, source_label)
        audit(db, user.id, "analysis.generate_improvements", project.id, {
            "job": job.id,
            "batch_id": batch_id,
            "health_score": improvements.get("overall_health_score"),
            "recommendations_count": len(saved_rows),
            "skipped_duplicates": skipped_dups,
        })
        return {
            **improvements,
            "batch_id": batch_id,
            "skipped_duplicates": skipped_dups,
            "saved_suggestions": [ImprovementSuggestionResponse.model_validate(r).model_dump() for r in saved_rows],
        }
    except AIError as e:
        from app.services.ai.local_engine import local_generate_improvements
        result = local_generate_improvements(job.findings or [], job.metrics or {}, graph_payload)
        batch_id, saved_rows, skipped_dups = _persist_improvements(db, project.id, job, result, "local-ai")
        result["ai_error"] = f"Live AI failed ({e}). Showing Local AI suggestions instead."
        result["batch_id"] = batch_id
        result["skipped_duplicates"] = skipped_dups
        result["saved_suggestions"] = [ImprovementSuggestionResponse.model_validate(r).model_dump() for r in saved_rows]
        return result


@router.get("/projects/{project_id}/improvements")
def list_improvements(
    project_id: int,
    status: str | None = Query(default=None),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(project_id, user, db)
    q = db.query(ImprovementSuggestion).filter(ImprovementSuggestion.project_id == project.id)
    if status and status != "all":
        q = q.filter(ImprovementSuggestion.status == status)
    items = q.order_by(ImprovementSuggestion.id.desc()).limit(200).all()
    all_rows = db.query(ImprovementSuggestion).filter(ImprovementSuggestion.project_id == project.id).all()
    counts: dict[str, int] = {}
    latest_health = None
    for row in sorted(all_rows, key=lambda r: r.id, reverse=True):
        counts[row.status] = counts.get(row.status, 0) + 1
        if row.health_score is not None and latest_health is None:
            latest_health = row.health_score
    return {
        "items": [ImprovementSuggestionResponse.model_validate(i).model_dump() for i in items],
        "counts": counts,
        "total": len(all_rows),
        "latest_health_score": latest_health,
    }


@router.patch("/projects/{project_id}/improvements/{suggestion_id}", response_model=ImprovementSuggestionResponse)
def update_improvement_status(
    project_id: int,
    suggestion_id: int,
    body: ImprovementSuggestionStatusUpdate,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    project = get_owned_project(project_id, user, db)
    row = (
        db.query(ImprovementSuggestion)
        .filter(ImprovementSuggestion.id == suggestion_id, ImprovementSuggestion.project_id == project.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Improvement suggestion not found")
    old_status = row.status
    if body.status == old_status:
        return row
    allowed = _ALLOWED_IMP_TRANSITIONS.get(old_status, set())
    if body.status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status transition from '{old_status}' to '{body.status}'. Reopen first if needed.",
        )
    row.status = body.status
    db.commit()
    db.refresh(row)
    audit(db, user.id, "improvement.status_update", project.id, {
        "suggestion_id": row.id,
        "from": old_status,
        "to": body.status,
    })
    return row


class ApplyFixBody(BaseModel):
    fixed_content: str = Field(max_length=2_000_000)
    explanation: str | None = Field(default=None, max_length=4000)
    source: str | None = Field(default=None, max_length=80)
    diff: str | None = Field(default=None, max_length=400_000)


def _safe_repo_file(project: Project, rel: str) -> Path:
    root = Path(project.repository_path or "").resolve()
    target = (root / rel).resolve()
    if root not in target.parents or not target.is_file() or target.is_symlink():
        raise HTTPException(status_code=404, detail="File not found in repository")
    return target


@router.post("/projects/{project_id}/analyses/{job_id}/apply-fix/{finding_index}")
def apply_auto_fix(project_id: int, job_id: int, finding_index: int, body: ApplyFixBody,
                   user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Apply an AI fix, keep the original text, and record why it was made."""
    project = get_owned_project(project_id, user, db)
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id, AnalysisJob.project_id == project.id).first()
    if not job or job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=404, detail="Analysis not found or not completed")
    if not job.findings or not 0 <= finding_index < len(job.findings):
        raise HTTPException(status_code=404, detail="Finding not found")
    if not body.fixed_content or not body.fixed_content.strip():
        raise HTTPException(status_code=400, detail="Fixed content cannot be empty")
    finding = job.findings[finding_index]
    target = _safe_repo_file(project, finding.get("file_path") or "")
    original = target.read_text(encoding="utf-8")
    safety = validate_patch(original, body.fixed_content, finding.get("file_path") or "", finding)
    if safety["blocked"]:
        raise HTTPException(
            status_code=422,
            detail="Destructive patch rejected: " + "; ".join(safety["warnings"]),
        )
    target.write_text(body.fixed_content, encoding="utf-8")
    fix = AppliedFix(project_id=project.id, user_id=user.id, analysis_id=job.id, file_path=finding["file_path"],
                     rule_id=finding.get("rule_id"), severity=finding.get("severity"), title=finding.get("title"),
                     problem=finding.get("explanation"), explanation=body.explanation, source=body.source,
                     diff=body.diff, original_content=original)
    db.add(fix)
    db.commit()
    audit(db, user.id, "analysis.apply_fix", project.id, {"fix": fix.id, "file": finding["file_path"]})
    return {"success": True, "fix_id": fix.id, "file_path": finding["file_path"]}


@router.get("/projects/{project_id}/fixes")
def list_fixes(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    rows = db.query(AppliedFix).filter(AppliedFix.project_id == project.id).order_by(AppliedFix.id.desc()).limit(200).all()
    return [{"id": f.id, "file_path": f.file_path, "rule_id": f.rule_id, "severity": f.severity, "title": f.title,
             "problem": f.problem, "explanation": f.explanation, "source": f.source, "diff": f.diff,
             "reverted": f.reverted_at is not None, "created_at": f.created_at, "reverted_at": f.reverted_at} for f in rows]


@router.get("/fixes/mine")
def my_fixes(since: datetime | None = None, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    q = db.query(AppliedFix, Project.name).join(Project, Project.id == AppliedFix.project_id).filter(AppliedFix.user_id == user.id)
    if since:
        q = q.filter(AppliedFix.created_at >= since)
    return [{"id": f.id, "project": name, "file_path": f.file_path, "title": f.title, "explanation": f.explanation,
             "reverted": f.reverted_at is not None, "created_at": f.created_at} for f, name in q.order_by(AppliedFix.id.desc()).limit(100).all()]


@router.post("/projects/{project_id}/fixes/{fix_id}/revert")
def revert_fix(project_id: int, fix_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    fix = db.query(AppliedFix).filter(AppliedFix.id == fix_id, AppliedFix.project_id == project.id).first()
    if not fix:
        raise HTTPException(status_code=404, detail="Fix not found")
    if fix.reverted_at:
        raise HTTPException(status_code=409, detail="This fix was already undone")
    _safe_repo_file(project, fix.file_path).write_text(fix.original_content, encoding="utf-8")
    fix.reverted_at = datetime.now(timezone.utc)
    db.commit()
    audit(db, user.id, "analysis.revert_fix", project.id, {"fix": fix.id})
    return {"success": True}
