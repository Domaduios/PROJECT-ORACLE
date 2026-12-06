"""
Intelligent source-driven test plan & test case generator with quality validation.

Inspects the actual repository (Python AST, JS/ESM functions, PHP/HTML endpoints,
existing developer tests, and latest analysis findings) to generate grounded,
reviewable test cases with non-tautological assertions, without modifying the
original repository.
"""
from __future__ import annotations

import ast
import hashlib
import re
from pathlib import Path
from typing import Optional

from app.models import AnalysisJob

_SKIP_DIRS = {".git", "node_modules", "__pycache__", "venv", ".venv", "dist", "build", ".next"}
_JS_FUNC_RE = re.compile(r"(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)")
_PHP_FUNC_RE = re.compile(r"function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)")

_TAUTOLOGY_PATTERNS = (
    re.compile(r"assert\s+res\s+is\s+not\s+None\s+or\s+res\s+is\s+None"),
    re.compile(r"assert\s+True\b"),
    re.compile(r"assert\s+1\s*==\s*1\b"),
)

_NUM_TOKENS = {"count", "num", "n", "id", "index", "idx", "port", "size", "limit", "age", "qty", "amount", "price", "burst", "arrival", "priority", "x", "y", "a", "b"}
_LIST_TOKENS = {"items", "list", "arr", "rows", "procs", "processes", "values", "numbers"}
_DICT_TOKENS = {"dict", "map", "cfg", "config", "payload", "data", "obj", "metrics", "res", "result", "analysis"}
_BOOL_TOKENS = {"flag", "enable", "enabled", "active", "use"}


def _safe_ident(raw: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]+", "_", raw).strip("_").lower()
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"t_{cleaned}"
    return cleaned[:80]


def _inspect_python_contract(node: ast.FunctionDef, module_func_names: set[str]) -> dict:
    """Inspect a Python function AST for return contracts, per-param usage, nested fixtures, and I/O."""
    arg_names = [a.arg for a in node.args.args if a.arg not in ("self", "cls")]
    arg_set = set(arg_names)

    has_return_value = False
    return_type: Optional[str] = None
    return_dict_keys: list[str] = []
    uses_stdin_or_argv = False
    requires_complex_fixture = False
    complexity_reason = ""

    param_kinds: dict[str, str] = {}
    param_keys: dict[str, set[str]] = {a: set() for a in arg_names}
    loop_var_to_param: dict[str, str] = {}
    unconditional_use_on_first_arg = False

    # Check top-level body statements for unconditional subscript/len/iteration on first arg
    if arg_names:
        first_arg = arg_names[0]
        for stmt in node.body:
            if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
                continue  # docstring
            if isinstance(stmt, ast.If):
                break  # guarded by conditional
            for sub in ast.walk(stmt):
                if isinstance(sub, ast.Subscript) and isinstance(sub.value, ast.Name) and sub.value.id == first_arg:
                    unconditional_use_on_first_arg = True
                elif isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == "len":
                    if sub.args and isinstance(sub.args[0], ast.Name) and sub.args[0].id == first_arg:
                        unconditional_use_on_first_arg = True
                elif isinstance(sub, ast.ListComp):
                    for gen in sub.generators:
                        if isinstance(gen.iter, ast.Name) and gen.iter.id == first_arg:
                            unconditional_use_on_first_arg = True
            break

    for sub in ast.walk(node):
        if isinstance(sub, ast.Return) and sub.value is not None:
            if not (isinstance(sub.value, ast.Constant) and sub.value.value is None):
                has_return_value = True
            if isinstance(sub.value, ast.Dict):
                return_type = "dict"
                for k in sub.value.keys:
                    if isinstance(k, ast.Constant) and isinstance(k.value, str):
                        return_dict_keys.append(k.value)
            elif isinstance(sub.value, ast.List):
                return_type = return_type or "list"
            elif isinstance(sub.value, ast.Tuple):
                return_type = return_type or "tuple"
            elif isinstance(sub.value, ast.Constant) and isinstance(sub.value.value, bool):
                return_type = return_type or "bool"
        elif isinstance(sub, ast.Attribute) and sub.attr in ("stdin", "argv"):
            uses_stdin_or_argv = True
        elif isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == "input":
            uses_stdin_or_argv = True
        elif isinstance(sub, ast.For):
            if isinstance(sub.iter, ast.Name) and sub.iter.id in arg_set and isinstance(sub.target, ast.Name):
                loop_var_to_param[sub.target.id] = sub.iter.id
                param_kinds.setdefault(sub.iter.id, "list")
            elif isinstance(sub.iter, ast.Call) and isinstance(sub.iter.func, ast.Attribute):
                if sub.iter.func.attr in ("values", "items") and isinstance(sub.iter.func.value, ast.Name) and sub.iter.func.value.id in arg_set:
                    requires_complex_fixture = True
                    complexity_reason = f"Iterates nested dictionary `.{sub.iter.func.attr}()` on `{sub.iter.func.value.id}`."
        elif isinstance(sub, ast.comprehension):
            if isinstance(sub.iter, ast.Name) and sub.iter.id in arg_set and isinstance(sub.target, ast.Name):
                loop_var_to_param[sub.target.id] = sub.iter.id
                param_kinds.setdefault(sub.iter.id, "list")
            elif isinstance(sub.iter, ast.Call) and isinstance(sub.iter.func, ast.Attribute):
                if sub.iter.func.attr in ("values", "items") and isinstance(sub.iter.func.value, ast.Name) and sub.iter.func.value.id in arg_set:
                    requires_complex_fixture = True
                    complexity_reason = f"Iterates nested dictionary `.{sub.iter.func.attr}()` on `{sub.iter.func.value.id}`."
        elif isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id in module_func_names and sub.func.id != node.name:
            # Orchestrator / pipeline function calling sibling module functions with its parameters
            if any(isinstance(a, ast.Name) and a.id in arg_set for a in sub.args):
                requires_complex_fixture = True
                complexity_reason = f"Delegates parameters to sibling pipeline function `{sub.func.id}()` requiring domain fixtures."

    for sub in ast.walk(node):
        if isinstance(sub, ast.Subscript):
            # Nested subscript like r['metrics']['avg_waiting'] or names[winner]
            if isinstance(sub.value, ast.Subscript):
                requires_complex_fixture = True
                complexity_reason = "Requires nested dictionary/index structure that cannot be safely inferred from single-function AST."
            if isinstance(sub.value, ast.Name):
                vname = sub.value.id
                if vname in arg_set and isinstance(sub.slice, ast.Constant) and isinstance(sub.slice.value, str):
                    param_kinds[vname] = "dict"
                    param_keys[vname].add(sub.slice.value)
                elif vname in loop_var_to_param and isinstance(sub.slice, ast.Constant) and isinstance(sub.slice.value, str):
                    pname = loop_var_to_param[vname]
                    param_kinds[pname] = "list_of_dicts"
                    param_keys[pname].add(sub.slice.value)
                elif isinstance(sub.slice, ast.Name) and sub.slice.id in arg_set and vname not in arg_set:
                    # Indexing into a local lookup dict like names[winner]
                    requires_complex_fixture = True
                    complexity_reason = f"Requires parameter `{sub.slice.id}` to match keys of internal lookup `{vname}`."

    return {
        "has_return_value": has_return_value,
        "return_type": return_type,
        "return_dict_keys": return_dict_keys[:5],
        "uses_stdin_or_argv": uses_stdin_or_argv,
        "requires_complex_fixture": requires_complex_fixture,
        "complexity_reason": complexity_reason,
        "param_kinds": param_kinds,
        "param_keys": {k: sorted(v) for k, v in param_keys.items()},
        "unconditional_use_on_first_arg": unconditional_use_on_first_arg,
    }


def _infer_py_arg(arg_name: str, contract: dict, mode: str = "normal") -> str:
    tokens = set(re.split(r"_+", arg_name.lower()))
    pkind = contract.get("param_kinds", {}).get(arg_name)
    pkeys = contract.get("param_keys", {}).get(arg_name, [])

    if mode == "invalid":
        return "None"

    if mode == "boundary":
        if pkind in ("list", "list_of_dicts") or (tokens & _LIST_TOKENS):
            return "[]"
        if pkind == "dict" or (tokens & _DICT_TOKENS):
            return "{}"
        if tokens & _NUM_TOKENS:
            return "0"
        if tokens & _BOOL_TOKENS:
            return "False"
        return '""'

    # Normal mode
    if pkind == "list_of_dicts":
        item = "{" + ", ".join(
            f"{k!r}: 4" if "burst" in k or "prio" in k else (f"{k!r}: 0" if "arr" in k else f"{k!r}: 1")
            for k in (pkeys[:6] or ["value"])
        ) + "}"
        return f"[{item}]"
    if pkind == "dict":
        return "{" + ", ".join(
            f"{k!r}: 'Uniform'" if "type" in k else (f"{k!r}: True" if k.startswith(("is_", "has_", "same_")) else f"{k!r}: 1")
            for k in (pkeys[:8] or ["key"])
        ) + "}"
    if tokens & _NUM_TOKENS:
        return "2"
    if tokens & _LIST_TOKENS:
        return "[1, 2]"
    if tokens & _DICT_TOKENS:
        return "{}"
    if tokens & _BOOL_TOKENS or any(arg_name.lower().startswith(p) for p in ("is_", "has_")):
        return "True"
    return '"sample"'


def _build_pytest_case_code(
    rel_path: str,
    func_name: str,
    arg_names: list[str],
    contract: dict,
    test_name: str,
    mode: str,
) -> Optional[str]:
    if contract["uses_stdin_or_argv"] or not contract["has_return_value"] or contract["requires_complex_fixture"]:
        return None
    if mode == "invalid" and not contract["unconditional_use_on_first_arg"]:
        return None

    args_str = ", ".join(_infer_py_arg(a, contract, mode) for a in arg_names)
    mod_loader = (
        f"    import importlib.util, pathlib, pytest\n"
        f"    target = pathlib.Path('/work') / {rel_path!r}\n"
        f"    spec = importlib.util.spec_from_file_location('oracle_target', target)\n"
        f"    mod = importlib.util.module_from_spec(spec)\n"
        f"    try:\n"
        f"        spec.loader.exec_module(mod)\n"
        f"    except ImportError as exc:\n"
        f"        pytest.skip(f'Runtime dependency unavailable in sandbox: {{exc}}')\n"
        f"    fn = getattr(mod, {func_name!r})\n"
    )

    if mode == "invalid":
        call_block = (
            f"    with pytest.raises((TypeError, ValueError, KeyError, AttributeError, ZeroDivisionError, IndexError)):\n"
            f"        fn({args_str})\n"
        )
    elif mode == "boundary" and arg_names and contract.get("param_kinds", {}).get(arg_names[0]) == "list_of_dicts":
        call_block = (
            f"    with pytest.raises((ZeroDivisionError, ValueError, IndexError)):\n"
            f"        fn({args_str})\n"
        )
    else:
        assertions = ["    res = fn(" + args_str + ")", "    assert res is not None"]
        if contract["return_type"] == "dict":
            assertions.append("    assert isinstance(res, dict)")
            for k in contract["return_dict_keys"][:3]:
                assertions.append(f"    assert {k!r} in res")
        elif contract["return_type"] in ("list", "tuple", "bool"):
            assertions.append(f"    assert isinstance(res, {contract['return_type']})")
        call_block = "\n".join(assertions) + "\n"

    return f"def {test_name}():\n{mod_loader}{call_block}"


def validate_generated_test_case(case: dict, repo_path: Path) -> dict:
    """Quality-validation gate: verify target file/symbol exists and reject tautological or empty tests."""
    rel = case.get("target_file") or ""
    target = (repo_path / rel).resolve()
    repo_root = repo_path.resolve()
    target_exists = target.is_file() and (repo_root in target.parents or target == repo_root)

    symbol = case.get("target_symbol")
    symbol_exists = False
    if target_exists and symbol:
        text = target.read_text(encoding="utf-8", errors="replace")
        if rel.endswith(".py"):
            try:
                tree = ast.parse(text)
                names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
                symbol_exists = symbol in names or symbol in text
            except SyntaxError:
                symbol_exists = symbol in text
        else:
            symbol_exists = symbol in text

    code = (case.get("code") or "").strip()
    is_tautology = any(pat.search(code) for pat in _TAUTOLOGY_PATTERNS)
    has_assertion = ("assert " in code) or ("pytest.raises" in code) or ("assert." in code)

    if case.get("origin") == "existing":
        quality_status = "passed" if target_exists else "rejected"
        assertion_quality = "developer_written"
    elif not target_exists or not symbol_exists:
        quality_status = "rejected"
        assertion_quality = "invalid_target"
        case["executable"] = False
        case["review_status"] = "not_executable"
        case["non_executable_reason"] = "Target file or symbol could not be verified in the repository."
    elif case.get("executable"):
        if not code or is_tautology or not has_assertion:
            quality_status = "needs_manual_review"
            assertion_quality = "weak_or_tautological"
            case["executable"] = False
            case["review_status"] = "not_executable"
            case["non_executable_reason"] = "Quality gate flagged test as weak or lacking a verifiable assertion; manual review required."
        else:
            quality_status = "passed"
            assertion_quality = "verified_contract"
    else:
        quality_status = "needs_manual_review"
        assertion_quality = "manual_review"

    assumptions = list(case.get("assumptions") or [])
    assumptions.append(
        f"Quality gate: {quality_status} · target_verified={target_exists and (symbol_exists or case.get('origin') == 'existing')} · assertion_quality={assertion_quality}"
    )
    case["assumptions"] = assumptions
    return case


def _extract_existing_tests(repo_path: Path) -> list[dict]:
    cases: list[dict] = []
    for p in sorted(repo_path.rglob("test_*.py"))[:50]:
        if any(part in _SKIP_DIRS for part in p.parts):
            continue
        rel = p.relative_to(repo_path).as_posix()
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                cases.append({
                    "name": node.name,
                    "description": f"Existing developer-written pytest test `{node.name}`.",
                    "target_file": rel,
                    "target_symbol": node.name,
                    "category": "regression",
                    "priority": "high",
                    "expected_behavior": "Passes without regressions when executed via pytest.",
                    "reason": "Discovered existing test function in repository.",
                    "origin": "existing",
                    "executable": True,
                    "non_executable_reason": None,
                    "assumptions": ["Maintained by repository author."],
                    "code": None,
                    "nodeid": f"{rel}::{node.name}",
                    "review_status": "approved",
                })
    return cases


def generate_test_plan(repo_path: Path, analysis_job: Optional[AnalysisJob] = None) -> dict:
    """Analyze source files, generate grounded cases, and run quality validation."""
    if not repo_path or not repo_path.exists():
        raise ValueError("Repository path does not exist.")

    files: list[Path] = []
    for p in sorted(repo_path.rglob("*")):
        if p.is_file() and not any(part in _SKIP_DIRS for part in p.parts):
            files.append(p)
            if len(files) >= 300:
                break

    languages: set[str] = set()
    entry_points: list[str] = []
    findings_by_file: dict[str, list[dict]] = {}
    if analysis_job and analysis_job.findings:
        for f in analysis_job.findings:
            fp = str(f.get("file_path") or "")
            if fp:
                findings_by_file.setdefault(fp, []).append(f)

    cases: list[dict] = _extract_existing_tests(repo_path)
    used_names: set[str] = {c["name"] for c in cases}

    def unique_name(base: str) -> str:
        cand = _safe_ident(base)
        i = 2
        while cand in used_names:
            cand = f"{_safe_ident(base)}_{i}"
            i += 1
        used_names.add(cand)
        return cand

    for p in files:
        rel = p.relative_to(repo_path).as_posix()
        ext = p.suffix.lower()
        if p.name in ("main.py", "app.py", "server.py", "index.php", "index.html", "server.js"):
            entry_points.append(rel)

        if ext == ".py" and not (p.name.startswith("test_") or p.name.endswith("_test.py")):
            languages.add("python")
            try:
                src = p.read_text(encoding="utf-8", errors="replace")
                tree = ast.parse(src)
            except SyntaxError:
                continue
            module_funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
            file_findings = findings_by_file.get(rel, [])
            for node in tree.body:
                if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
                    continue
                arg_names = [a.arg for a in node.args.args if a.arg not in ("self", "cls")]
                if len(arg_names) > 5:
                    continue
                contract = _inspect_python_contract(node, module_funcs)

                if contract["uses_stdin_or_argv"] or not contract["has_return_value"] or contract["requires_complex_fixture"]:
                    tname = unique_name(f"test_{p.stem}_{node.name}_manual")
                    reason_detail = (
                        contract["complexity_reason"]
                        if contract["requires_complex_fixture"]
                        else "Function performs CLI/stdin/side-effect operations without a deterministic return contract."
                    )
                    cases.append({
                        "name": tname,
                        "description": f"Manual / integration review for `{node.name}` in `{rel}`.",
                        "target_file": rel,
                        "target_symbol": node.name,
                        "category": "integration",
                        "priority": "medium",
                        "expected_behavior": f"`{node.name}` satisfies its domain contract with realistic integration fixtures.",
                        "reason": reason_detail,
                        "origin": "ai_generated",
                        "executable": False,
                        "non_executable_reason": f"{reason_detail} Marked for manual review instead of guessing inputs.",
                        "assumptions": ["Requires domain-specific integration fixture or CLI harness."],
                        "code": None,
                        "nodeid": None,
                        "review_status": "not_executable",
                    })
                    continue

                for mode, cat, prio, desc_tpl, exp_tpl, reason_tpl in [
                    (
                        "normal", "normal", "high",
                        f"Verify `{node.name}` returns the expected contract on representative valid inputs in `{rel}`.",
                        f"`{node.name}` returns a valid {contract['return_type'] or 'non-None'} result.",
                        f"Covers primary execution path and return contract of `{node.name}`.",
                    ),
                    (
                        "boundary", "boundary", "medium",
                        f"Verify `{node.name}` behavior on boundary/empty inputs (`0`, `\"\"`, `[]`, `{{}}`).",
                        f"`{node.name}` handles boundary values or raises an explicit error instead of returning corrupted output.",
                        "Boundary inputs expose division-by-zero, empty-collection, and off-by-one defects.",
                    ),
                    (
                        "invalid", "invalid_input", "medium",
                        f"Verify `{node.name}` rejects `None`/invalid inputs with an explicit exception.",
                        "Raises TypeError, ValueError, KeyError, AttributeError, IndexError, or ZeroDivisionError.",
                        "Validates defensive error handling on unexpected caller input.",
                    ),
                ]:
                    if mode in ("boundary", "invalid") and not arg_names:
                        continue
                    tname = unique_name(f"test_{p.stem}_{node.name}_{mode}")
                    code = _build_pytest_case_code(rel, node.name, arg_names, contract, tname, mode)
                    if not code:
                        continue
                    cases.append({
                        "name": tname,
                        "description": desc_tpl,
                        "target_file": rel,
                        "target_symbol": node.name,
                        "category": cat,
                        "priority": prio,
                        "expected_behavior": exp_tpl,
                        "reason": reason_tpl,
                        "origin": "ai_generated",
                        "executable": True,
                        "non_executable_reason": None,
                        "assumptions": [
                            "Contract inferred from Python AST return/subscript statements.",
                            "Third-party imports not present in the sandbox image will cleanly skip.",
                        ],
                        "code": code,
                        "nodeid": f"tests/test_oracle_generated.py::{tname}",
                        "review_status": "needs_review",
                    })
                    if len(cases) >= 24:
                        break
            if file_findings and len(cases) < 24:
                f0 = file_findings[0]
                tname = unique_name(f"test_regression_{p.stem}_{f0.get('rule_id', 'finding')}")
                cases.append({
                    "name": tname,
                    "description": f"Regression review for finding `{f0.get('title', 'Static finding')}` in `{rel}`.",
                    "target_file": rel,
                    "target_symbol": f0.get("rule_id") or p.stem,
                    "category": "regression",
                    "priority": str(f0.get("severity") or "high").lower(),
                    "expected_behavior": "Source code passes static/runtime safety checks without regression.",
                    "reason": f"Linked to static analysis finding: {f0.get('title', 'Security/Quality finding')}.",
                    "origin": "ai_generated",
                    "executable": False,
                    "non_executable_reason": "Static finding regression requires human code review or integration setup.",
                    "assumptions": ["Derived from latest static analysis finding."],
                    "code": None,
                    "nodeid": None,
                    "review_status": "not_executable",
                })

        elif ext in (".js", ".mjs") and not (p.name.endswith(".test.js") or p.name.endswith(".test.mjs")):
            languages.add("javascript")
            src = p.read_text(encoding="utf-8", errors="replace")
            has_dom = any(tok in src for tok in ("document.", "window.", "localStorage", "sessionStorage", "fetch("))
            for m in list(_JS_FUNC_RE.finditer(src))[:4]:
                fn_name = m.group(1)
                if fn_name.startswith("_"):
                    continue
                tname = unique_name(f"test_{p.stem}_{fn_name}_js")
                cases.append({
                    "name": tname,
                    "description": f"Verify {'browser/UI' if has_dom else 'JavaScript'} function `{fn_name}` in `{rel}`.",
                    "target_file": rel,
                    "target_symbol": fn_name,
                    "category": "integration" if has_dom else "normal",
                    "priority": "medium",
                    "expected_behavior": f"`{fn_name}` behaves according to its module contract without uncaught errors.",
                    "reason": f"Identified JS function `{fn_name}` in `{rel}`.",
                    "origin": "ai_generated",
                    "executable": False,
                    "non_executable_reason": (
                        "Targets browser DOM/Web APIs not available in isolated Node.js CLI container."
                        if has_dom
                        else "No deterministic return contract inferred for automatic Node.js assertion; marked for manual review."
                    ),
                    "assumptions": ["Requires browser DOM or explicit expected-output specification."],
                    "code": None,
                    "nodeid": None,
                    "review_status": "not_executable",
                })
                if len(cases) >= 24:
                    break

        elif ext == ".php":
            languages.add("php")
            src = p.read_text(encoding="utf-8", errors="replace")
            for m in list(_PHP_FUNC_RE.finditer(src))[:3]:
                fn_name = m.group(1)
                tname = unique_name(f"test_{p.stem}_{fn_name}_php")
                cases.append({
                    "name": tname,
                    "description": f"Verify PHP handler/function `{fn_name}` in `{rel}`.",
                    "target_file": rel,
                    "target_symbol": fn_name,
                    "category": "edge_case",
                    "priority": "medium",
                    "expected_behavior": f"`{fn_name}` validates inputs and avoids injection/error leaks.",
                    "reason": f"Identified PHP function `{fn_name}` in `{rel}`.",
                    "origin": "ai_generated",
                    "executable": False,
                    "non_executable_reason": "PHP runtime and HTTP server are not included in the isolated Python/Node Docker sandbox.",
                    "assumptions": ["Requires PHP runtime / HTTP integration environment."],
                    "code": None,
                    "nodeid": None,
                    "review_status": "not_executable",
                })
                if len(cases) >= 24:
                    break

    cases = [validate_generated_test_case(c, repo_path) for c in cases]

    if not cases and files:
        sample = files[0].relative_to(repo_path).as_posix()
        cases.append({
            "name": unique_name("test_repository_smoke_review"),
            "description": f"Manual architecture and entry-point review for `{sample}`.",
            "target_file": sample,
            "target_symbol": files[0].name,
            "category": "normal",
            "priority": "low",
            "expected_behavior": "Entry point and static assets load without syntax or runtime errors.",
            "reason": "Repository contains no directly callable Python/Node unit functions.",
            "origin": "ai_generated",
            "executable": False,
            "non_executable_reason": "No isolated Python or Node.js functions passed automated quality validation.",
            "assumptions": ["Requires manual or browser-based verification."],
            "code": None,
            "nodeid": None,
            "review_status": "not_executable",
        })

    has_py_exec = any(c["executable"] and (c["target_file"].endswith(".py")) for c in cases)
    has_js_exec = any(c["executable"] and c["target_file"].endswith((".js", ".mjs")) for c in cases)
    framework = "pytest" if has_py_exec else ("node-test" if has_js_exec else "manual")

    snapshot_hash = hashlib.sha256(
        "|".join(p.relative_to(repo_path).as_posix() for p in files).encode("utf-8")
    ).hexdigest()[:16]

    exec_count = sum(1 for c in cases if c["executable"])
    manual_count = len(cases) - exec_count
    summary = (
        f"Generated {len(cases)} source-grounded test case(s) across {len(files)} inspected file(s): "
        f"{exec_count} executable in Docker ({framework}), {manual_count} requiring manual/external review."
    )

    return {
        "title": f"Test Plan · {framework.upper()}",
        "framework": framework,
        "summary": summary,
        "source_snapshot": {
            "languages": sorted(languages),
            "entry_points": entry_points[:10],
            "files_inspected": len(files),
            "repo_hash": snapshot_hash,
        },
        "cases": cases,
    }


def build_extra_files_for_plan(plan_framework: str, approved_cases: list) -> dict[str, str]:
    """Build isolated temporary test file contents for approved AI-generated cases."""
    ai_exec = [c for c in approved_cases if c.origin == "ai_generated" and c.executable and c.code]
    if not ai_exec:
        return {}
    if plan_framework == "pytest":
        header = "# Auto-generated by PROJECT ORACLE in isolated temporary workspace.\n"
        body = "\n\n".join(c.code.strip() for c in ai_exec)
        return {"tests/test_oracle_generated.py": header + body + "\n"}
    if plan_framework == "node-test":
        header = "import test from 'node:test';\nimport assert from 'node:assert/strict';\n\n"
        body = "\n\n".join(c.code.strip() for c in ai_exec)
        return {"tests/oracle_generated.test.mjs": header + body + "\n"}
    return {}
