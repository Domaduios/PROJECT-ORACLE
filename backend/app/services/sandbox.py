"""
Sandboxed test execution.

Security model (see docs/ARCHITECTURE.md §Sandbox):
  * Only allowlisted frameworks; argv is built from fixed templates — never
    from user/AI/repository strings.
  * Runs in a disposable Docker container with: --network none, read-only
    root FS, read-only repo mount (of a *copy*), small noexec tmpfs, non-root
    UID 65534, all capabilities dropped, no-new-privileges, pids/memory/CPU
    limits, wall-clock timeout, output caps, no host env vars.
  * If SANDBOX_ENABLED is false or Docker is unavailable, the run is marked
    BLOCKED with an explanation. There is NO fallback to host execution.
"""
from __future__ import annotations

import logging
import os
import re
import shutil
import subprocess  # nosec B404 - fixed argv only
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from app.core.audit import audit
from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import redact_sensitive_data

logger = logging.getLogger("oracle.sandbox")

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SANDBOX_DIR = PROJECT_ROOT / "sandbox"
PYTHON_DOCKERFILE = SANDBOX_DIR / "Dockerfile.python"
BACKEND_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

_ENV_MTIME_NS: Optional[int] = BACKEND_ENV_FILE.stat().st_mtime_ns if BACKEND_ENV_FILE.exists() else None
_REPAIR_LOCK = threading.Lock()
_REPAIR_JOBS: dict[str, dict] = {}
_ACTIVE_REPAIR_JOB_ID: Optional[str] = None


class SandboxConfigError(Exception):
    """Raised when sandbox configuration or .env update fails."""


class RepairConflictError(Exception):
    """Raised when a sandbox repair job is already running."""


@dataclass(frozen=True)
class Framework:
    key: str
    label: str
    image_setting: str
    argv: tuple[str, ...]
    display: str


FRAMEWORKS: dict[str, Framework] = {
    "pytest": Framework("pytest", "pytest (Python)", "SANDBOX_PYTHON_IMAGE",
                        ("python", "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider", "--color=no"),
                        "python -m pytest -q -rA -p no:cacheprovider"),
    "node-test": Framework("node-test", "node:test (Node.js built-in runner)", "SANDBOX_NODE_IMAGE",
                           ("node", "--test"), "node --test"),
}


def detect_frameworks(repo: Path) -> list[dict]:
    """Detect which allowlisted frameworks apply. Never reads/executes package.json scripts."""
    out = []
    py_tests = [p for p in repo.rglob("test_*.py") if "node_modules" not in p.parts][:500]
    py_tests += [p for p in repo.rglob("*_test.py") if "node_modules" not in p.parts][:500]
    if py_tests or (repo / "pytest.ini").exists() or (repo / "conftest.py").exists():
        out.append({"framework": "pytest", "label": FRAMEWORKS["pytest"].label, "command": FRAMEWORKS["pytest"].display,
                    "evidence": f"{len(py_tests)} test file(s) matching test_*.py / *_test.py"})
    js_tests = [p for p in repo.rglob("*.test.js") if "node_modules" not in p.parts][:500]
    js_tests += [p for p in repo.rglob("*.test.mjs") if "node_modules" not in p.parts][:500]
    if js_tests:
        out.append({"framework": "node-test", "label": FRAMEWORKS["node-test"].label, "command": FRAMEWORKS["node-test"].display,
                    "evidence": f"{len(js_tests)} *.test.js/mjs file(s). Only the built-in node:test runner is supported; "
                                "npm scripts are never executed."})
    return out


def _sync_sandbox_setting_from_env() -> None:
    """Sync SANDBOX_ENABLED from backend/.env only if the file mtime changed on disk."""
    global _ENV_MTIME_NS
    if settings.ENVIRONMENT == "test" or os.environ.get("PYTEST_CURRENT_TEST"):
        return
    try:
        if not BACKEND_ENV_FILE.exists():
            return
        mtime = BACKEND_ENV_FILE.stat().st_mtime_ns
        if _ENV_MTIME_NS is not None and mtime == _ENV_MTIME_NS:
            return
        if _ENV_MTIME_NS is None:
            _ENV_MTIME_NS = mtime
            return
        _ENV_MTIME_NS = mtime
        raw = BACKEND_ENV_FILE.read_text(encoding="utf-8-sig", errors="replace")
        matches = [m.group(1).strip().lower() for m in re.finditer(r"^\s*SANDBOX_ENABLED\s*=\s*([^\r\n#]*)", raw, re.M)]
        if len(matches) == 1:
            settings.SANDBOX_ENABLED = matches[0] in ("1", "true", "yes", "on")
    except OSError:
        pass


def sandbox_status() -> dict:
    _sync_sandbox_setting_from_env()
    if not settings.SANDBOX_ENABLED:
        return {"available": False, "reason": "Test execution is disabled (SANDBOX_ENABLED=false). Run ENABLE-TESTS.bat once, then restart the app."}
    if shutil.which("docker") is None:
        return {"available": False, "reason": "Docker CLI not found on the server, so isolated execution is impossible. "
                "Execution is blocked rather than run on the host."}
    try:
        r = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], capture_output=True, text=True, timeout=15, env=_docker_env())  # nosec B603 B607
    except (subprocess.SubprocessError, OSError):
        return {"available": False, "reason": "Docker is installed but not running. Start Docker Desktop and try again."}
    if r.returncode != 0:
        return {"available": False, "reason": "Docker is installed but not running. Start Docker Desktop and try again."}
    img = subprocess.run(["docker", "image", "inspect", settings.SANDBOX_PYTHON_IMAGE], capture_output=True, timeout=15, env=_docker_env())  # nosec B603 B607
    if img.returncode != 0:
        return {"available": False, "reason": f"Sandbox image {settings.SANDBOX_PYTHON_IMAGE} is missing. Run ENABLE-TESTS.bat once."}
    return {"available": True, "reason": f"Docker {r.stdout.strip()} available", "limits": limits()}


def _docker_env() -> dict:
    """Minimal env for the docker CLI. Windows needs SYSTEMROOT/USERPROFILE; no secrets are passed."""
    keep = ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "HOME", "PROGRAMDATA", "APPDATA", "LOCALAPPDATA", "DOCKER_HOST")
    return {k: os.environ[k] for k in keep if k in os.environ}


def limits() -> dict:
    return {"cpus": settings.SANDBOX_CPU_LIMIT, "memory": settings.SANDBOX_MEMORY_LIMIT, "pids": settings.SANDBOX_PIDS_LIMIT,
            "timeout_seconds": settings.SANDBOX_TIMEOUT_SECONDS, "network": "none",
            "max_output_bytes": settings.SANDBOX_MAX_OUTPUT_BYTES}


def build_docker_argv(fw: Framework, workdir: Path, name: str) -> list[str]:
    image = getattr(settings, fw.image_setting)
    return [
        "docker", "run", "--rm", "--name", name,
        "--network", "none",
        "--read-only",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",  # nosec B108 - tmpfs inside the container, not host /tmp
        "--user", "65534:65534",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--pids-limit", str(settings.SANDBOX_PIDS_LIMIT),
        "--memory", settings.SANDBOX_MEMORY_LIMIT,
        "--memory-swap", settings.SANDBOX_MEMORY_LIMIT,
        "--cpus", str(settings.SANDBOX_CPU_LIMIT),
        "--ulimit", "fsize=10485760:10485760",
        "--ulimit", "nofile=256:256",
        "-e", "HOME=/tmp", "-e", "PYTHONDONTWRITEBYTECODE=1",
        "-v", f"{workdir}:/work:ro",
        "-w", "/work",
        "--entrypoint", fw.argv[0],
        image, *fw.argv[1:],
    ]


@dataclass
class RunResult:
    status: str
    exit_code: Optional[int]
    stdout: str
    stderr: str
    truncated: bool
    duration: float
    counts: dict
    results: list[dict]
    blocked_reason: Optional[str] = None


def _cap(b: bytes) -> tuple[str, bool]:
    limit = settings.SANDBOX_MAX_OUTPUT_BYTES
    truncated = len(b) > limit
    return redact_sensitive_data(b[:limit].decode("utf-8", errors="replace")), truncated


_PYTEST_LINE = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\s+(\S+)", re.M)
_PYTEST_SUMMARY = re.compile(r"(\d+)\s+(passed|failed|errors?|skipped|xfailed|xpassed)")
_NODE_SUMMARY = re.compile(r"^# (tests|pass|fail|skipped)\s+(\d+)", re.M)


def parse_output(framework: str, stdout: str) -> tuple[dict, list[dict]]:
    counts = {"total": None, "passed": None, "failed": None, "skipped": None}
    results: list[dict] = []
    if framework == "pytest":
        for outcome, node in _PYTEST_LINE.findall(stdout):
            results.append({"nodeid": node, "outcome": outcome.lower()})
        tail = stdout.strip().splitlines()[-1:] or [""]
        c = {"passed": 0, "failed": 0, "skipped": 0, "error": 0}
        found = False
        for n, kind in _PYTEST_SUMMARY.findall(tail[0]):
            found = True
            k = "error" if kind.startswith("error") else "passed" if kind == "xpassed" else "skipped" if kind == "xfailed" else kind
            c[k] += int(n)
        if found:
            counts = {"passed": c["passed"], "failed": c["failed"] + c["error"], "skipped": c["skipped"],
                      "total": c["passed"] + c["failed"] + c["error"] + c["skipped"]}
    elif framework == "node-test":
        m = dict(_NODE_SUMMARY.findall(stdout))
        if m:
            counts = {"total": int(m.get("tests", 0)), "passed": int(m.get("pass", 0)),
                      "failed": int(m.get("fail", 0)), "skipped": int(m.get("skipped", 0))}
    return counts, results


def run_tests(repo_path: Path, framework: str, extra_files: Optional[dict[str, str]] = None) -> RunResult:
    fw = FRAMEWORKS.get(framework)
    if fw is None:
        return RunResult("blocked", None, "", "", False, 0, {}, [], "Framework is not on the allowlist")
    st = sandbox_status()
    if not st["available"]:
        return RunResult("blocked", None, "", "", False, 0, {}, [], st["reason"])

    name = f"oracle-run-{uuid.uuid4().hex[:16]}"
    tmp = Path(tempfile.mkdtemp(prefix="oracle-sbx-"))
    work = tmp / "repo"
    work_resolved = work.resolve()
    start = time.monotonic()
    try:
        # Copy without following symlinks so the container never sees host paths.
        shutil.copytree(repo_path, work, symlinks=True, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
        for p in list(work.rglob("*")):
            if p.is_symlink():
                p.unlink()
        if extra_files:
            for rel_path, content in extra_files.items():
                dest = (work / rel_path).resolve()
                if work_resolved not in dest.parents:
                    raise ValueError("Invalid generated test file path")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
        argv = build_docker_argv(fw, work, name)
        try:
            proc = subprocess.run(argv, capture_output=True, timeout=settings.SANDBOX_TIMEOUT_SECONDS, env=_docker_env())  # nosec B603
        except subprocess.TimeoutExpired as e:
            out, t1 = _cap(e.stdout or b"")
            err, t2 = _cap(e.stderr or b"")
            return RunResult("timeout", None, out, err + f"\n[ORACLE] Killed after {settings.SANDBOX_TIMEOUT_SECONDS}s timeout.",
                             t1 or t2, time.monotonic() - start, {}, [])
        out, t1 = _cap(proc.stdout)
        err, t2 = _cap(proc.stderr)
        counts, results = parse_output(framework, out)
        if proc.returncode == 125:
            return RunResult("error", proc.returncode, out, err, t1 or t2, time.monotonic() - start, counts, results,
                             "Docker could not start the sandbox container (is the image built? see docs).")
        if framework == "pytest" and proc.returncode == 5:
            return RunResult("error", 5, out, err, t1 or t2, time.monotonic() - start, counts, results,
                             "pytest found no tests in this repository. Add test_*.py files, or generate them from Requirements.")
        status = "passed" if proc.returncode == 0 else "failed"
        if proc.returncode == 137:
            err += "\n[ORACLE] Container was killed (likely memory limit exceeded)."
        return RunResult(status, proc.returncode, out, err, t1 or t2, time.monotonic() - start, counts, results)
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=20, env=_docker_env())  # nosec B603 B607
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- diagnostics & repair

_ENV_SANDBOX_LINE_RE = re.compile(r"^\s*SANDBOX_ENABLED\s*=")
_MEM_LIMIT_RE = re.compile(r"^\d+(?:\.\d+)?[bkmgBKMG]?$")


def _safe_err(msg: str) -> str:
    """Redact secrets and strip Windows/Unix absolute paths from user-facing messages."""
    cleaned = redact_sensitive_data(msg or "")
    cleaned = re.sub(r"[A-Za-z]:\\[^\s'\";]+", "<path>", cleaned)
    cleaned = re.sub(r"/(?:home|Users|var|etc|tmp|app|opt)/[^\s'\";]+", "<path>", cleaned)
    return cleaned.strip()


def validate_sandbox_config() -> tuple[bool, str]:
    try:
        cpu = float(settings.SANDBOX_CPU_LIMIT)
        if cpu <= 0:
            return False, "SANDBOX_CPU_LIMIT must be greater than 0."
    except (TypeError, ValueError):
        return False, "SANDBOX_CPU_LIMIT must be a valid positive number."
    if not _MEM_LIMIT_RE.match(str(settings.SANDBOX_MEMORY_LIMIT or "").strip()):
        return False, "SANDBOX_MEMORY_LIMIT must be a valid Docker memory limit (e.g. 512m)."
    if int(settings.SANDBOX_PIDS_LIMIT) < 1:
        return False, "SANDBOX_PIDS_LIMIT must be at least 1."
    if int(settings.SANDBOX_TIMEOUT_SECONDS) < 1:
        return False, "SANDBOX_TIMEOUT_SECONDS must be at least 1."
    if int(settings.SANDBOX_MAX_OUTPUT_BYTES) < 1024:
        return False, "SANDBOX_MAX_OUTPUT_BYTES must be at least 1024 bytes."
    if not str(settings.SANDBOX_PYTHON_IMAGE or "").strip():
        return False, "SANDBOX_PYTHON_IMAGE must not be empty."
    if not str(settings.SANDBOX_NODE_IMAGE or "").strip():
        return False, "SANDBOX_NODE_IMAGE must not be empty."
    return True, "Resource limits and sandbox settings are valid."


def _count_sandbox_enabled_in_env(env_path: Path) -> int:
    if not env_path.exists():
        return 0
    raw = env_path.read_bytes()
    text = raw.decode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8", errors="replace")
    return sum(1 for line in text.splitlines() if _ENV_SANDBOX_LINE_RE.match(line))


def enable_sandbox_in_env(env_path: Optional[Path] = None) -> None:
    """Atomically set SANDBOX_ENABLED=true in backend/.env, preserving encoding, line endings, comments, and other keys."""
    global _ENV_MTIME_NS
    target = env_path or BACKEND_ENV_FILE
    if not target.exists():
        raise SandboxConfigError("Backend configuration file (.env) does not exist.")

    raw = target.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    newline = "\r\n" if b"\r\n" in raw else "\n"
    trailing_newline = raw.endswith((b"\n", b"\r"))
    encoding = "utf-8-sig" if has_bom else "utf-8"

    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError as exc:
        raise SandboxConfigError("Backend configuration file (.env) is not valid UTF-8.") from exc

    lines = text.splitlines()
    match_indices = [i for i, line in enumerate(lines) if _ENV_SANDBOX_LINE_RE.match(line)]
    if len(match_indices) > 1:
        raise SandboxConfigError(
            "Duplicate SANDBOX_ENABLED entries detected in backend/.env. Remove duplicate entries before enabling."
        )

    if len(match_indices) == 1:
        lines[match_indices[0]] = "SANDBOX_ENABLED=true"
    else:
        lines.append("SANDBOX_ENABLED=true")

    new_text = newline.join(lines) + (newline if trailing_newline or not lines else "")
    new_bytes = new_text.encode(encoding)

    tmp_path: Optional[Path] = None
    try:
        fd, tmp_name = tempfile.mkstemp(prefix=".env.tmp.", dir=str(target.parent))
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "wb") as handle:
            handle.write(new_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
        tmp_path = None
        _ENV_MTIME_NS = target.stat().st_mtime_ns
    except OSError as exc:
        raise SandboxConfigError("Failed to write updated SANDBOX_ENABLED setting to backend/.env.") from exc
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def _inspect_image(image_name: str) -> tuple[bool, str]:
    try:
        r = subprocess.run(
            ["docker", "image", "inspect", image_name],  # nosec B603 B607
            capture_output=True, text=True, timeout=15, env=_docker_env(),
        )
        if r.returncode == 0:
            return True, ""
        return False, _safe_err(r.stderr or r.stdout or "Image not found")
    except (subprocess.SubprocessError, OSError) as exc:
        return False, _safe_err(str(exc))


def run_diagnostics(project_repo_path: Optional[Path] = None) -> dict:
    """Run all 8 non-short-circuiting sandbox diagnostics checks without exposing secrets or host paths."""
    _sync_sandbox_setting_from_env()
    checks: list[dict] = []

    detected = detect_frameworks(project_repo_path) if project_repo_path and project_repo_path.exists() else []
    node_needed = any(d["framework"] == "node-test" for d in detected)

    # 1. Docker CLI
    cli_ok = shutil.which("docker") is not None
    checks.append({
        "key": "docker_cli",
        "label": "Docker CLI",
        "status": "ok" if cli_ok else "error",
        "code": "OK" if cli_ok else "DOCKER_CLI_MISSING",
        "explanation": "Docker CLI is installed and available on PATH." if cli_ok else "Docker CLI was not found on the server.",
        "recommended_action": "" if cli_ok else "Install Docker Desktop and ensure the docker command is available on PATH.",
    })

    # 2. Docker Engine connectivity
    engine_ok = False
    engine_ver = ""
    engine_err = ""
    if cli_ok:
        try:
            r = subprocess.run(
                ["docker", "info", "--format", "{{.ServerVersion}}"],  # nosec B603 B607
                capture_output=True, text=True, timeout=15, env=_docker_env(),
            )
            if r.returncode == 0 and r.stdout.strip():
                engine_ok = True
                engine_ver = r.stdout.strip()
            else:
                engine_err = _safe_err(r.stderr or r.stdout or "Docker Engine is not responding.")
        except (subprocess.SubprocessError, OSError) as exc:
            engine_err = _safe_err(str(exc))
    else:
        engine_err = "Skipped because Docker CLI is missing."

    checks.append({
        "key": "docker_engine",
        "label": "Docker Engine",
        "status": "ok" if engine_ok else "error",
        "code": "OK" if engine_ok else "DOCKER_ENGINE_UNAVAILABLE",
        "explanation": f"Docker Engine {engine_ver} is running." if engine_ok else (engine_err or "Docker Engine is stopped or unreachable."),
        "recommended_action": "" if engine_ok else "Start Docker Desktop and wait until Docker Engine is running, then retry.",
    })

    # 3. Python sandbox image
    py_ok = False
    if engine_ok:
        py_ok, _ = _inspect_image(settings.SANDBOX_PYTHON_IMAGE)
    checks.append({
        "key": "python_image",
        "label": "Python sandbox image",
        "status": "ok" if py_ok else "error",
        "code": "OK" if py_ok else "PYTHON_IMAGE_MISSING",
        "explanation": f"{settings.SANDBOX_PYTHON_IMAGE} is built and ready." if py_ok else (
            f"Image {settings.SANDBOX_PYTHON_IMAGE} is not built locally." if engine_ok else "Cannot inspect Python image while Docker Engine is unavailable."
        ),
        "recommended_action": "" if py_ok else "Use Repair Environment to build the Python sandbox image automatically.",
    })

    # 4. Node.js sandbox image (only required if node-test is needed)
    node_ok = False
    if engine_ok:
        node_ok, _ = _inspect_image(settings.SANDBOX_NODE_IMAGE)
    node_status = "ok" if node_ok else ("error" if node_needed else "warn")
    checks.append({
        "key": "node_image",
        "label": "Node.js sandbox image",
        "status": node_status,
        "code": "OK" if node_ok else ("NODE_IMAGE_MISSING_REQUIRED" if node_needed else "NODE_IMAGE_NOT_PULLED"),
        "explanation": (
            f"{settings.SANDBOX_NODE_IMAGE} is available locally."
            if node_ok
            else (
                f"{settings.SANDBOX_NODE_IMAGE} is missing and is required for detected node:test suites."
                if node_needed
                else f"{settings.SANDBOX_NODE_IMAGE} is not pulled locally (only needed for Node.js tests)."
            )
        ),
        "recommended_action": "" if node_ok else (
            "Use Repair Environment with Node.js support to pull the Node.js sandbox image."
            if node_needed
            else "No action needed unless you run tests on a Node.js repository."
        ),
    })

    # 5. SANDBOX_ENABLED configuration
    dup_count = _count_sandbox_enabled_in_env(BACKEND_ENV_FILE)
    enabled_ok = bool(settings.SANDBOX_ENABLED) and dup_count <= 1
    if dup_count > 1:
        enabled_code = "SANDBOX_ENV_DUPLICATE"
        enabled_expl = "Multiple SANDBOX_ENABLED entries exist in backend/.env."
        enabled_act = "Remove duplicate SANDBOX_ENABLED lines from backend/.env, then retry."
    elif settings.SANDBOX_ENABLED:
        enabled_code = "OK"
        enabled_expl = "SANDBOX_ENABLED is set to true."
        enabled_act = ""
    else:
        enabled_code = "SANDBOX_DISABLED"
        enabled_expl = "Test execution is currently disabled (SANDBOX_ENABLED=false)."
        enabled_act = "Use Repair Environment to enable SANDBOX_ENABLED=true safely."
    checks.append({
        "key": "sandbox_enabled",
        "label": "Sandbox configuration flag",
        "status": "ok" if enabled_ok else "error",
        "code": enabled_code,
        "explanation": enabled_expl,
        "recommended_action": enabled_act,
    })

    # 6. Resource limits & config validation
    cfg_ok, cfg_msg = validate_sandbox_config()
    checks.append({
        "key": "config_limits",
        "label": "Resource limits & isolation",
        "status": "ok" if cfg_ok else "error",
        "code": "OK" if cfg_ok else "SANDBOX_CONFIG_INVALID",
        "explanation": cfg_msg if not cfg_ok else (
            f"Limits active: CPU {settings.SANDBOX_CPU_LIMIT}, memory {settings.SANDBOX_MEMORY_LIMIT}, "
            f"PIDs {settings.SANDBOX_PIDS_LIMIT}, timeout {settings.SANDBOX_TIMEOUT_SECONDS}s, network none."
        ),
        "recommended_action": "" if cfg_ok else "Fix invalid sandbox resource limit settings in backend configuration.",
    })

    # 7. Backend permissions & Docker execution readiness
    perm_issues: list[str] = []
    if not PYTHON_DOCKERFILE.exists():
        perm_issues.append("Sandbox Dockerfile definition is missing.")
    if BACKEND_ENV_FILE.exists() and not os.access(BACKEND_ENV_FILE, os.R_OK | os.W_OK):
        perm_issues.append("Backend configuration file is not writable.")
    if cli_ok and not engine_ok and ("permission denied" in engine_err.lower() or "access is denied" in engine_err.lower()):
        perm_issues.append("Backend process lacks permission to access the Docker daemon socket/pipe.")
    perm_ok = len(perm_issues) == 0
    checks.append({
        "key": "execution_health",
        "label": "Backend & Docker permissions",
        "status": "ok" if perm_ok else "error",
        "code": "OK" if perm_ok else "BACKEND_PERMISSION_ERROR",
        "explanation": "Backend permissions and sandbox build files are valid." if perm_ok else " ".join(perm_issues),
        "recommended_action": "" if perm_ok else "Ensure Docker permissions and backend configuration permissions are granted.",
    })

    # 8. Overall operational status
    operational = cli_ok and engine_ok and py_ok and enabled_ok and cfg_ok and perm_ok and (not node_needed or node_ok)
    if operational:
        overall_code = "OPERATIONAL"
        overall_expl = "Docker sandbox is verified and ready for approval-gated test execution."
        overall_act = ""
    else:
        first_err = next((c for c in checks if c["status"] == "error"), None)
        overall_code = first_err["code"] if first_err else "SANDBOX_NOT_READY"
        overall_expl = first_err["explanation"] if first_err else "Sandbox is not ready."
        overall_act = first_err["recommended_action"] if first_err else "Run Repair Environment to resolve configuration issues."

    checks.append({
        "key": "overall",
        "label": "Test runner operational status",
        "status": "ok" if operational else "error",
        "code": overall_code,
        "explanation": overall_expl,
        "recommended_action": overall_act,
    })

    return {
        "operational": operational,
        "node_needed": node_needed,
        "can_repair": cli_ok and engine_ok,
        "limits": limits(),
        "checks": checks,
    }


def _copy_job(job: dict) -> dict:
    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "initiated_by": job["initiated_by"],
        "include_node": job["include_node"],
        "started_at": job["started_at"],
        "completed_at": job["completed_at"],
        "error": job["error"],
        "steps": [dict(s) for s in job["steps"]],
        "diagnostics": job["diagnostics"],
    }


def get_repair_job(job_id: str) -> Optional[dict]:
    with _REPAIR_LOCK:
        job = _REPAIR_JOBS.get(job_id)
        return _copy_job(job) if job else None


def get_latest_repair_job() -> Optional[dict]:
    with _REPAIR_LOCK:
        if _ACTIVE_REPAIR_JOB_ID and _ACTIVE_REPAIR_JOB_ID in _REPAIR_JOBS:
            return _copy_job(_REPAIR_JOBS[_ACTIVE_REPAIR_JOB_ID])
        if not _REPAIR_JOBS:
            return None
        latest = list(_REPAIR_JOBS.values())[-1]
        return _copy_job(latest)


def _update_step(job_id: str, step_key: str, status: str, detail: str) -> None:
    with _REPAIR_LOCK:
        job = _REPAIR_JOBS.get(job_id)
        if not job:
            return
        for s in job["steps"]:
            if s["key"] == step_key:
                s["status"] = status
                s["detail"] = _safe_err(detail) if status == "error" else detail
                break


def _run_repair_worker(job_id: str, user_id: int, include_node: bool, project_repo_path: Optional[Path]) -> None:
    global _ACTIVE_REPAIR_JOB_ID
    final_status = "failed"
    final_error: Optional[str] = None
    final_diag: Optional[dict] = None

    try:
        # Step 1: Docker CLI & Engine
        _update_step(job_id, "docker_engine", "running", "Verifying Docker CLI and Engine connectivity...")
        if shutil.which("docker") is None:
            raise RuntimeError("Docker CLI is not installed on the server. Install Docker Desktop first.")
        try:
            eng = subprocess.run(
                ["docker", "info", "--format", "{{.ServerVersion}}"],  # nosec B603 B607
                capture_output=True, text=True, timeout=15, env=_docker_env(),
            )
        except (subprocess.SubprocessError, OSError) as exc:
            raise RuntimeError(f"Docker Engine check failed: {_safe_err(str(exc))}") from exc
        if eng.returncode != 0 or not eng.stdout.strip():
            raise RuntimeError("Docker Engine is stopped or unreachable. Start Docker Desktop and try again.")
        _update_step(job_id, "docker_engine", "ok", f"Docker Engine {eng.stdout.strip()} is running.")

        # Step 2: Python sandbox image
        _update_step(job_id, "python_image", "running", f"Checking {settings.SANDBOX_PYTHON_IMAGE}...")
        py_ok, _ = _inspect_image(settings.SANDBOX_PYTHON_IMAGE)
        if not py_ok:
            if not PYTHON_DOCKERFILE.exists():
                raise RuntimeError("Python sandbox Dockerfile is missing.")
            _update_step(job_id, "python_image", "running", f"Building {settings.SANDBOX_PYTHON_IMAGE}...")
            try:
                build = subprocess.run(
                    ["docker", "build", "-t", settings.SANDBOX_PYTHON_IMAGE, "-f", str(PYTHON_DOCKERFILE), str(SANDBOX_DIR)],  # nosec B603 B607
                    capture_output=True, text=True, timeout=300, env=_docker_env(),
                )
            except (subprocess.SubprocessError, OSError) as exc:
                raise RuntimeError(f"Failed to build Python sandbox image: {_safe_err(str(exc))}") from exc
            if build.returncode != 0:
                raise RuntimeError(f"Python sandbox image build failed: {_safe_err(build.stderr or build.stdout)}")
            py_ok_after, _ = _inspect_image(settings.SANDBOX_PYTHON_IMAGE)
            if not py_ok_after:
                raise RuntimeError("Python sandbox image could not be verified after build.")
            _update_step(job_id, "python_image", "ok", f"Built and verified {settings.SANDBOX_PYTHON_IMAGE}.")
        else:
            _update_step(job_id, "python_image", "ok", f"{settings.SANDBOX_PYTHON_IMAGE} is already available.")

        # Step 3: Node.js sandbox image (only when requested/needed)
        if include_node:
            _update_step(job_id, "node_image", "running", f"Checking {settings.SANDBOX_NODE_IMAGE}...")
            node_ok, _ = _inspect_image(settings.SANDBOX_NODE_IMAGE)
            if not node_ok:
                _update_step(job_id, "node_image", "running", f"Pulling {settings.SANDBOX_NODE_IMAGE}...")
                try:
                    pull = subprocess.run(
                        ["docker", "pull", settings.SANDBOX_NODE_IMAGE],  # nosec B603 B607
                        capture_output=True, text=True, timeout=300, env=_docker_env(),
                    )
                except (subprocess.SubprocessError, OSError) as exc:
                    raise RuntimeError(f"Failed to pull Node.js sandbox image: {_safe_err(str(exc))}") from exc
                if pull.returncode != 0:
                    raise RuntimeError(f"Node.js sandbox image pull failed: {_safe_err(pull.stderr or pull.stdout)}")
                _update_step(job_id, "node_image", "ok", f"Pulled and verified {settings.SANDBOX_NODE_IMAGE}.")
            else:
                _update_step(job_id, "node_image", "ok", f"{settings.SANDBOX_NODE_IMAGE} is already available.")
        else:
            _update_step(job_id, "node_image", "skipped", "Skipped (Node.js image is only pulled when Node.js tests are needed).")

        # Step 4: Validate sandbox configuration before enabling
        _update_step(job_id, "validate_config", "running", "Validating sandbox limits and security settings...")
        cfg_ok, cfg_msg = validate_sandbox_config()
        if not cfg_ok:
            raise RuntimeError(cfg_msg)
        _update_step(job_id, "validate_config", "ok", cfg_msg)

        # Step 5: Enable SANDBOX_ENABLED=true only after Engine, Python image, and config pass
        _update_step(job_id, "enable_sandbox", "running", "Enabling SANDBOX_ENABLED=true in configuration...")
        enable_sandbox_in_env()
        settings.SANDBOX_ENABLED = True
        _update_step(job_id, "enable_sandbox", "ok", "SANDBOX_ENABLED=true saved atomically and reloaded.")

        # Step 6: Re-run diagnostics
        _update_step(job_id, "verify_diagnostics", "running", "Running post-repair diagnostics...")
        final_diag = run_diagnostics(project_repo_path)
        if not final_diag["operational"]:
            raise RuntimeError("Post-repair diagnostics reported remaining issues.")
        _update_step(job_id, "verify_diagnostics", "ok", "Sandbox verified as operational.")
        final_status = "completed"
    except Exception as exc:
        final_error = _safe_err(str(exc)) or "Sandbox repair failed."
        with _REPAIR_LOCK:
            job = _REPAIR_JOBS.get(job_id)
            if job:
                for s in job["steps"]:
                    if s["status"] == "running":
                        s["status"] = "error"
                        s["detail"] = final_error
                    elif s["status"] == "pending":
                        s["status"] = "skipped"
                        s["detail"] = "Skipped due to earlier failure."
        try:
            final_diag = run_diagnostics(project_repo_path)
        except Exception:
            final_diag = None
    finally:
        with _REPAIR_LOCK:
            job = _REPAIR_JOBS.get(job_id)
            if job:
                job["status"] = final_status
                job["error"] = final_error
                job["diagnostics"] = final_diag
                job["completed_at"] = datetime.now(timezone.utc).isoformat()
            if _ACTIVE_REPAIR_JOB_ID == job_id:
                _ACTIVE_REPAIR_JOB_ID = None
        try:
            with SessionLocal() as db:
                audit(
                    db, user_id,
                    "sandbox.repair.completed" if final_status == "completed" else "sandbox.repair.failed",
                    None,
                    {"job_id": job_id, "status": final_status},
                )
        except Exception:
            logger.warning("Failed to record sandbox repair audit event for job %s", job_id)


def start_repair_job(
    user_id: int,
    username: str,
    include_node: bool = False,
    project_repo_path: Optional[Path] = None,
) -> dict:
    """Start an asynchronous sandbox repair job if none is active."""
    global _ACTIVE_REPAIR_JOB_ID
    with _REPAIR_LOCK:
        if _ACTIVE_REPAIR_JOB_ID is not None:
            active = _REPAIR_JOBS.get(_ACTIVE_REPAIR_JOB_ID)
            if active and active["status"] == "running":
                raise RepairConflictError("A sandbox repair operation is already in progress.")
        job_id = uuid.uuid4().hex[:16]
        job = {
            "job_id": job_id,
            "status": "running",
            "initiated_by": username,
            "include_node": bool(include_node),
            "started_at": datetime.now(timezone.utc).isoformat(),
            "completed_at": None,
            "error": None,
            "diagnostics": None,
            "steps": [
                {"key": "docker_engine", "label": "Verify Docker Engine", "status": "pending", "detail": "Waiting..."},
                {"key": "python_image", "label": "Build/verify Python sandbox image", "status": "pending", "detail": "Waiting..."},
                {"key": "node_image", "label": "Check/pull Node.js sandbox image", "status": "pending", "detail": "Waiting..."},
                {"key": "validate_config", "label": "Validate sandbox configuration", "status": "pending", "detail": "Waiting..."},
                {"key": "enable_sandbox", "label": "Enable SANDBOX_ENABLED=true", "status": "pending", "detail": "Waiting..."},
                {"key": "verify_diagnostics", "label": "Re-run sandbox diagnostics", "status": "pending", "detail": "Waiting..."},
            ],
        }
        _REPAIR_JOBS[job_id] = job
        _ACTIVE_REPAIR_JOB_ID = job_id
        snapshot = _copy_job(job)

    threading.Thread(
        target=_run_repair_worker,
        args=(job_id, user_id, bool(include_node), project_repo_path),
        daemon=True,
    ).start()
    return snapshot
