"""
Project management + repository ingestion endpoints.
"""
import shutil
import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_owned_project
from app.core.audit import audit
from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import upload_limiter
from app.models import Project, ProjectStatus, User
from app.schemas import GitConnectRequest, ProjectCreate, ProjectResponse, ProjectUpdate, RepoFileResponse
from app.services.git_service import GitFetchError, clone_public_repo
from app.utils.archive import UnsafeArchiveError, safe_extract_zip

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
        repo_dir = _reset_repo_dir(user.id, project.id)
        try:
            meta = clone_public_repo(data.repository_url, repo_dir, None)
            project.repository_path = str(repo_dir)
            project.repository_type = "git"
            project.repository_url = meta["url"]
            project.repository_branch = meta.get("branch")
            project.repository_commit = meta.get("commit")
            db.commit()
            audit(db, user.id, "project.create_with_git", project.id, {"url": meta["url"]})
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

    project.repository_path = str(repo_dir)
    project.repository_type = "upload"
    project.repository_url = None
    project.repository_branch = None
    project.repository_commit = None
    db.commit()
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
    project.repository_path = str(repo_dir)
    project.repository_type = "git"
    project.repository_url = meta["url"]
    project.repository_branch = meta.get("branch")
    project.repository_commit = meta.get("commit")
    db.commit()
    db.refresh(project)
    audit(db, user.id, "repo.connect_git", project.id, {"url": meta["url"]})
    return project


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
