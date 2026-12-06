"""
Git repository fetching with SSRF protection.

Only https URLs on an allowlist of public code hosts are accepted. Hostnames
are resolved and rejected if any address is private/loopback/link-local/
reserved (blocks cloud metadata 169.254.169.254, localhost, RFC1918).
Clones are shallow, with hooks disabled, no credential prompts, and a timeout.
No access tokens are used, so none can leak; private repos are not supported
unless a GitHub App/OAuth integration is added (documented as future work).
"""
import ipaddress
import logging
import os
import re
import shutil
import socket
import subprocess  # nosec B404 - fixed argv, no shell
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

ALLOWED_HOSTS = {"github.com", "gitlab.com", "bitbucket.org", "codeberg.org"}
_BRANCH_RE = re.compile(r"^[A-Za-z0-9._/-]{1,100}$")
_PATH_RE = re.compile(r"^/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+(\.git)?/?$")
_CREDENTIAL_RE = re.compile(r"(https?://)[^@\s/]+@")
_TOKEN_RE = re.compile(r"\b(gh[pousr]_[A-Za-z0-9_]{10,}|github_pat_[A-Za-z0-9_]{10,}|glpat-[A-Za-z0-9_-]{10,}|Bearer\s+\S+)\b", re.IGNORECASE)


def _redact_for_log(text: str) -> str:
    """Strip URL userinfo and common access token patterns before server-side logging."""
    cleaned = _CREDENTIAL_RE.sub(r"\1[REDACTED]@", text or "")
    return _TOKEN_RE.sub("[REDACTED_TOKEN]", cleaned)


class GitFetchError(ValueError):
    pass


def _safe_rmtree(path: Path):
    """Safely remove a tree even if files are read-only (common on Windows with .git)."""
    if not path.exists():
        return
    import stat
    def on_exc(action, p, exc_info):
        try:
            os.chmod(p, stat.S_IWRITE)
            action(p)
        except Exception:
            pass
    shutil.rmtree(path, onexc=on_exc)


def _is_public_ip(ip: str) -> bool:
    addr = ipaddress.ip_address(ip)
    return not (
        addr.is_private or addr.is_loopback or addr.is_link_local or addr.is_reserved
        or addr.is_multicast or addr.is_unspecified
    )


def validate_repo_url(url: str, resolve: bool = True) -> str:
    if len(url) > 300:
        raise GitFetchError("URL too long")
    parsed = urlparse(url.strip())
    if parsed.scheme != "https":
        raise GitFetchError("Only https:// repository URLs are allowed")
    if parsed.username or parsed.password:
        raise GitFetchError("Credentials in URLs are not allowed")
    if parsed.port not in (None, 443):
        raise GitFetchError("Custom ports are not allowed")
    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_HOSTS:
        raise GitFetchError(f"Host not allowed. Allowed hosts: {', '.join(sorted(ALLOWED_HOSTS))}")
    if parsed.query or parsed.fragment or not _PATH_RE.match(parsed.path):
        raise GitFetchError("URL must look like https://host/owner/repo")
    if resolve:
        try:
            infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
        except socket.gaierror as e:
            raise GitFetchError("Could not resolve repository host") from e
        if not infos or not all(_is_public_ip(i[4][0]) for i in infos):
            raise GitFetchError("Repository host resolves to a non-public address")
    return f"https://{host}{parsed.path.rstrip('/')}"


def _download_archive(clean_url: str, dest: Path, branch: Optional[str], why: str) -> dict:
    """Fallback for GitHub: download the repo snapshot as a ZIP over https (no git needed)."""
    import tempfile
    import zipfile
    from app.utils.archive import UnsafeArchiveError, safe_extract_zip

    if not clean_url.startswith("https://github.com/"):
        logger.warning("Git clone failed for %s: %s", clean_url, _redact_for_log(why))
        raise GitFetchError("Could not clone repository. Verify the URL, branch, and that the repository is public.")

    ref = branch or "HEAD"
    url = clean_url.removesuffix(".git") + f"/archive/{ref}.zip"
    fd, tmp_str = tempfile.mkstemp(suffix=".zip")
    os.close(fd)
    tmp = Path(tmp_str)

    downloaded = False
    # Attempt 1: Try curl (uses Windows Schannel native SSL stack, extremely robust)
    if shutil.which("curl"):
        try:
            res = subprocess.run(
                ["curl", "-s", "-f", "-L", "-m", "45", "-o", str(tmp), url],
                capture_output=True,
                timeout=50,
            )
            if res.returncode == 0 and tmp.exists() and tmp.stat().st_size > 500:
                downloaded = True
        except Exception as exc:
            logger.debug("curl archive fallback failed for %s: %s", clean_url, _redact_for_log(str(exc)))

    # Attempt 2: Fallback to httpx if curl failed or is unavailable
    if not downloaded:
        import httpx
        try:
            size = 0
            with httpx.stream("GET", url, follow_redirects=True, timeout=45) as r:
                if r.status_code != 200 or r.url.host not in ("github.com", "codeload.github.com"):
                    logger.warning(
                        "GitHub archive fallback failed for %s (status=%s, git_why=%s)",
                        clean_url,
                        r.status_code,
                        _redact_for_log(why),
                    )
                    if r.status_code in (401, 403, 404):
                        raise GitFetchError(
                            "Repository or branch not found, or repository is private (authentication required)."
                        )
                    raise GitFetchError(f"Could not download repository archive (HTTP {r.status_code}).")
                with tmp.open("wb") as out:
                    for chunk in r.iter_bytes():
                        size += len(chunk)
                        if size > 100 * 1024 * 1024:
                            raise GitFetchError("Repository archive is larger than 100 MB")
                        out.write(chunk)
            downloaded = True
        except httpx.HTTPError as e:
            logger.warning(
                "HTTP error downloading archive for %s: %s (git_why=%s)",
                clean_url,
                _redact_for_log(str(e)),
                _redact_for_log(why),
            )
            raise GitFetchError("Could not reach repository host. Please verify the URL and try again.") from None

    try:
        commit = None
        try:
            with zipfile.ZipFile(tmp) as zf:
                comment = zf.comment or b""
                commit = comment.decode("ascii", "ignore")[:40] or None
        except Exception:
            pass

        try:
            safe_extract_zip(tmp, dest)
        except UnsafeArchiveError as e:
            raise GitFetchError(f"Rejected archive: {e}") from None
        except zipfile.BadZipFile:
            logger.warning("Downloaded archive for %s was not a valid ZIP (git_why=%s)", clean_url, _redact_for_log(why))
            raise GitFetchError("Repository or branch not found, or repository is private (authentication required).") from None

        return {"url": clean_url, "branch": branch, "commit": commit}
    finally:
        try:
            if tmp.exists():
                tmp.unlink()
        except Exception:
            pass


def clone_public_repo(url: str, dest: Path, branch: Optional[str] = None, timeout: int = 25) -> dict:
    clean_url = validate_repo_url(url)
    if branch is not None and (not _BRANCH_RE.match(branch) or branch.startswith("-") or ".." in branch):
        raise GitFetchError("Invalid branch name")
    if shutil.which("git") is None:
        return _download_archive(clean_url, dest, branch, "git is not installed")
    env = {
        **{k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP", "COMSPEC", "PATHEXT", "USERPROFILE") if k in os.environ},
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "HOME": str(dest.parent),
    }
    argv = ["git", "-c", "core.hooksPath=/dev/null", "-c", "protocol.allow=never", "-c", "protocol.https.allow=always",
            "clone", "--depth", "1", "--no-tags", "--single-branch"]
    if branch:
        argv += ["--branch", branch]
    argv += ["--", clean_url, str(dest)]
    try:
        result = subprocess.run(argv, env=env, capture_output=True, timeout=timeout, check=True)  # nosec B603
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError, OSError) as e:
        stderr = getattr(e, "stderr", b"") or b""
        reason = stderr.decode("utf-8", errors="ignore").strip()[:200] if isinstance(stderr, bytes) else str(e)
        _safe_rmtree(dest)
        return _download_archive(clean_url, dest, branch, reason or "git clone failed")

    meta = {"url": clean_url, "branch": branch, "commit": None}
    try:
        meta["commit"] = subprocess.run(  # nosec B603 B607
            ["git", "-C", str(dest), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10, env=env
        ).stdout.strip() or None
        if not branch:
            meta["branch"] = subprocess.run(  # nosec B603 B607
                ["git", "-C", str(dest), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, timeout=10, env=env
            ).stdout.strip() or None
    except subprocess.SubprocessError:
        pass
    _safe_rmtree(dest / ".git")  # don't keep git internals / hooks around
    # Remove any symlinks that came with the repo
    for p in list(dest.rglob("*")):
        if p.is_symlink():
            p.unlink()
    return meta
