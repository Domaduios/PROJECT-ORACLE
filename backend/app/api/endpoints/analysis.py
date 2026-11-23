"""
Analysis, dependency graph and impact endpoints.
"""
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.core.audit import audit
from app.core.database import get_db
from app.core.rate_limit import ai_limiter
from app.models import AnalysisJob, AppliedFix, JobStatus, Project, User
from app.schemas import AnalysisJobResponse, AnalysisJobSummary
from app.services.ai.features import explain_findings, generate_fix, generate_improvements
from app.services.ai.providers import AIError, get_provider
from app.services.analyzer import analyze_repository, impact_set

router = APIRouter()
logger = logging.getLogger("oracle.analysis")


def latest_completed(db: Session, project: Project) -> AnalysisJob | None:
    return (
        db.query(AnalysisJob)
        .filter(AnalysisJob.project_id == project.id, AnalysisJob.status == JobStatus.COMPLETED)
        .order_by(AnalysisJob.id.desc())
        .first()
    )


@router.post("/projects/{project_id}/analyses", response_model=AnalysisJobResponse, status_code=201)
def run_analysis(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    if not project.repository_path or not Path(project.repository_path).is_dir():
        raise HTTPException(status_code=400, detail="Upload or connect a repository first")
    ai_limiter.check(f"analysis:{user.id}")
    job = AnalysisJob(project_id=project.id, status=JobStatus.RUNNING, started_at=datetime.now(timezone.utc))
    db.add(job)
    db.commit()
    try:
        result = analyze_repository(Path(project.repository_path))
        job.findings = result["findings"]
        job.metrics = result["metrics"]
        job.graph = result["graph"]
        job.coverage = {**result["coverage"], "files": result["files"]}
        sev = result["metrics"]["findings_by_severity"]
        job.summary = (f"Static analysis of {result['metrics']['files_analyzed']} files: "
                       + ", ".join(f"{v} {k}" for k, v in sev.items() if v) or "no findings")
        # AI summary is optional; failure never fails the deterministic analysis.
        try:
            provider = get_provider(user.ai_provider, user.ai_model)
            exp = explain_findings(provider, result["findings"], result["metrics"])
            job.ai_summary = exp.summary + ("\n\nPriorities:\n- " + "\n- ".join(exp.top_priorities) if exp.top_priorities else "")
            job.ai_source = provider.source_label
        except Exception as e:
            # Automatic fallback to Local AI Engine so user never sees payment/provider errors
            from app.services.ai.local_engine import LocalAIProvider, local_explain_findings
            local_p = LocalAIProvider()
            exp = local_explain_findings(result["findings"], result["metrics"])
            job.ai_summary = exp.summary + ("\n\nPriorities:\n- " + "\n- ".join(exp.top_priorities) if exp.top_priorities else "")
            job.ai_source = local_p.source_label
        job.status = JobStatus.COMPLETED
    except Exception as e:
        import traceback
        job.status = JobStatus.FAILED
        error_detail = str(e)
        job.error_message = f"Analysis failed: {error_detail}"
        logger.error(f"Analysis failed for project {project.id}: {traceback.format_exc()}")
    job.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(job)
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

    # Read the current file content
    full_path = Path(project.repository_path) / file_path
    if not full_path.exists():
        raise HTTPException(status_code=404, detail="File not found in repository")

    try:
        file_content = full_path.read_text(encoding="utf-8")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not read file: {e}")

    # Rate limit AI calls
    ai_limiter.check(f"fix:{user.id}")

    # Generate fix using AI
    try:
        provider = get_provider(user.ai_provider, user.ai_model)
        fix_result = generate_fix(provider, finding, file_content)

        # Calculate diff
        import difflib
        original_lines = file_content.splitlines(keepends=True)
        fixed_lines = fix_result["fixed_content"].splitlines(keepends=True)
        diff = list(difflib.unified_diff(
            original_lines,
            fixed_lines,
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
            lineterm=""
        ))

        audit(db, user.id, "analysis.generate_fix", project.id, {
            "job": job.id,
            "finding_index": finding_index,
            "file": file_path
        })

        return {
            "finding": finding,
            "original_content": file_content,
            "fixed_content": fix_result["fixed_content"],
            "diff": "\n".join(diff),
            "explanation": fix_result["explanation"],
            "confidence": fix_result["confidence"],
            "source": fix_result.get("source", "unknown"),
            "file_path": file_path
        }
    except AIError as e:
        raise HTTPException(status_code=502, detail=f"AI fix generation failed: {e}")


@router.post("/projects/{project_id}/analyses/{job_id}/improve")
def generate_improvements_endpoint(
    project_id: int,
    job_id: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered improvement suggestions for the project."""
    project = get_owned_project(project_id, user, db)
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id, AnalysisJob.project_id == project.id).first()

    if not job or job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=404, detail="Analysis not found or not completed")

    # Rate limit AI calls
    ai_limiter.check(f"improve:{user.id}")

    try:
        provider = get_provider(user.ai_provider, user.ai_model)
        improvements = generate_improvements(
            provider,
            job.findings or [],
            job.metrics or {},
            job.graph
        )

        audit(db, user.id, "analysis.generate_improvements", project.id, {
            "job": job.id,
            "health_score": improvements.get("overall_health_score"),
            "recommendations_count": len(improvements.get("recommendations", []))
        })

        return improvements
    except AIError as e:
        from app.services.ai.features import _demo_improvements
        result = _demo_improvements(job.findings or [], job.metrics or {})
        result["ai_error"] = f"Live AI failed ({e}). Showing rule-based suggestions instead."
        return result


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
    finding = job.findings[finding_index]
    target = _safe_repo_file(project, finding.get("file_path") or "")
    original = target.read_text(encoding="utf-8")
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
