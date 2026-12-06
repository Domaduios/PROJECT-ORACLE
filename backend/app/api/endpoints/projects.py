"""
Project management + repository ingestion endpoints.
"""
from datetime import datetime, timezone
import hashlib
import hmac
import shutil
import threading
import uuid
from collections import deque
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, Header, HTTPException, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.core.audit import audit
from app.core.config import settings
from app.core.database import SessionLocal, get_db
from app.core.rate_limit import upload_limiter
from app.models import AnalysisJob, Project, ProjectStatus, User
from app.schemas import GitConnectRequest, ProjectCreate, ProjectResponse, ProjectUpdate, RepoFileResponse
from app.services.git_service import GitFetchError, clone_public_repo
from app.services.github_sync import normalize_repo_url, parse_github_owner_repo, sync_project_repository
from app.services.indexer import initialize_project_source
from app.api.endpoints.analysis import queue_initial_analysis
from app.utils.archive import UnsafeArchiveError, safe_extract_zip

_DELIVERED_LOCK = threading.Lock()
_DELIVERED_IDS: deque[str] = deque(maxlen=1000)

router = APIRouter()


def _project_storage(user_id: int, project_id: int) -> Path:
    return Path(settings.UPLOAD_STORAGE_PATH).resolve() / str(user_id) / str(project_id)


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(data: ProjectCreate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    # Prevent duplicate projects with the exact same name for this user
    existing = (
        db.query(Project)
        .filter(Project.owner_id == user.id, Project.name == data.name, Project.status != ProjectStatus.DELETED)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"A project named '{data.name}' already exists. Please choose a different name or use the existing project."
        )

    project = Project(name=data.name, description=data.description, owner_id=user.id, status=ProjectStatus.ACTIVE)
    db.add(project)
    db.commit()
    db.refresh(project)

    # If repository_url is provided and git integration is enabled, try to clone
    if data.repository_url and settings.GIT_INTEGRATION_ENABLED:
        upload_limiter.check(str(user.id))
        project.lifecycle_status = "importing"
        db.commit()
        repo_dir = _reset_repo_dir(user.id, project.id)
        try:
            meta = clone_public_repo(data.repository_url, repo_dir, data.branch)
            owner_name, repo_name = parse_github_owner_repo(meta["url"])
            now = datetime.now(timezone.utc)
            project.repository_path = str(repo_dir)
            project.repository_type = "git"
            project.repository_url = meta["url"]
            project.repository_branch = meta.get("branch")
            project.repository_commit = meta.get("commit")
            project.repo_owner = owner_name
            project.repo_name = repo_name
            project.last_synced_commit = meta.get("commit")
            project.remote_commit = meta.get("commit")
            project.last_synced_at = now
            project.sync_status = "synced"
            project.sync_error = None
            project.reanalysis_required = False
            initialize_project_source(project, repo_dir)
            db.commit()
            queue_initial_analysis(db, project, user.id)
            audit(db, user.id, "project.create_with_git", project.id, {"url": meta["url"], "commit": meta.get("commit")})
        except GitFetchError as e:
            shutil.rmtree(_project_storage(user.id, project.id), ignore_errors=True)
            db.delete(project)
            db.commit()
            raise HTTPException(status_code=400, detail=f"Could not import repository: {e}") from None
    else:
        audit(db, user.id, "project.create", project.id)

    db.refresh(project)
    return project


@router.get("/", response_model=List[ProjectResponse])
def list_projects(
    skip: int = 0, limit: int = 50, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
):
    limit = max(1, min(limit, 100))
    return (
        db.query(Project)
        .filter(Project.owner_id == user.id, Project.status != ProjectStatus.DELETED)
        .order_by(Project.id.desc())
        .offset(max(skip, 0))
        .limit(limit)
        .all()
    )


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return get_owned_project(project_id, user, db)


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int, data: ProjectUpdate, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
):
    project = get_owned_project(project_id, user, db)
    # Only explicitly allowed fields — owner_id etc. cannot be mass-assigned.
    if data.name is not None:
        project.name = data.name
    if data.description is not None:
        project.description = data.description
    if data.status is not None:
        project.status = ProjectStatus(data.status)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Hard-delete project data and uploaded files (privacy: user-controlled deletion)."""
    project = get_owned_project(project_id, user, db)
    storage = _project_storage(user.id, project.id)
    db.delete(project)
    db.commit()
    shutil.rmtree(storage, ignore_errors=True)
    audit(db, user.id, "project.delete", project_id)


def _reset_repo_dir(user_id: int, project_id: int) -> Path:
    storage = _project_storage(user_id, project_id)
    repo_dir = storage / "repo"
    shutil.rmtree(repo_dir, ignore_errors=True)
    storage.mkdir(parents=True, exist_ok=True)
    return repo_dir


@router.post("/{project_id}/upload", response_model=ProjectResponse)
async def upload_repository(
    project_id: int,
    request: Request,
    file: UploadFile = File(...),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Upload a repository as a .zip. The client filename is never used as a path."""
    upload_limiter.check(str(user.id))
    project = get_owned_project(project_id, user, db)
    if not (file.filename or "").lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip uploads are supported")

    repo_dir = _reset_repo_dir(user.id, project.id)
    tmp_zip = repo_dir.parent / f"upload-{uuid.uuid4().hex}.zip"
    size = 0
    try:
        with tmp_zip.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > settings.MAX_UPLOAD_SIZE:
                    raise HTTPException(status_code=413, detail="Upload exceeds maximum size")
                out.write(chunk)
        try:
            stats = safe_extract_zip(tmp_zip, repo_dir)
        except UnsafeArchiveError as e:
            shutil.rmtree(repo_dir, ignore_errors=True)
            raise HTTPException(status_code=400, detail=f"Rejected archive: {e}") from None
    finally:
        tmp_zip.unlink(missing_ok=True)

    has_prior_analysis = db.query(AnalysisJob.id).filter(AnalysisJob.project_id == project.id).first() is not None
    project.repository_path = str(repo_dir)
    project.repository_type = "upload"
    project.repository_url = None
    project.repository_branch = None
    project.repository_commit = None
    project.repo_owner = None
    project.repo_name = None
    project.last_synced_commit = None
    project.last_synced_at = None
    project.remote_commit = None
    project.sync_status = "idle"
    project.sync_error = None
    project.reanalysis_required = has_prior_analysis
    initialize_project_source(project, repo_dir)
    db.commit()
    queue_initial_analysis(db, project, user.id)
    db.refresh(project)
    audit(db, user.id, "repo.upload", project.id, stats)
    return project


@router.post("/{project_id}/connect-git", response_model=ProjectResponse)
def connect_git(
    project_id: int,
    body: GitConnectRequest,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Shallow-clone a PUBLIC https repository from an allowlisted host (SSRF-protected)."""
    if not settings.GIT_INTEGRATION_ENABLED:
        raise HTTPException(status_code=503, detail="Git integration is disabled on this server")
    upload_limiter.check(str(user.id))
    project = get_owned_project(project_id, user, db)
    repo_dir = _reset_repo_dir(user.id, project.id)
    try:
        meta = clone_public_repo(body.url, repo_dir, body.branch)
    except GitFetchError as e:
        shutil.rmtree(repo_dir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(e)) from None
    has_prior_analysis = db.query(AnalysisJob.id).filter(AnalysisJob.project_id == project.id).first() is not None
    owner_name, repo_name = parse_github_owner_repo(meta["url"])
    now = datetime.now(timezone.utc)
    project.repository_path = str(repo_dir)
    project.repository_type = "git"
    project.repository_url = meta["url"]
    project.repository_branch = meta.get("branch")
    project.repository_commit = meta.get("commit")
    project.repo_owner = owner_name
    project.repo_name = repo_name
    project.last_synced_commit = meta.get("commit")
    project.remote_commit = meta.get("commit")
    project.last_synced_at = now
    project.sync_status = "synced"
    project.sync_error = None
    project.reanalysis_required = has_prior_analysis
    initialize_project_source(project, repo_dir)
    db.commit()
    queue_initial_analysis(db, project, user.id)
    db.refresh(project)
    audit(db, user.id, "repo.connect_git", project.id, {"url": meta["url"], "commit": meta.get("commit")})
    return project


@router.post("/{project_id}/sync")
def sync_project_now(
    project_id: int,
    force: bool = False,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Check for new commits on a connected GitHub repository and synchronize safely."""
    upload_limiter.check(str(user.id))
    project = get_owned_project(project_id, user, db)
    if project.repository_type != "git" or not project.repository_url:
        raise HTTPException(status_code=400, detail="Project is not connected to a Git repository")
    result = sync_project_repository(db, project, force=force)
    db.refresh(project)
    return {**result, "project": ProjectResponse.model_validate(project).model_dump()}


@router.get("/{project_id}/sync-status")
def get_sync_status(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    return {
        "project_id": project.id,
        "repository_type": project.repository_type,
        "repository_url": project.repository_url,
        "repo_owner": project.repo_owner,
        "repo_name": project.repo_name,
        "branch": project.repository_branch,
        "commit": project.repository_commit,
        "last_synced_commit": project.last_synced_commit,
        "last_synced_at": project.last_synced_at,
        "remote_commit": project.remote_commit,
        "sync_status": project.sync_status,
        "sync_error": project.sync_error,
        "reanalysis_required": project.reanalysis_required,
        "lifecycle_status": project.lifecycle_status,
    }


@router.post("/webhooks/github", include_in_schema=True)
async def github_webhook(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None),
    x_github_delivery: str | None = Header(default=None),
    x_github_event: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    """Receive signed GitHub push webhooks to trigger immediate repository sync."""
    if not settings.GITHUB_WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="GitHub webhook secret is not configured")
    raw_body = await request.body()
    if not x_hub_signature_256 or not x_hub_signature_256.startswith("sha256="):
        raise HTTPException(status_code=401, detail="Missing or invalid webhook signature")
    expected = "sha256=" + hmac.new(settings.GITHUB_WEBHOOK_SECRET.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, x_hub_signature_256):
        raise HTTPException(status_code=403, detail="Invalid webhook signature")

    if x_github_delivery:
        with _DELIVERED_LOCK:
            if x_github_delivery in _DELIVERED_IDS:
                return {"ok": True, "duplicate": True}
            _DELIVERED_IDS.append(x_github_delivery)

    if x_github_event == "ping":
        return {"ok": True, "event": "ping"}
    if x_github_event != "push":
        return {"ok": True, "ignored_event": x_github_event}

    payload = await request.json()
    repo_url = normalize_repo_url((payload.get("repository") or {}).get("html_url"))
    ref = str(payload.get("ref") or "")
    branch = ref.removeprefix("refs/heads/") if ref.startswith("refs/heads/") else None
    if not repo_url:
        return {"ok": True, "matched": 0}

    candidates = (
        db.query(Project)
        .filter(Project.status == ProjectStatus.ACTIVE, Project.repository_type == "git", Project.repository_url.isnot(None))
        .all()
    )
    matched_ids = [
        p.id for p in candidates
        if normalize_repo_url(p.repository_url) == repo_url and (not p.repository_branch or not branch or p.repository_branch == branch)
    ]

    if matched_ids:
        def _bg_sync(ids: list[int]):
            with SessionLocal() as bg_db:
                for pid in ids:
                    proj = bg_db.get(Project, pid)
                    if proj:
                        sync_project_repository(bg_db, proj, force=False)
        threading.Thread(target=_bg_sync, args=(matched_ids,), daemon=True).start()

    return {"ok": True, "matched": len(matched_ids)}


@router.get("/{project_id}/files", response_model=List[RepoFileResponse])
def list_files(project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    project = get_owned_project(project_id, user, db)
    if not project.repository_path:
        return []
    root = Path(project.repository_path).resolve()
    out = []
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink():
            out.append(RepoFileResponse(path=p.relative_to(root).as_posix(), size=p.stat().st_size))
        if len(out) >= 5000:
            break
    return out


@router.get("/{project_id}/file")
def read_file(
    project_id: int, path: str, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
):
    """Return text content of one repository file (path-traversal protected)."""
    project = get_owned_project(project_id, user, db)
    if not project.repository_path:
        raise HTTPException(status_code=404, detail="No repository")
    root = Path(project.repository_path).resolve()
    target = (root / path).resolve()
    if root not in target.parents or not target.is_file() or target.is_symlink():
        raise HTTPException(status_code=404, detail="File not found")
    if target.stat().st_size > 512 * 1024:
        raise HTTPException(status_code=413, detail="File too large to display")
    try:
        content = target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=415, detail="Binary file cannot be displayed") from None
    return {"path": path, "content": content}


@router.get("/{project_id}/download")
def download_project_zip(
    project_id: int, user: User = Depends(get_current_active_user), db: Session = Depends(get_db)
):
    """Download the modified project repository as a .zip archive (including all applied fixes)."""
    import io
    import re
    import zipfile
    from fastapi.responses import StreamingResponse

    project = get_owned_project(project_id, user, db)
    if not project.repository_path or not Path(project.repository_path).is_dir():
        raise HTTPException(status_code=404, detail="No repository files found to download")

    root = Path(project.repository_path).resolve()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in root.rglob("*"):
            if p.is_file() and not p.is_symlink():
                arcname = p.relative_to(root).as_posix()
                if arcname.startswith(".git/"):
                    continue
                zf.write(p, arcname)

    buf.seek(0)
    clean_name = re.sub(r"[^a-zA-Z0-9_\-\.]", "_", project.name) or f"project_{project.id}"
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{clean_name}_modified.zip"'},
    )
