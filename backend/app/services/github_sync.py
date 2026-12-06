"""
GitHub automatic synchronization service.

- Detects new commits on public GitHub repositories via `git ls-remote` (or
  GitHub REST API fallback) without downloading unchanged repositories.
- Clones into a staging directory first so failed syncs never corrupt the
  existing working repository snapshot.
- Preserves all historical analyses, improvements, requirements, scenarios,
  test plans, test runs, and fix history; marks `reanalysis_required = True`.
"""
from __future__ import annotations

import logging
import os
import re
import shutil
import subprocess  # nosec B404
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import httpx
from sqlalchemy.orm import Session

from app.core.audit import audit
from app.core.config import settings
from app.models import Project, ProjectStatus
from app.services.git_service import GitFetchError, _safe_rmtree, clone_public_repo, validate_repo_url
from app.services.indexer import initialize_project_source

logger = logging.getLogger(__name__)

_SYNC_LOCKS_GUARD = threading.Lock()
_SYNC_LOCKS: dict[int, threading.Lock] = {}
_POLL_STOP = threading.Event()
_POLL_THREAD: Optional[threading.Thread] = None
_SHA_RE = re.compile(r"^[0-9a-f]{7,40}$", re.IGNORECASE)


def _lock_for(project_id: int) -> threading.Lock:
    with _SYNC_LOCKS_GUARD:
        lock = _SYNC_LOCKS.get(project_id)
        if lock is None:
            lock = threading.Lock()
            _SYNC_LOCKS[project_id] = lock
        return lock


def parse_github_owner_repo(url: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    if not url:
        return None, None
    try:
        parsed = urlparse(url.strip())
    except Exception:
        return None, None
    if (parsed.hostname or "").lower() != "github.com":
        return None, None
    parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(parts) < 2:
        return None, None
    owner = parts[0]
    repo = parts[1].removesuffix(".git")
    return owner, repo


def normalize_repo_url(url: Optional[str]) -> str:
    return (url or "").strip().rstrip("/").removesuffix(".git").lower()


def fetch_remote_head_sha(repo_url: str, branch: Optional[str] = None, timeout: int = 10) -> Optional[str]:
    """Return the latest remote commit SHA for `repo_url` (`branch` or HEAD)."""
    clean_url = validate_repo_url(repo_url)
    if shutil.which("git"):
        ref = f"refs/heads/{branch}" if branch else "HEAD"
        env = {
            **{k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP", "COMSPEC", "PATHEXT", "USERPROFILE") if k in os.environ},
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        try:
            res = subprocess.run(  # nosec B603
                ["git", "-c", "protocol.allow=never", "-c", "protocol.https.allow=always", "ls-remote", clean_url, ref],
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            if res.returncode == 0 and res.stdout.strip():
                sha = res.stdout.strip().splitlines()[0].split()[0]
                if _SHA_RE.match(sha):
                    return sha
        except Exception as exc:
            logger.debug("git ls-remote failed for %s: %s", clean_url, exc)

    owner, repo = parse_github_owner_repo(clean_url)
    if owner and repo:
        try:
            target = f"https://api.github.com/repos/{owner}/{repo}/commits/{branch or 'HEAD'}"
            r = httpx.get(
                target,
                headers={"Accept": "application/vnd.github.sha", "User-Agent": "ProjectOracle/1.0"},
                timeout=timeout,
                follow_redirects=True,
            )
            if r.status_code == 200:
                sha = r.text.strip().strip('"')
                if _SHA_RE.match(sha):
                    return sha
        except Exception as exc:
            logger.debug("GitHub API HEAD lookup failed for %s: %s", clean_url, exc)
    return None


def _project_storage(user_id: int, project_id: int) -> Path:
    return Path(settings.UPLOAD_STORAGE_PATH).resolve() / str(user_id) / str(project_id)


def sync_project_repository(db: Session, project: Project, force: bool = False) -> dict:
    """Check for new commits on a GitHub project and sync safely if updated."""
    if project.repository_type != "git" or not project.repository_url:
        return {"synced": False, "changed": False, "reason": "not_git_project", "sync_status": project.sync_status}

    lock = _lock_for(project.id)
    if not lock.acquire(blocking=False):
        return {"synced": False, "changed": False, "reason": "sync_in_progress", "sync_status": "syncing"}

    now = datetime.now(timezone.utc)
    try:
        owner, repo_name = parse_github_owner_repo(project.repository_url)
        if owner and not project.repo_owner:
            project.repo_owner = owner
        if repo_name and not project.repo_name:
            project.repo_name = repo_name

        remote_sha = fetch_remote_head_sha(project.repository_url, project.repository_branch)
        if remote_sha:
            project.remote_commit = remote_sha

        prev_sha = project.repository_commit or project.last_synced_commit
        if remote_sha and prev_sha and remote_sha == prev_sha and not force and project.has_repository:
            project.sync_status = "synced"
            project.sync_error = None
            project.last_synced_at = now
            db.commit()
            return {
                "synced": True,
                "changed": False,
                "commit": prev_sha,
                "remote_commit": remote_sha,
                "sync_status": "synced",
            }

        # New commit detected (or forced sync / missing local copy)
        project.sync_status = "syncing"
        project.sync_error = None
        db.commit()

        storage = _project_storage(project.owner_id, project.id)
        storage.mkdir(parents=True, exist_ok=True)
        staging = storage / "repo_staging"
        repo_dir = storage / "repo"
        _safe_rmtree(staging)

        try:
            meta = clone_public_repo(project.repository_url, staging, project.repository_branch)
        except GitFetchError as exc:
            _safe_rmtree(staging)
            project.sync_status = "error"
            project.sync_error = str(exc)
            db.commit()
            return {
                "synced": False,
                "changed": False,
                "error": str(exc),
                "sync_status": "error",
            }

        # Atomic swap: preserve existing repo until staging clone succeeds
        backup_dir = storage / "repo_prev"
        _safe_rmtree(backup_dir)
        try:
            if repo_dir.exists():
                repo_dir.rename(backup_dir)
            staging.rename(repo_dir)
            _safe_rmtree(backup_dir)
        except Exception as exc:
            if not repo_dir.exists() and backup_dir.exists():
                backup_dir.rename(repo_dir)
            _safe_rmtree(staging)
            project.sync_status = "error"
            project.sync_error = "Failed to replace local repository snapshot."
            db.commit()
            logger.warning("Repo swap failed for project %s: %s", project.id, exc)
            return {"synced": False, "changed": False, "error": project.sync_error, "sync_status": "error"}

        new_sha = meta.get("commit") or remote_sha
        project.repository_path = str(repo_dir)
        project.repository_branch = meta.get("branch") or project.repository_branch
        project.repository_commit = new_sha
        project.last_synced_commit = new_sha
        project.remote_commit = new_sha
        project.last_synced_at = now
        project.sync_status = "synced"
        project.sync_error = None

        changed = bool(new_sha and prev_sha and new_sha != prev_sha) or not prev_sha
        if changed:
            project.reanalysis_required = True
        initialize_project_source(project, repo_dir)
        db.commit()
        if changed:
            from app.api.endpoints.analysis import queue_initial_analysis
            queue_initial_analysis(db, project, project.owner_id)
        audit(
            db,
            project.owner_id,
            "repo.github_sync",
            project.id,
            {"previous_sha": prev_sha, "new_sha": new_sha, "changed": changed},
        )
        return {
            "synced": True,
            "changed": changed,
            "previous_commit": prev_sha,
            "commit": new_sha,
            "reanalysis_required": project.reanalysis_required,
            "sync_status": "synced",
        }
    finally:
        lock.release()


def sync_all_github_projects_once(session_factory) -> int:
    """Poll active GitHub projects once; returns number of updated projects."""
    updated = 0
    with session_factory() as db:
        projects = (
            db.query(Project)
            .filter(
                Project.status == ProjectStatus.ACTIVE,
                Project.repository_type == "git",
                Project.repository_url.isnot(None),
            )
            .all()
        )
        for proj in projects:
            if _POLL_STOP.is_set():
                break
            if "github.com" not in (proj.repository_url or "").lower():
                continue
            try:
                res = sync_project_repository(db, proj, force=False)
                if res.get("changed"):
                    updated += 1
            except Exception as exc:
                logger.debug("Background GitHub sync skipped for project %s: %s", proj.id, exc)
    return updated


def start_github_sync_loop(session_factory) -> None:
    global _POLL_THREAD
    if not settings.GITHUB_SYNC_ENABLED or settings.ENVIRONMENT == "test":
        return
    if _POLL_THREAD and _POLL_THREAD.is_alive():
        return
    _POLL_STOP.clear()
    interval = max(15, int(settings.GITHUB_SYNC_INTERVAL_SECONDS))

    def _runner():
        # Initial delay so server startup stays snappy
        if _POLL_STOP.wait(10):
            return
        while not _POLL_STOP.is_set():
            try:
                sync_all_github_projects_once(session_factory)
            except Exception as exc:
                logger.warning("GitHub sync loop error: %s", exc)
            _POLL_STOP.wait(interval)

    _POLL_THREAD = threading.Thread(target=_runner, name="github-sync-poller", daemon=True)
    _POLL_THREAD.start()


def stop_github_sync_loop() -> None:
    _POLL_STOP.set()
