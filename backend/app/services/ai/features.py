"""
AI-backed features with Local AI engine.

Every result carries a `source` ("openai:<model>", "anthropic:<model>",
or "local-ai:ml-engine-v1"). Local AI uses ML/DL/OR algorithms for intelligent
offline analysis.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Optional

logger = logging.getLogger("oracle.ai.features")

from app.services.ai.providers import (
    AIError, BaseProvider, FindingExplanation, ScenarioOut, ScenarioSet, TestSuggestionSet,
    run_structured, wrap_untrusted,
)
from app.services.ai.local_engine import (
    LocalAIProvider,
    local_generate_scenarios,
    local_suggest_tests,
    local_explain_findings,
    local_generate_fix,
    local_generate_improvements,
)
from app.services.analyzer import impact_set

def _extract_json(raw: str) -> dict:
    """Models often wrap JSON in ```json fences or add prose. Pull out the object."""
    if not raw:
        raise ValueError("empty output")
    # Clean markdown fences
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE)
    m = re.search(r"\{[\s\S]*\}", cleaned)
    if not m:
        raise ValueError("no JSON object in model output")
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        # Attempt to handle control chars and unescaped newlines
        return json.loads(m.group(0), strict=False)


_STOP = {"the", "a", "an", "to", "and", "or", "of", "in", "on", "for", "with", "add", "make", "use", "new", "into",
         "from", "by", "be", "is", "it", "that", "this", "should", "we", "our", "change", "support"}


def _keywords(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z0-9_]{2,}", text.lower()) if w not in _STOP}


def candidate_files(graph: Optional[dict], change: str, limit: int = 8) -> list[dict]:
    """Deterministic: files whose path/name matches change keywords, plus their importers."""
    if not graph:
        return []
    kws = _keywords(change)
    direct = []
    for n in graph["nodes"]:
        if n["type"] != "file":
            continue
        name = n["id"].lower()
        if any(k in name or name.split("/")[-1].split(".")[0] in k for k in kws):
            direct.append(n["id"])
    out = [{"path": p, "evidence": "path matches change keywords"} for p in direct[:limit]]
    seen = set(direct)
    for p in direct[:3]:
        for imp in impact_set(graph, p, max_depth=2):
            if imp["path"] not in seen and len(out) < limit * 2:
                seen.add(imp["path"])
                out.append({"path": imp["path"], "evidence": f"imports {p} (depth {imp['depth']})"})
    return out


def _graph_context(graph: Optional[dict], files: list[dict]) -> str:
    if not graph:
        return "No repository graph is available."
    nodes = {n["id"]: n for n in graph["nodes"]}
    lines = [f"Repository: {sum(1 for n in graph['nodes'] if n['type']=='file')} source files, {len(graph['edges'])} import edges."]
    for f in files[:12]:
        n = nodes.get(f["path"], {})
        lines.append(f"- {f['path']} (fan_in={n.get('fan_in')}, fan_out={n.get('fan_out')}; {f['evidence']})")
    hubs = sorted((n for n in graph["nodes"] if n["type"] == "file"), key=lambda n: -n["fan_in"])[:5]
    lines.append("Most-depended-on files: " + ", ".join(f"{h['id']}({h['fan_in']})" for h in hubs))
    return "\n".join(lines)


# ------------------------------------------------------------------ scenarios

def generate_scenarios(provider: BaseProvider, change: str, graph: Optional[dict]) -> tuple[ScenarioSet, list[dict]]:
    files = candidate_files(graph, change)
    if isinstance(provider, LocalAIProvider):
        return local_generate_scenarios(change, graph, files), files
    prompt = f"""A developer proposes this change:
{wrap_untrusted("change_request", change)}

Repository facts extracted by static analysis (trustworthy):
{_graph_context(graph, files)}

Produce 3 distinct, realistic implementation approaches (e.g. minimal patch, refactor, new abstraction).
If fewer than 3 genuinely distinct approaches exist, return fewer and set fewer_than_three_reason.
Scores are 1-10 estimates (complexity: higher = harder; risk: higher = riskier; maintainability: higher = better).
affected_files must only contain paths from the facts above.
JSON schema: {json.dumps(ScenarioSet.model_json_schema())}"""
    result = run_structured(provider, prompt, ScenarioSet)
    known = {n["id"] for n in (graph or {}).get("nodes", [])}
    for s in result.scenarios:  # drop hallucinated paths
        s.affected_files = [p for p in s.affected_files if p in known]
        if s.effort_hours_high < s.effort_hours_low:
            s.effort_hours_low, s.effort_hours_high = s.effort_hours_high, s.effort_hours_low
    return result, files


# ------------------------------------------------------------- test suggestions

def suggest_tests(provider: BaseProvider, title: str, description: str, criteria: Optional[str]) -> TestSuggestionSet:
    if isinstance(provider, LocalAIProvider):
        return local_suggest_tests(title, description, criteria)
    req_text = "Title: " + title + "\nDescription: " + description + "\nAcceptance criteria: " + (criteria or "(none)")
    prompt = f"""Propose test cases for this requirement. Include positive, negative, boundary and (if relevant) security cases.
{wrap_untrusted("requirement", req_text)}
These are suggestions for human review. JSON schema: {json.dumps(TestSuggestionSet.model_json_schema())}"""
    return run_structured(provider, prompt, TestSuggestionSet)


# ----------------------------------------------------------- finding summaries

def explain_findings(provider: BaseProvider, findings: list[dict], metrics: dict) -> FindingExplanation:
    if isinstance(provider, LocalAIProvider) or not findings:
        return local_explain_findings(findings, metrics)
    compact = [{k: f.get(k) for k in ("rule_id", "severity", "title", "file_path", "line_start", "category")} for f in findings[:60]]
    prompt = f"""Static analysis produced these findings (facts; do not add new findings or line numbers):
{wrap_untrusted("findings", json.dumps(compact))}
Write a short prioritised summary for the developer. JSON schema: {json.dumps(FindingExplanation.model_json_schema())}"""
    try:
        return run_structured(provider, prompt, FindingExplanation)
    except Exception:
        # Fall back gracefully to Local AI Engine instead of displaying error to user
        return local_explain_findings(findings, metrics)


# ----------------------------------------------------------- auto-fix & safety

_JS_FUNC_RE = re.compile(
    r"^\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function\s+([A-Za-z_$][\w$]*)|class\s+([A-Za-z_$][\w$]*)|(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>|(?:window\.)?([A-Za-z_$][\w$]*)\s*=\s*function\b)",
    re.M,
)


def _extract_symbols(content: str, file_path: str = "") -> set[str]:
    """Extract function, class, and top-level handler names to detect accidental deletions."""
    symbols: set[str] = set()
    if file_path.endswith(".py"):
        import ast
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    symbols.add(node.name)
            return symbols
        except SyntaxError:
            pass
        for m in re.finditer(r"^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)", content, re.M):
            symbols.add(m.group(1))
        return symbols

    for m in _JS_FUNC_RE.finditer(content):
        for g in m.groups():
            if g:
                symbols.add(g)
    return symbols


def validate_patch(original: str, fixed: str, file_path: str = "", finding: Optional[dict] = None) -> dict:
    """Validate a proposed patch against the original file to block destructive deletions."""
    import difflib

    orig_lines = original.splitlines()
    fixed_lines = fixed.splitlines()
    sm = difflib.SequenceMatcher(None, orig_lines, fixed_lines)

    lines_added = 0
    lines_deleted = 0
    changed_lines: list[int] = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "replace":
            lines_deleted += i2 - i1
            lines_added += j2 - j1
            changed_lines.extend(range(i1 + 1, i2 + 1))
        elif tag == "delete":
            lines_deleted += i2 - i1
            changed_lines.extend(range(i1 + 1, i2 + 1))
        elif tag == "insert":
            lines_added += j2 - j1
            changed_lines.append(i1 + 1)

    orig_syms = _extract_symbols(original, file_path)
    fixed_syms = _extract_symbols(fixed, file_path)
    removed_symbols = sorted(orig_syms - fixed_syms)

    warnings: list[str] = []
    blocked = False

    n_orig = len(orig_lines)
    if not fixed or not fixed.strip():
        blocked = True
        warnings.append("Patch produced empty file content.")

    if len(original) > 500 and len(fixed.strip()) < len(original.strip()) * 0.45:
        blocked = True
        warnings.append(
            f"Patch shrinks file from {len(original)} to {len(fixed)} chars (>55% loss)."
        )

    if n_orig > 40 and lines_deleted > max(35, int(n_orig * 0.25)):
        blocked = True
        warnings.append(
            f"Destructive deletion detected: {lines_deleted} of {n_orig} lines removed."
        )

    if removed_symbols and (len(removed_symbols) >= 2 or lines_deleted > 15):
        blocked = True
        preview = ", ".join(removed_symbols[:8])
        more = f" (+{len(removed_symbols) - 8} more)" if len(removed_symbols) > 8 else ""
        warnings.append(f"Patch removes existing functions/symbols: {preview}{more}.")

    if file_path.endswith(".py"):
        import ast
        try:
            ast.parse(fixed)
        except SyntaxError as e:
            blocked = True
            warnings.append(f"Python syntax error on line {e.lineno}: {e.msg}")

    return {
        "safe": not blocked and not warnings,
        "blocked": blocked,
        "lines_added": lines_added,
        "lines_deleted": lines_deleted,
        "original_lines": n_orig,
        "fixed_lines": len(fixed_lines),
        "removed_symbols": removed_symbols,
        "changed_lines": changed_lines[:50],
        "warnings": warnings,
    }


def _apply_localized_edits(original: str, edits: list[dict]) -> str:
    """Apply localized 1-based line-range edits onto the original file without touching other lines."""
    lines = original.splitlines(keepends=True)
    if not lines:
        raise ValueError("Original file is empty")
    line_ending = "\r\n" if "\r\n" in original else "\n"
    n = len(lines)

    # Sort descending so earlier line indices stay valid while splicing
    normalized: list[tuple[int, int, str]] = []
    for ed in edits:
        s = int(ed.get("start_line", 0))
        e = int(ed.get("end_line", s))
        rep = str(ed.get("replacement", ""))
        if s < 1 or e < s or s > n + 1:
            raise ValueError(f"Invalid edit line range {s}-{e} (file has {n} lines)")
        e = min(e, n)
        normalized.append((s, e, rep))

    normalized.sort(key=lambda x: x[0], reverse=True)
    # Check for overlapping edits
    for idx in range(len(normalized) - 1):
        if normalized[idx][0] <= normalized[idx + 1][1]:
            raise ValueError("Overlapping edit ranges in AI response")

    for s, e, rep in normalized:
        rep_lines = rep.splitlines(keepends=True)
        if rep and not rep.endswith(("\n", "\r")):
            rep_lines[-1] = rep_lines[-1] + line_ending
        lines[s - 1 : e] = rep_lines

    return "".join(lines)


def _numbered_window(lines: list[str], start: int, end: int) -> str:
    start = max(1, start)
    end = min(len(lines), end)
    return "\n".join(f"{i}: {lines[i - 1]}" for i in range(start, end + 1))


def generate_fix(provider: BaseProvider, finding: dict, file_content: str, project_context: str = "") -> dict:
    """Generate a minimal, localized fix for a finding and validate it against the original file."""
    if isinstance(provider, LocalAIProvider):
        return local_generate_fix(finding, file_content)

    lines = file_content.splitlines()
    total_lines = len(lines)
    target_line = int(finding.get("line_start") or 1)
    file_path = finding.get("file_path") or ""

    finding_compact = {
        "rule_id": finding.get("rule_id"),
        "severity": finding.get("severity"),
        "title": finding.get("title"),
        "explanation": finding.get("explanation"),
        "evidence": finding.get("evidence"),
        "file_path": file_path,
        "line_start": target_line,
        "line_end": finding.get("line_end"),
        "category": finding.get("category"),
    }

    win_start = max(1, target_line - 65)
    win_end = min(total_lines, target_line + 65)
    header_snippet = _numbered_window(lines, 1, min(30, win_start - 1)) if win_start > 1 else ""
    target_snippet = _numbered_window(lines, win_start, win_end)

    prompt = f"""You are a senior security engineer creating a MINIMAL, LOCALIZED patch for a single static-analysis finding.

Finding:
{wrap_untrusted("finding", json.dumps(finding_compact, indent=2))}

File: {file_path} (total {total_lines} lines)
{f"Top of file (lines 1-{min(30, win_start - 1)}):{chr(10)}{wrap_untrusted('file_header', header_snippet)}{chr(10)}" if header_snippet else ""}
Target region (lines {win_start}-{win_end}):
{wrap_untrusted("target_region", target_snippet)}

{f"Project context: {project_context}" if project_context else ""}

CRITICAL RULES:
1. Do NOT rewrite or return the whole file. Return ONLY minimal localized line-range edits.
2. Keep all unrelated functions, classes, and UI features completely untouched.
3. Each edit specifies 1-based inclusive "start_line" and "end_line" from the numbered lines above, and "replacement" containing the exact replacement code for those lines.
4. If you need to add a small helper function (e.g. escapeHtml), place it in a 1-line edit near line 1 or right before the target function without deleting anything.

Return a single JSON object:
{{
  "edits": [
    {{ "start_line": {target_line}, "end_line": {target_line}, "replacement": "..." }}
  ],
  "explanation": "Brief explanation of the localized fix",
  "confidence": 0.9
}}"""

    try:
        response = provider.complete(prompt, max_tokens=4096)
        result = _extract_json(response)

        if isinstance(result.get("edits"), list) and result["edits"]:
            fixed_content = _apply_localized_edits(file_content, result["edits"])
        elif isinstance(result.get("fixed_content"), str) and result["fixed_content"].strip():
            fixed_content = result["fixed_content"]
        else:
            raise ValueError("AI response did not include valid edits or fixed_content")

        validation = validate_patch(file_content, fixed_content, file_path, finding)
        if validation["blocked"]:
            raise ValueError("Destructive patch blocked: " + "; ".join(validation["warnings"]))

        return {
            "fixed_content": fixed_content,
            "explanation": result.get("explanation", "AI generated a localized fix"),
            "confidence": float(result.get("confidence", 0.8)),
            "source": provider.source_label,
            "safety": validation,
        }
    except Exception as e:
        logger.warning(f"Cloud AI fix generation failed or blocked: {e}. Falling back to Local AI Engine.")
        local_fix = local_generate_fix(finding, file_content)
        local_val = validate_patch(file_content, local_fix.get("fixed_content", ""), file_path, finding)
        local_fix["safety"] = local_val
        local_fix["explanation"] = f"{local_fix.get('explanation', '')} [Safe fallback via Local AI Engine]"
        return local_fix


def generate_improvements(provider: BaseProvider, findings: list[dict], metrics: dict, graph: Optional[dict]) -> dict:
    """Generate AI-powered improvement suggestions for the entire project."""
    if isinstance(provider, LocalAIProvider):
        return local_generate_improvements(findings, metrics, graph)

    # Prepare concise findings summary
    compact_findings = [{k: f.get(k) for k in ("rule_id", "severity", "title", "file_path", "category")}
                       for f in findings[:50]]

    # Get high fan-in files (architectural hotspots)
    hotspots = []
    if graph:
        nodes = sorted((n for n in graph["nodes"] if n["type"] == "file"),
                      key=lambda n: -n.get("fan_in", 0))[:10]
        hotspots = [{"file": n["id"], "fan_in": n.get("fan_in", 0), "lines": n.get("lines", 0)}
                   for n in nodes]

    prompt = f"""You are analyzing a codebase to provide actionable improvement recommendations.

Project Metrics:
{wrap_untrusted("metrics", json.dumps(metrics, indent=2))}

Static Analysis Findings (top issues):
{wrap_untrusted("findings", json.dumps(compact_findings, indent=2))}

Architecture Hotspots (high fan-in files):
{wrap_untrusted("hotspots", json.dumps(hotspots, indent=2))}

Generate comprehensive improvement recommendations organized by category:
1. **Security**: Critical security fixes needed
2. **Code Quality**: Code smells, maintainability issues
3. **Architecture**: Structural improvements, dependency management
4. **Performance**: Potential performance optimizations
5. **Testing**: Test coverage and quality suggestions

For each category, provide:
- **Priority** (critical/high/medium/low)
- **Issue**: What's the problem?
- **Impact**: What happens if not fixed?
- **Recommendation**: Specific actionable steps
- **Effort**: Estimated hours (low/medium/high)

Return a JSON object with this schema:
{{
    "overall_health_score": float (0-100),
    "critical_issues_count": int,
    "recommendations": [
        {{
            "category": "security" | "quality" | "architecture" | "performance" | "testing",
            "priority": "critical" | "high" | "medium" | "low",
            "title": str (max 120 chars),
            "issue": str (max 500 chars),
            "impact": str (max 500 chars),
            "recommendation": str (max 1000 chars),
            "effort": "low" | "medium" | "high",
            "affected_files": [str] (max 10 files),
            "estimated_hours": float
        }}
    ],
    "quick_wins": [
        {{
            "title": str,
            "description": str,
            "effort_hours": float
        }}
    ],
    "long_term_goals": [str],
    "confidence": float (0-1)
}}

Focus on actionable, prioritized recommendations. Be specific about files and line numbers when relevant."""

    try:
        response = provider.complete(prompt, max_tokens=3000)
        result = _extract_json(response)
        return {
            "overall_health_score": float(result.get("overall_health_score", 50)),
            "critical_issues_count": int(result.get("critical_issues_count", 0)),
            "recommendations": result.get("recommendations", [])[:20],  # Limit to 20
            "quick_wins": result.get("quick_wins", [])[:5],
            "long_term_goals": result.get("long_term_goals", [])[:5],
            "confidence": float(result.get("confidence", 0.7)),
            "source": provider.source_label
        }
    except (json.JSONDecodeError, ValueError, KeyError, TypeError):
        out = local_generate_improvements(findings, metrics, graph)
        out["ai_error"] = "The AI reply could not be parsed. Showing Local AI suggestions instead."
        return out


__all__ = ["AIError", "generate_scenarios", "suggest_tests", "explain_findings", "candidate_files", "generate_fix", "generate_improvements"]
