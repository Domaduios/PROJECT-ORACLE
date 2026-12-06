"""
Deterministic repository analyzer.

Facts (imports, symbols, findings with exact line numbers) come only from
this module. AI may later *explain/prioritise* them but never invents lines.

Coverage:
  - Python: full AST via the standard-library `ast` module.
  - JavaScript / TypeScript / Java: HEURISTIC regex scanning (no AST).
    Imports are usually accurate; findings may include false positives and
    will miss constructs such as dynamic imports built from variables.
  - Config files (package.json, requirements.txt, pyproject.toml, pom.xml):
    listed and declared dependencies extracted where simple.
"""
from __future__ import annotations

import ast
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePosixPath
from typing import Optional

from app.core.security import redact_sensitive_data

ANALYZER_VERSION = "oracle-static-1.0"
MAX_FILE_BYTES = 512 * 1024
MAX_FILES = 3000

LANG_BY_EXT = {
    ".py": "python",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".java": "java",
}
CONFIG_FILES = {"package.json", "requirements.txt", "pyproject.toml", "pom.xml", "build.gradle", "setup.py", "Dockerfile"}

LANGUAGE_COVERAGE = {
    "python": {"mode": "ast", "limitations": "Full syntax tree via Python's ast module. Dynamic imports (importlib, __import__) are not resolved. Files with syntax errors are reported and skipped."},
    "javascript": {"mode": "heuristic", "limitations": "Regex-based scanning, not a parser. Static import/require detected; dynamic or computed imports, re-exports through barrels, and path aliases (tsconfig paths) may be missed. Findings may be false positives inside strings/comments."},
    "typescript": {"mode": "heuristic", "limitations": "Same as JavaScript. Type-only imports are counted as dependencies. tsconfig path aliases are not resolved."},
    "java": {"mode": "heuristic", "limitations": "Regex-based. `import` statements mapped to files by package path; wildcard imports map to the package directory only. Same-package references without import are not detected."},
}


@dataclass
class Finding:
    rule_id: str
    category: str  # security | bug | maintainability | quality | architecture
    severity: str  # critical | high | medium | low | info
    title: str
    explanation: str
    file_path: str
    line_start: Optional[int]
    line_end: Optional[int]
    evidence: Optional[str]
    confidence: float  # 0-1, rule-level confidence that this is a true issue
    recommendation: str
    analyzer: str = ANALYZER_VERSION
    detection: str = "ast"  # ast | heuristic

    def to_dict(self) -> dict:
        d = asdict(self)
        d["provenance"] = {"analyzer": self.analyzer, "detection": self.detection, "source": "static-analysis"}
        return d


@dataclass
class FileInfo:
    path: str
    language: str
    lines: int
    symbols: list[str] = field(default_factory=list)
    raw_imports: list[str] = field(default_factory=list)
    parse_error: Optional[str] = None


def _evidence(lines: list[str], start: int, end: Optional[int] = None) -> str:
    end = end or start
    snippet = "\n".join(lines[max(start - 1, 0): min(end, start + 4)])
    return redact_sensitive_data(snippet)[:600]


# ---------------------------------------------------------------- Python (AST)

class _PyVisitor(ast.NodeVisitor):
    def __init__(self, path: str, lines: list[str]):
        self.path, self.lines = path, lines
        self.findings: list[Finding] = []
        self.imports: list[str] = []
        self.symbols: list[str] = []

    def _add(self, node: ast.AST, **kw):
        start = getattr(node, "lineno", None)
        end = getattr(node, "end_lineno", start)
        self.findings.append(Finding(file_path=self.path, line_start=start, line_end=end,
                                     evidence=_evidence(self.lines, start, end) if start else None, **kw))

    def visit_Import(self, node):
        for a in node.names:
            self.imports.append(a.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        # Record "pkg.name" per imported name; resolution falls back to "pkg"
        # so `from shop import pricing` maps to shop/pricing.py when it exists.
        prefix = "." * node.level
        mod = node.module or ""
        for a in node.names:
            if a.name == "*":
                self.imports.append(prefix + mod)
            else:
                self.imports.append(prefix + (f"{mod}.{a.name}" if mod else a.name) + "|" + prefix + mod)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.symbols.append(f"def {node.name}")
        length = (node.end_lineno or node.lineno) - node.lineno + 1
        if length > 80:
            self.findings.append(Finding(
                rule_id="PY-LONG-FUNC", category="maintainability", severity="low",
                title=f"Long function `{node.name}` ({length} lines)",
                explanation="Very long functions are harder to test and review.",
                file_path=self.path, line_start=node.lineno, line_end=node.lineno,
                evidence=_evidence(self.lines, node.lineno), confidence=0.9,
                recommendation="Consider extracting cohesive steps into helper functions."))
        for d in node.args.defaults + node.args.kw_defaults:
            if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                self._add(d, rule_id="PY-MUTABLE-DEFAULT", category="bug", severity="medium",
                          title=f"Mutable default argument in `{node.name}`",
                          explanation="Default values are evaluated once; a mutable default is shared across calls.",
                          confidence=0.95, recommendation="Use None as the default and create the object inside the function.")
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self.symbols.append(f"class {node.name}")
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.type is None:
            self._add(node, rule_id="PY-BARE-EXCEPT", category="bug", severity="medium",
                      title="Bare `except:` clause",
                      explanation="Catches everything including KeyboardInterrupt/SystemExit and hides real errors.",
                      confidence=0.95, recommendation="Catch specific exceptions, e.g. `except ValueError:`.")
        elif len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
            self._add(node, rule_id="PY-SWALLOWED-EXC", category="quality", severity="low",
                      title="Exception silently swallowed",
                      explanation="`except ...: pass` hides failures and makes debugging difficult.",
                      confidence=0.8, recommendation="Log the exception or handle it explicitly.")
        self.generic_visit(node)

    def visit_Call(self, node):
        name = _call_name(node.func)
        if name in ("eval", "exec"):
            self._add(node, rule_id="PY-EVAL", category="security", severity="high",
                      title=f"Use of `{name}()`",
                      explanation="Evaluating dynamic code can lead to arbitrary code execution if any input is attacker-controlled.",
                      confidence=0.85, recommendation="Avoid eval/exec; use ast.literal_eval or explicit parsing.")
        elif name in ("pickle.loads", "pickle.load", "yaml.load"):
            if name == "yaml.load" and any(k.arg == "Loader" and "Safe" in ast.unparse(k.value) for k in node.keywords):
                pass
            else:
                self._add(node, rule_id="PY-UNSAFE-DESERIALIZE", category="security", severity="high",
                          title=f"Unsafe deserialization via `{name}`",
                          explanation="Deserializing untrusted data with pickle/yaml.load can execute arbitrary code.",
                          confidence=0.8, recommendation="Use json, or yaml.safe_load for YAML.")
        elif name in ("os.system", "os.popen") or (
            name.startswith("subprocess.") and any(k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True for k in node.keywords)
        ):
            self._add(node, rule_id="PY-SHELL-EXEC", category="security", severity="high",
                      title=f"Shell command execution (`{name}`)",
                      explanation="Running commands through a shell enables command injection if arguments include user input.",
                      confidence=0.75, recommendation="Use subprocess.run([...]) with an argument list and shell=False.")
        elif name.endswith(".execute") and node.args:
            q = node.args[0]
            if isinstance(q, ast.JoinedStr) or (isinstance(q, ast.BinOp) and isinstance(q.op, (ast.Add, ast.Mod))) or (
                isinstance(q, ast.Call) and _call_name(q.func).endswith(".format")
            ):
                self._add(node, rule_id="PY-SQL-INJECTION", category="security", severity="critical",
                          title="SQL query built with string formatting",
                          explanation="Interpolating values into SQL text allows SQL injection.",
                          confidence=0.8, recommendation="Use parameterized queries: cursor.execute(sql, params).")
        elif name in ("requests.get", "requests.post") and not any(k.arg == "timeout" for k in node.keywords):
            self._add(node, rule_id="PY-NO-TIMEOUT", category="quality", severity="low",
                      title=f"`{name}` without timeout",
                      explanation="HTTP calls without a timeout can hang indefinitely.",
                      confidence=0.9, recommendation="Pass timeout=..., e.g. timeout=10.")
        self.generic_visit(node)

    def visit_Assign(self, node):
        for t in node.targets:
            if isinstance(t, ast.Name) and re.search(r"(?i)(password|secret|api_?key|token)$", t.id):
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str) and len(node.value.value) >= 6:
                    self._add(node, rule_id="PY-HARDCODED-SECRET", category="security", severity="high",
                              title=f"Possible hard-coded secret `{t.id}`",
                              explanation="Credentials in source code leak through version control and builds.",
                              confidence=0.7, recommendation="Load secrets from environment variables or a secret manager.")
        self.generic_visit(node)

    def visit_Assert(self, node):
        self.generic_visit(node)


def _call_name(func: ast.AST) -> str:
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        base = _call_name(func.value)
        return f"{base}.{func.attr}" if base else func.attr
    return ""


def _analyze_python(path: str, text: str) -> tuple[FileInfo, list[Finding]]:
    lines = text.splitlines()
    info = FileInfo(path=path, language="python", lines=len(lines))
    try:
        tree = ast.parse(text, filename=path)
    except SyntaxError as e:
        info.parse_error = f"SyntaxError line {e.lineno}: {e.msg}"
        return info, [Finding(rule_id="PY-SYNTAX", category="bug", severity="high", title="File does not parse",
                              explanation=f"Python reported: {e.msg}", file_path=path, line_start=e.lineno, line_end=e.lineno,
                              evidence=_evidence(lines, e.lineno) if e.lineno else None, confidence=1.0,
                              recommendation="Fix the syntax error; the file was excluded from further analysis.")]
    v = _PyVisitor(path, lines)
    v.visit(tree)
    info.raw_imports, info.symbols = v.imports, v.symbols[:200]
    return info, v.findings


# ---------------------------------------------------------- JS/TS/Java (heuristic)

_JS_IMPORT = re.compile(r"""(?:import\s+(?:[\w*\s{},]*\s+from\s+)?|export\s+[\w*\s{},]*\s+from\s+|require\(\s*|import\(\s*)['"]([^'"]+)['"]""")
_JS_SYMBOL = re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(function|class|const|interface|type)\s+([A-Za-z_$][\w$]*)", re.M)
_JAVA_IMPORT = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+(?:\.\*)?)\s*;", re.M)
_JAVA_PACKAGE = re.compile(r"^\s*package\s+([\w.]+)\s*;", re.M)
_JAVA_SYMBOL = re.compile(r"^\s*(?:public\s+|private\s+|protected\s+)?(?:abstract\s+|final\s+)?(class|interface|enum|record)\s+(\w+)", re.M)

_JS_RULES = [
    ("JS-EVAL", re.compile(r"\beval\s*\(|new\s+Function\s*\("), "security", "high", "Dynamic code evaluation",
     "eval/new Function can execute attacker-controlled code.", "Remove eval; parse data with JSON.parse or explicit logic.", 0.7),
    ("JS-INNERHTML", re.compile(r"\.innerHTML\s*=|dangerouslySetInnerHTML"), "security", "medium", "Raw HTML injection sink",
     "Assigning untrusted strings as HTML can cause XSS.", "Use textContent / React children, or sanitize with a vetted library.", 0.6),
    ("JS-CHILD-PROCESS", re.compile(r"\b(?:child_process|execSync|exec)\s*\(\s*[`'\"].*\$\{"), "security", "high", "Shell command built from template string",
     "Interpolating values into shell commands enables command injection.", "Use execFile/spawn with an argument array.", 0.6),
    ("JS-SQL-CONCAT", re.compile(r"""(?i)\.(?:query|execute)\s*\(\s*[`'"](?:SELECT|INSERT|UPDATE|DELETE)[^`'"]*(?:\$\{|['"]\s*\+)"""), "security", "critical",
     "SQL built by string concatenation", "Concatenated SQL allows injection.", "Use parameterized queries / placeholders.", 0.7),
    ("JS-HARDCODED-SECRET", re.compile(r"""(?i)\b(?:api_?key|secret|password|token)\s*[:=]\s*['"][^'"\s]{8,}['"]"""), "security", "high",
     "Possible hard-coded secret", "Credentials in source leak through version control and bundles.", "Move to server-side environment variables.", 0.55),
    ("JS-CONSOLE-LOG", re.compile(r"\bconsole\.log\("), "quality", "info", "console.log left in code",
     "Debug logging can leak data and adds noise in production.", "Remove or replace with a structured logger.", 0.5),
    ("JS-LOOSE-EQ", re.compile(r"[^=!]==[^=]"), "quality", "low", "Loose equality (==)",
     "`==` performs type coercion that can cause subtle bugs.", "Use === / !==.", 0.4),
]
_JAVA_RULES = [
    ("JAVA-SQL-CONCAT", re.compile(r"""(?i)(?:executeQuery|executeUpdate|prepareStatement|createStatement\(\)\.execute)\s*\(\s*"[^"]*"\s*\+"""), "security", "critical",
     "SQL built by string concatenation", "Concatenated SQL allows injection.", "Use PreparedStatement with ? placeholders.", 0.7),
    ("JAVA-RUNTIME-EXEC", re.compile(r"Runtime\.getRuntime\(\)\.exec\("), "security", "high", "Runtime.exec usage",
     "Executing OS commands can enable command injection.", "Use ProcessBuilder with fixed arguments and validate inputs.", 0.6),
    ("JAVA-EMPTY-CATCH", re.compile(r"catch\s*\([^)]*\)\s*\{\s*\}"), "quality", "low", "Empty catch block",
     "Swallowed exceptions hide failures.", "Log or handle the exception.", 0.8),
    ("JAVA-PRINTSTACK", re.compile(r"\.printStackTrace\(\)"), "quality", "info", "printStackTrace()",
     "Stack traces printed to stdout bypass logging and may leak details.", "Use a logger.", 0.6),
]


def _strip_line_comment(line: str) -> str:
    s = line.lstrip()
    return "" if s.startswith("//") or s.startswith("*") or s.startswith("/*") else line


def _scan_rules(path: str, lines: list[str], rules) -> list[Finding]:
    out: list[Finding] = []
    for i, line in enumerate(lines, start=1):
        code = _strip_line_comment(line)
        if not code:
            continue
        for rid, rx, cat, sev, title, expl, rec, conf in rules:
            if rx.search(code):
                out.append(Finding(rule_id=rid, category=cat, severity=sev, title=title, explanation=expl,
                                   file_path=path, line_start=i, line_end=i, evidence=_evidence(lines, i),
                                   confidence=conf, recommendation=rec, detection="heuristic"))
    return out


def _analyze_js(path: str, text: str, lang: str) -> tuple[FileInfo, list[Finding]]:
    lines = text.splitlines()
    info = FileInfo(path=path, language=lang, lines=len(lines))
    info.raw_imports = _JS_IMPORT.findall(text)
    info.symbols = [f"{k} {n}" for k, n in _JS_SYMBOL.findall(text)][:200]
    findings = _scan_rules(path, lines, _JS_RULES)
    # cap noisy info/low rules per file
    capped, counts = [], {}
    for f in findings:
        counts[f.rule_id] = counts.get(f.rule_id, 0) + 1
        if f.severity in ("info", "low") and counts[f.rule_id] > 3:
            continue
        capped.append(f)
    return info, capped


def _analyze_java(path: str, text: str) -> tuple[FileInfo, list[Finding]]:
    lines = text.splitlines()
    info = FileInfo(path=path, language="java", lines=len(lines))
    info.raw_imports = _JAVA_IMPORT.findall(text)
    pkg = _JAVA_PACKAGE.search(text)
    if pkg:
        info.symbols.append(f"package {pkg.group(1)}")
    info.symbols += [f"{k} {n}" for k, n in _JAVA_SYMBOL.findall(text)]
    return info, _scan_rules(path, lines, _JAVA_RULES)


# ------------------------------------------------------------------ resolution

def _resolve_python(imp: str, src: str, py_files: set[str]) -> Optional[str]:
    src_dir = PurePosixPath(src).parent
    if imp.startswith("."):
        level = len(imp) - len(imp.lstrip("."))
        base = src_dir
        for _ in range(level - 1):
            base = base.parent
        rest = imp.lstrip(".")
        cand = base.joinpath(*rest.split(".")) if rest else base
    else:
        cand = PurePosixPath(*imp.split("."))
    for c in (f"{cand}.py", f"{cand}/__init__.py"):
        c = c.lstrip("./") if c.startswith("./") else c
        if c in py_files:
            return c
    # try relative to top-level source dirs (e.g. src/)
    if not imp.startswith("."):
        for f in py_files:
            if f.endswith(f"/{cand}.py") or f.endswith(f"/{cand}/__init__.py"):
                return f
    return None


def _resolve_js(imp: str, src: str, files: set[str]) -> Optional[str]:
    if not imp.startswith("."):
        return None
    base = PurePosixPath(src).parent / imp
    parts: list[str] = []
    for p in base.parts:
        if p == "..":
            if parts:
                parts.pop()
        elif p != ".":
            parts.append(p)
    norm = "/".join(parts)
    for ext in ("", ".ts", ".tsx", ".js", ".jsx", ".mjs", "/index.ts", "/index.tsx", "/index.js"):
        if norm + ext in files:
            return norm + ext
    return None


def _resolve_java(imp: str, files_by_class: dict[str, str], dirs: dict[str, list[str]]) -> list[str]:
    if imp.endswith(".*"):
        return dirs.get(imp[:-2], [])
    f = files_by_class.get(imp)
    return [f] if f else []


# ---------------------------------------------------------------------- driver

def analyze_repository(root: Path) -> dict:
    root = root.resolve()
    infos: dict[str, FileInfo] = {}
    findings: list[Finding] = []
    configs: list[dict] = []
    skipped: list[dict] = []
    n = 0
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(root).as_posix()
        if any(part in {"node_modules", ".git", "__pycache__", "dist", "build", ".venv", "venv"} for part in p.parts):
            continue
        if p.name in CONFIG_FILES:
            configs.append(_parse_config(p, rel))
        lang = LANG_BY_EXT.get(p.suffix.lower())
        if not lang:
            continue
        n += 1
        if n > MAX_FILES:
            skipped.append({"path": rel, "reason": "file limit reached"})
            continue
        if p.stat().st_size > MAX_FILE_BYTES:
            skipped.append({"path": rel, "reason": "file larger than 512 KB"})
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            skipped.append({"path": rel, "reason": "not UTF-8 text"})
            continue
        if lang == "python":
            info, f = _analyze_python(rel, text)
        elif lang == "java":
            info, f = _analyze_java(rel, text)
        else:
            info, f = _analyze_js(rel, text, lang)
        infos[rel] = info
        findings.extend(f)

    graph = _build_graph(infos)
    _augment_web_and_crossfile_graph(root, infos, graph)
    _add_graph_findings(graph, findings)

    by_lang: dict[str, dict] = {}
    for i in infos.values():
        d = by_lang.setdefault(i.language, {"files": 0, "lines": 0, "parse_errors": 0, **LANGUAGE_COVERAGE[i.language]})
        d["files"] += 1
        d["lines"] += i.lines
        d["parse_errors"] += 1 if i.parse_error else 0

    sev_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
    findings.sort(key=lambda f: (sev_order.get(f.severity, 9), f.file_path, f.line_start or 0))
    sev_counts = {s: sum(1 for f in findings if f.severity == s) for s in sev_order}
    cat_counts: dict[str, int] = {}
    for f in findings:
        cat_counts[f.category] = cat_counts.get(f.category, 0) + 1

    metrics = {
        "files_analyzed": len(infos),
        "total_lines": sum(i.lines for i in infos.values()),
        "findings_by_severity": sev_counts,
        "findings_by_category": cat_counts,
        "graph_nodes": len(graph["nodes"]),
        "graph_edges": len(graph["edges"]),
        "external_packages": len([n for n in graph["nodes"] if n["type"] == "external"]),
        "definitions": {
            "files_analyzed": "Source files in supported languages that were read (<=512 KB, UTF-8).",
            "findings_by_severity": "Count of static-analysis rule matches; not a measure of overall code quality.",
            "graph_edges": "Resolved import relationships between files (internal) or to packages (external).",
        },
    }
    return {
        "analyzer": ANALYZER_VERSION,
        "findings": [f.to_dict() for f in findings],
        "metrics": metrics,
        "graph": graph,
        "coverage": {"languages": by_lang, "skipped": skipped[:200], "config_files": configs,
                     "unsupported_note": "Files in other languages were not analyzed."},
        "files": {k: {"language": v.language, "lines": v.lines, "symbols": v.symbols[:50], "parse_error": v.parse_error}
                  for k, v in infos.items()},
    }


def _parse_config(p: Path, rel: str) -> dict:
    out: dict = {"path": rel, "dependencies": []}
    try:
        if p.stat().st_size > MAX_FILE_BYTES:
            return out
        text = p.read_text(encoding="utf-8")
        if p.name == "package.json":
            data = json.loads(text)
            out["dependencies"] = sorted({*data.get("dependencies", {}), *data.get("devDependencies", {})})[:200]
            out["scripts"] = sorted(data.get("scripts", {}).keys())[:50]  # names only; never executed
        elif p.name == "requirements.txt":
            out["dependencies"] = [re.split(r"[<>=!~\[; ]", line.strip())[0] for line in text.splitlines()
                                   if line.strip() and not line.strip().startswith(("#", "-"))][:200]
    except (ValueError, UnicodeDecodeError, OSError):
        out["error"] = "could not parse"
    return out


def _build_graph(infos: dict[str, FileInfo]) -> dict:
    files = set(infos)
    py_files = {f for f in files if f.endswith(".py")}
    js_files = {f for f in files if infos[f].language in ("javascript", "typescript")}
    java_by_class: dict[str, str] = {}
    java_dirs: dict[str, list[str]] = {}
    for f, i in infos.items():
        if i.language == "java":
            pkg = next((s[8:] for s in i.symbols if s.startswith("package ")), None)
            if pkg:
                cls = PurePosixPath(f).stem
                java_by_class[f"{pkg}.{cls}"] = f
                java_dirs.setdefault(pkg, []).append(f)

    nodes = {f: {"id": f, "label": PurePosixPath(f).name, "type": "file", "language": i.language,
                 "lines": i.lines, "group": str(PurePosixPath(f).parent)} for f, i in infos.items()}
    edges: list[dict] = []
    seen = set()
    for f, i in infos.items():
        for imp in i.raw_imports:
            targets: list[str] = []
            external = None
            if i.language == "python":
                full, _, fallback = imp.partition("|")
                t = _resolve_python(full, f, py_files) or (_resolve_python(fallback, f, py_files) if fallback else None)
                if t:
                    targets = [t]
                elif not full.startswith("."):
                    external = full.split(".")[0]
            elif i.language == "java":
                targets = _resolve_java(imp, java_by_class, java_dirs)
                if not targets and not imp.startswith(("java.", "javax.")):
                    external = ".".join(imp.split(".")[:2])
            else:
                t = _resolve_js(imp, f, js_files)
                if t:
                    targets = [t]
                elif not imp.startswith("."):
                    external = "/".join(imp.split("/")[:2]) if imp.startswith("@") else imp.split("/")[0]
            for t in targets:
                if t != f and (f, t) not in seen:
                    seen.add((f, t))
                    edges.append({"source": f, "target": t, "kind": "internal"})
            if external:
                nid = f"pkg:{external}"
                nodes.setdefault(nid, {"id": nid, "label": external, "type": "external", "language": i.language, "lines": 0, "group": "external"})
                if (f, nid) not in seen:
                    seen.add((f, nid))
                    edges.append({"source": f, "target": nid, "kind": "external"})

    indeg = {n: 0 for n in nodes}
    outdeg = {n: 0 for n in nodes}
    for e in edges:
        outdeg[e["source"]] += 1
        indeg[e["target"]] += 1
    for nid, n in nodes.items():
        n["fan_in"], n["fan_out"] = indeg[nid], outdeg[nid]
    return {"nodes": list(nodes.values()), "edges": edges}


def _resolve_web_ref(ref: str, src: str, all_files: set[str]) -> Optional[str]:
    """Resolve a relative HTML/PHP/JS asset or API path against repo files."""
    clean = ref.split("?")[0].split("#")[0].strip().lstrip("/")
    if not clean or clean.startswith(("http://", "https://", "//", "data:")):
        return None
    if clean in all_files:
        return clean
    base = PurePosixPath(src).parent / clean
    parts: list[str] = []
    for p in base.parts:
        if p == "..":
            if parts:
                parts.pop()
        elif p != ".":
            parts.append(p)
    norm = "/".join(parts)
    return norm if norm in all_files else None


def _augment_web_and_crossfile_graph(root: Path, infos: dict[str, FileInfo], graph: dict) -> None:
    """Extract real HTML/PHP/CSS/API/cross-file JS dependencies without inventing edges."""
    web_exts = {".php", ".html", ".htm", ".css"}
    all_files: dict[str, Path] = {}
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.is_symlink():
            continue
        if any(part in {"node_modules", ".git", "__pycache__", "dist", "build", ".venv", "venv"} for part in p.parts):
            continue
        rel = p.relative_to(root).as_posix()
        if p.suffix.lower() in web_exts or rel in infos:
            all_files[rel] = p

    all_set = set(all_files)
    nodes_by_id = {n["id"]: n for n in graph["nodes"]}
    seen = {(e["source"], e["target"]) for e in graph["edges"]}

    def ensure_node(rel: str, lang: str, lines: int = 0) -> None:
        if rel not in nodes_by_id:
            n = {
                "id": rel,
                "label": PurePosixPath(rel).name,
                "type": "file",
                "language": lang,
                "lines": lines,
                "group": str(PurePosixPath(rel).parent),
                "fan_in": 0,
                "fan_out": 0,
            }
            nodes_by_id[rel] = n
            graph["nodes"].append(n)

    def add_edge(src: str, tgt: str, kind: str = "internal", rel_type: str = "import") -> None:
        if src == tgt or (src, tgt) in seen:
            return
        seen.add((src, tgt))
        graph["edges"].append({"source": src, "target": tgt, "kind": kind, "rel": rel_type})

    script_re = re.compile(r"""<script[^>]+src=["']([^"']+)["']""", re.I)
    link_re = re.compile(r"""<link[^>]+href=["']([^"']+\.css[^"']*)["']""", re.I)
    php_inc_re = re.compile(r"""\b(?:require|require_once|include|include_once)\s*(?:\(\s*)?["']([^"']+)["']""", re.I)
    fetch_re = re.compile(r"""(?:fetch|axios\.(?:get|post|put|delete)|\.open\(\s*["'](?:GET|POST|PUT|DELETE)["']\s*,)\s*\(?\s*["']([^"']+)["']""", re.I)

    # 1. Scan HTML / PHP entry points & includes
    for rel, p in all_files.items():
        ext = p.suffix.lower()
        if ext not in (".php", ".html", ".htm"):
            continue
        if p.stat().st_size > MAX_FILE_BYTES:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        lang = "php" if ext == ".php" else "html"
        ensure_node(rel, lang, len(text.splitlines()))

        for m in script_re.finditer(text):
            ref = m.group(1)
            tgt = _resolve_web_ref(ref, rel, all_set)
            if tgt:
                ensure_node(tgt, "javascript", infos[tgt].lines if tgt in infos else 0)
                add_edge(rel, tgt, "internal", "script")
        for m in link_re.finditer(text):
            tgt = _resolve_web_ref(m.group(1), rel, all_set)
            if tgt:
                ensure_node(tgt, "css", 0)
                add_edge(rel, tgt, "internal", "style")
        if ext == ".php":
            for m in php_inc_re.finditer(text):
                tgt = _resolve_web_ref(m.group(1), rel, all_set)
                if tgt:
                    ensure_node(tgt, "php", 0)
                    add_edge(rel, tgt, "internal", "include")

    # 2. Scan JS/TS files for API calls (fetch/xhr) & unique cross-file global function calls
    js_texts: dict[str, str] = {}
    func_defs: dict[str, list[str]] = {}
    def_re = re.compile(r"^\s*(?:async\s+)?function\s+([A-Za-z_$][\w$]{4,})\s*\(", re.M)

    for rel, info in infos.items():
        if info.language not in ("javascript", "typescript"):
            continue
        p = all_files.get(rel) or (root / rel)
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        js_texts[rel] = text
        for m in def_re.finditer(text):
            fn = m.group(1)
            func_defs.setdefault(fn, []).append(rel)
        for m in fetch_re.finditer(text):
            tgt = _resolve_web_ref(m.group(1), rel, all_set)
            if tgt:
                t_ext = PurePosixPath(tgt).suffix.lower()
                ensure_node(tgt, "php" if t_ext == ".php" else "file", 0)
                add_edge(rel, tgt, "internal", "api")

    unique_defs = {fn: owners[0] for fn, owners in func_defs.items() if len(set(owners)) == 1}
    if unique_defs:
        call_re = re.compile(r"\b([A-Za-z_$][\w$]{4,})\s*\(")
        for rel, text in js_texts.items():
            for m in call_re.finditer(text):
                fn = m.group(1)
                owner = unique_defs.get(fn)
                if owner and owner != rel:
                    add_edge(rel, owner, "internal", "calls")

    # 3. Recompute fan_in and fan_out
    indeg = {nid: 0 for nid in nodes_by_id}
    outdeg = {nid: 0 for nid in nodes_by_id}
    for e in graph["edges"]:
        if e["source"] in outdeg:
            outdeg[e["source"]] += 1
        if e["target"] in indeg:
            indeg[e["target"]] += 1
    for nid, n in nodes_by_id.items():
        n["fan_in"], n["fan_out"] = indeg[nid], outdeg[nid]


def _find_cycles(graph: dict, limit: int = 10) -> list[list[str]]:
    adj: dict[str, list[str]] = {}
    for e in graph["edges"]:
        if e["kind"] == "internal":
            adj.setdefault(e["source"], []).append(e["target"])
    cycles, color, stack = [], {}, []

    def dfs(u):
        color[u] = 1
        stack.append(u)
        for v in adj.get(u, []):
            if len(cycles) >= limit:
                break
            if color.get(v) == 1:
                cycles.append(stack[stack.index(v):] + [v])
            elif color.get(v) is None:
                dfs(v)
        stack.pop()
        color[u] = 2

    for n in list(adj):
        if color.get(n) is None and len(cycles) < limit:
            dfs(n)
    return cycles


def _add_graph_findings(graph: dict, findings: list[Finding]) -> None:
    for cyc in _find_cycles(graph):
        findings.append(Finding(
            rule_id="ARCH-CYCLE", category="architecture", severity="medium",
            title=f"Circular import between {len(cyc) - 1} files",
            explanation="Import cycles: " + " → ".join(cyc), file_path=cyc[0], line_start=None, line_end=None,
            evidence=None, confidence=0.9, recommendation="Break the cycle by extracting shared code into a separate module.",
            detection="graph"))
    for n in graph["nodes"]:
        if n["type"] == "file" and n["fan_in"] >= 8:
            findings.append(Finding(
                rule_id="ARCH-HUB", category="architecture", severity="info",
                title=f"High fan-in module ({n['fan_in']} dependents)",
                explanation="Many files depend on this module; changes here have a wide impact radius.",
                file_path=n["id"], line_start=None, line_end=None, evidence=None, confidence=1.0,
                recommendation="Keep its interface stable and well tested.", detection="graph"))


def impact_set(graph: dict, start: str, max_depth: int = 5) -> list[dict]:
    """Files that (transitively) import `start` — i.e. could be affected by changing it."""
    rev: dict[str, list[str]] = {}
    for e in graph["edges"]:
        if e["kind"] == "internal":
            rev.setdefault(e["target"], []).append(e["source"])
    out, frontier, seen = [], [start], {start}
    for depth in range(1, max_depth + 1):
        nxt = []
        for n in frontier:
            for m in rev.get(n, []):
                if m not in seen:
                    seen.add(m)
                    nxt.append(m)
                    out.append({"path": m, "depth": depth})
        frontier = nxt
    return out
