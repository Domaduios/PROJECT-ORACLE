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
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.core.security import redact_sensitive_data

logger = logging.getLogger("oracle.sandbox")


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


def sandbox_status() -> dict:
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


def run_tests(repo_path: Path, framework: str) -> RunResult:
    fw = FRAMEWORKS.get(framework)
    if fw is None:
        return RunResult("blocked", None, "", "", False, 0, {}, [], "Framework is not on the allowlist")
    st = sandbox_status()
    if not st["available"]:
        return RunResult("blocked", None, "", "", False, 0, {}, [], st["reason"])

    name = f"oracle-run-{uuid.uuid4().hex[:16]}"
    tmp = Path(tempfile.mkdtemp(prefix="oracle-sbx-"))
    work = tmp / "repo"
    start = time.monotonic()
    try:
        # Copy without following symlinks so the container never sees host paths.
        shutil.copytree(repo_path, work, symlinks=True, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
        for p in list(work.rglob("*")):
            if p.is_symlink():
                p.unlink()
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
