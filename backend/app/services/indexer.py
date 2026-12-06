"""
Lightweight, deterministic repository indexer for immediate project initialization.

Runs right after ZIP upload, GitHub import, or GitHub sync without executing
repository code or invoking expensive AI/AST passes. Computes real file counts,
extension distribution, language breakdown, and line statistics (total, code,
blank, and comment lines) from supported source files.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from app.services.analyzer import CONFIG_FILES, LANG_BY_EXT

IGNORED_DIRS = {
    ".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build",
    ".next", ".pytest_cache", ".mypy_cache", "coverage", ".tox", "target",
}
BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".svg",
    ".pdf", ".zip", ".tar", ".gz", ".7z", ".rar",
    ".pyc", ".pyo", ".pyd", ".so", ".dll", ".exe", ".bin", ".class", ".jar",
    ".woff", ".woff2", ".ttf", ".eot", ".mp3", ".mp4", ".wav", ".db", ".sqlite",
}
MAX_INDEX_FILES = 5000
MAX_LINE_SCAN_BYTES = 1024 * 1024  # 1 MB per source file


def _count_source_lines(text: str, lang: str) -> tuple[int, int, int, int]:
    """Return (total_lines, code_lines, blank_lines, comment_lines) for a source file."""
    lines = text.splitlines()
    total = len(lines)
    blank = 0
    comment = 0

    if lang == "python":
        in_doc: str | None = None
        for raw in lines:
            s = raw.strip()
            if not s:
                blank += 1
                continue
            if in_doc:
                comment += 1
                if in_doc in s:
                    in_doc = None
                continue
            if s.startswith("#"):
                comment += 1
                continue
            if s.startswith('"""') or s.startswith("'''"):
                delim = '"""' if s.startswith('"""') else "'''"
                comment += 1
                if s.count(delim) == 1:
                    in_doc = delim
                continue
    elif lang in ("javascript", "typescript", "java"):
        in_block = False
        for raw in lines:
            s = raw.strip()
            if not s:
                blank += 1
                continue
            if in_block:
                comment += 1
                if "*/" in s:
                    in_block = False
                continue
            if s.startswith("//"):
                comment += 1
                continue
            if s.startswith("/*"):
                comment += 1
                if "*/" not in s[2:]:
                    in_block = True
                continue
    else:
        for raw in lines:
            if not raw.strip():
                blank += 1

    code = max(0, total - blank - comment)
    return total, code, blank, comment


def _read_text_safe(p: Path) -> str | None:
    try:
        if p.stat().st_size > MAX_LINE_SCAN_BYTES:
            return None
        raw = p.read_bytes()
    except OSError:
        return None
    if b"\x00" in raw[:4096]:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        try:
            return raw.decode("latin-1")
        except UnicodeDecodeError:
            return None


def index_repository(root: Path) -> dict:
    """Walk `root` safely and return file counts, line stats, languages, extensions, and capabilities."""
    if not root.exists() or not root.is_dir():
        return {
            "discovered_files": 0,
            "supported_files": 0,
            "unsupported_files": 0,
            "unreadable_files": 0,
            "total_bytes": 0,
            "total_lines": 0,
            "code_lines": 0,
            "blank_lines": 0,
            "comment_lines": 0,
            "languages": {},
            "extensions": {},
            "config_files": [],
            "capabilities": {
                "static_analysis": False,
                "ast_python": False,
                "heuristic_js_ts_java": False,
            },
            "sample_files": [],
            "indexed_at": datetime.now(timezone.utc).isoformat(),
        }

    discovered = 0
    supported = 0
    unsupported = 0
    unreadable = 0
    total_bytes = 0
    total_lines = 0
    code_lines = 0
    blank_lines = 0
    comment_lines = 0
    languages: dict[str, int] = {}
    extensions: dict[str, int] = {}
    config_files: list[str] = []
    sample_files: list[str] = []

    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not p.is_file():
            continue
        try:
            rel_parts = p.relative_to(root).parts
        except ValueError:
            continue
        if any(part in IGNORED_DIRS for part in rel_parts):
            continue

        discovered += 1
        rel = p.relative_to(root).as_posix()
        try:
            total_bytes += p.stat().st_size
        except OSError:
            pass

        ext = p.suffix.lower() or "(no ext)"
        extensions[ext] = extensions.get(ext, 0) + 1

        if len(sample_files) < 30:
            sample_files.append(rel)

        if p.name in CONFIG_FILES and len(config_files) < 50:
            config_files.append(rel)

        lang = LANG_BY_EXT.get(p.suffix.lower())
        if lang:
            supported += 1
            languages[lang] = languages.get(lang, 0) + 1
            if p.suffix.lower() not in BINARY_EXTENSIONS:
                txt = _read_text_safe(p)
                if txt is None:
                    unreadable += 1
                else:
                    t, c, b, cm = _count_source_lines(txt, lang)
                    total_lines += t
                    code_lines += c
                    blank_lines += b
                    comment_lines += cm
        else:
            unsupported += 1

        if discovered >= MAX_INDEX_FILES:
            break

    has_py = languages.get("python", 0) > 0
    has_other = any(languages.get(k, 0) > 0 for k in ("javascript", "typescript", "java"))

    # Top extensions sorted descending (keep up to 15)
    sorted_extensions = dict(sorted(extensions.items(), key=lambda kv: (-kv[1], kv[0]))[:15])

    return {
        "discovered_files": discovered,
        "supported_files": supported,
        "unsupported_files": unsupported,
        "unreadable_files": unreadable,
        "total_bytes": total_bytes,
        "total_lines": total_lines,
        "code_lines": code_lines,
        "blank_lines": blank_lines,
        "comment_lines": comment_lines,
        "languages": languages,
        "extensions": sorted_extensions,
        "config_files": config_files,
        "capabilities": {
            "static_analysis": supported > 0,
            "ast_python": has_py,
            "heuristic_js_ts_java": has_other,
        },
        "sample_files": sample_files,
        "indexed_at": datetime.now(timezone.utc).isoformat(),
    }


def initialize_project_source(project, repo_dir: Path) -> dict:
    """Index `repo_dir` and update `project` lifecycle & metadata fields."""
    project.lifecycle_status = "indexing"
    meta = index_repository(repo_dir)
    project.source_metadata = meta
    project.last_indexed_at = datetime.now(timezone.utc)
    project.lifecycle_status = "ready_for_analysis"
    project.lifecycle_error = None
    return meta
