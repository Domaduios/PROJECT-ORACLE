"""
AI-backed features with Local AI engine and demo fallbacks.

Every result carries a `source` ("openai:<model>", "anthropic:<model>",
"local-ai:ml-engine-v1", or "demo"). Demo results are template-based and
explicitly labelled. Local AI uses ML/DL/OR algorithms for intelligent
offline analysis.
"""
from __future__ import annotations

import json
import re
from typing import Optional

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
    if provider.is_demo:
        return _demo_scenarios(change, files, graph), files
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


def _demo_scenarios(change: str, files: list[dict], graph: Optional[dict]) -> ScenarioSet:
    paths = [f["path"] for f in files]
    nodes = {n["id"]: n for n in (graph or {}).get("nodes", [])}
    max_fan_in = max([nodes.get(p, {}).get("fan_in", 0) for p in paths] or [0])
    n_files = len(paths)
    spread = min(n_files, 10)
    no_ctx = "No files matched the change keywords, so impact is unknown." if not paths else ""
    reason = (f"DEMO heuristic: based only on {n_files} keyword-matched/importing files "
              f"(max fan-in {max_fan_in}). Not an AI prediction. {no_ctx}").strip()
    base_conf = 0.35 if paths else 0.2
    short = change.strip().split("\n")[0][:80]

    def sc(title, approach, cx, rk, mt, perf, lo, hi, pros, cons, assumptions, tests, conf):
        return ScenarioOut(title=title, approach=approach, complexity=min(10, cx), risk=min(10, rk), maintainability=min(10, mt),
                           performance_impact=perf, effort_hours_low=lo, effort_hours_high=hi, pros=pros, cons=cons,
                           assumptions=assumptions, affected_files=paths[: 3 if "Minimal" in title else 10], test_impact=tests,
                           confidence=conf, confidence_reason=reason)

    return ScenarioSet(scenarios=[
        sc("Minimal targeted patch",
           f"Implement '{short}' with the smallest possible edit in the most directly related file(s), keeping existing interfaces unchanged.",
           2 + spread * 0.3, 2 + max_fan_in * 0.5, 5, "Negligible expected change; verify with existing tests.",
           1, 4, ["Fast to deliver", "Small review surface"], ["May add special cases", "Can accumulate technical debt"],
           ["Existing interfaces are adequate", "Existing tests cover the touched paths"],
           ["Re-run tests for the touched module", "Add one regression test for the new behaviour"], base_conf + 0.1),
        sc("Refactor then extend",
           f"First extract the logic touched by '{short}' behind a clear function/module boundary, then implement the change there.",
           4 + spread * 0.4, 3 + max_fan_in * 0.4, 8, "Neutral to slightly positive if duplication is removed.",
           4, 12, ["Cleaner design", "Easier future changes"], ["Larger diff", "Refactor may change behaviour subtly"],
           ["Team accepts a larger review", "Refactor can be done without API changes"],
           ["Characterisation tests before refactor", "Update tests for moved code"], base_conf),
        sc("New abstraction / configurable strategy",
           f"Introduce a new component (e.g. strategy, service or plugin point) so '{short}' is configurable rather than hard-coded.",
           6 + spread * 0.4, 4 + max_fan_in * 0.5, 7, "Small overhead from indirection; usually not measurable.",
           8, 24, ["Flexible for future variants", "Isolates new behaviour"], ["Over-engineering risk", "More concepts to learn"],
           ["Further variants of this change are expected"],
           ["Unit tests per strategy", "Integration test for wiring/config"], base_conf - 0.05),
    ])


# ------------------------------------------------------------- test suggestions

def suggest_tests(provider: BaseProvider, title: str, description: str, criteria: Optional[str]) -> TestSuggestionSet:
    if isinstance(provider, LocalAIProvider):
        return local_suggest_tests(title, description, criteria)
    if provider.is_demo:
        return _demo_tests(title, criteria)
    req_text = "Title: " + title + "\nDescription: " + description + "\nAcceptance criteria: " + (criteria or "(none)")
    prompt = f"""Propose test cases for this requirement. Include positive, negative, boundary and (if relevant) security cases.
{wrap_untrusted("requirement", req_text)}
These are suggestions for human review. JSON schema: {json.dumps(TestSuggestionSet.model_json_schema())}"""
    return run_structured(provider, prompt, TestSuggestionSet)


def _demo_tests(title: str, criteria: Optional[str]) -> TestSuggestionSet:
    crit = [c.strip(" -*\t") for c in (criteria or "").splitlines() if c.strip(" -*\t")]
    tests = []
    for c in crit[:4]:
        tests.append({"title": f"[DEMO] Verify: {c[:150]}", "kind": "positive",
                      "steps": f"Set up valid preconditions, perform the action described, observe result.\nCriterion: {c}",
                      "expected_result": f"Behaviour matches: {c[:300]}"})
    tests += [
        {"title": f"[DEMO] {title[:150]} — invalid input rejected", "kind": "negative",
         "steps": "Submit missing/malformed/wrong-type input for each field.", "expected_result": "Clear validation error; no state change."},
        {"title": f"[DEMO] {title[:150]} — boundary values", "kind": "boundary",
         "steps": "Test minimum, maximum, zero/empty and just-outside-range values.", "expected_result": "In-range accepted, out-of-range rejected."},
        {"title": f"[DEMO] {title[:150]} — unauthorised access", "kind": "security",
         "steps": "Attempt the action unauthenticated and as a different user.", "expected_result": "401/404 returned; no data leaked."},
    ]
    return TestSuggestionSet.model_validate({"tests": tests})


# ----------------------------------------------------------- finding summaries

def explain_findings(provider: BaseProvider, findings: list[dict], metrics: dict) -> FindingExplanation:
    if isinstance(provider, LocalAIProvider):
        return local_explain_findings(findings, metrics)
    if provider.is_demo or not findings:
        return _demo_summary(findings, metrics)
    compact = [{k: f.get(k) for k in ("rule_id", "severity", "title", "file_path", "line_start", "category")} for f in findings[:60]]
    prompt = f"""Static analysis produced these findings (facts; do not add new findings or line numbers):
{wrap_untrusted("findings", json.dumps(compact))}
Write a short prioritised summary for the developer. JSON schema: {json.dumps(FindingExplanation.model_json_schema())}"""
    try:
        return run_structured(provider, prompt, FindingExplanation)
    except Exception:
        # Fall back gracefully to Local AI Engine instead of displaying error to user
        return local_explain_findings(findings, metrics)


def _demo_summary(findings: list[dict], metrics: dict) -> FindingExplanation:
    sev = metrics.get("findings_by_severity", {})
    parts = [f"{v} {k}" for k, v in sev.items() if v]
    summary = (f"[DEMO summary, generated from rule counts — not AI] Analyzed {metrics.get('files_analyzed', 0)} files "
               f"({metrics.get('total_lines', 0)} lines). Findings: {', '.join(parts) or 'none'}.")
    prios = [f"{f['severity'].upper()}: {f['title']} in {f['file_path']}" + (f":{f['line_start']}" if f.get("line_start") else "")
             for f in findings if f["severity"] in ("critical", "high")][:6]
    return FindingExplanation(summary=summary, top_priorities=prios)


# ----------------------------------------------------------- auto-fix

def generate_fix(provider: BaseProvider, finding: dict, file_content: str, project_context: str = "") -> dict:
    """Generate a fix for a finding using AI."""
    if isinstance(provider, LocalAIProvider):
        return local_generate_fix(finding, file_content)
    if provider.is_demo:
        return _demo_fix(finding, file_content)

    finding_compact = {
        "rule_id": finding.get("rule_id"),
        "severity": finding.get("severity"),
        "title": finding.get("title"),
        "explanation": finding.get("explanation"),
        "evidence": finding.get("evidence"),
        "file_path": finding.get("file_path"),
        "line_start": finding.get("line_start"),
        "line_end": finding.get("line_end"),
        "category": finding.get("category"),
    }

    prompt = f"""You are a code reviewer helping fix a static analysis finding.

Finding:
{wrap_untrusted("finding", json.dumps(finding_compact, indent=2))}

Current file content:
{wrap_untrusted("file_content", file_content[:15000])}

{f"Project context: {project_context}" if project_context else ""}

Generate a complete fixed version of the file that resolves this finding.
Rules:
1. Keep all existing functionality intact
2. Only fix the specific issue mentioned
3. Maintain code style and formatting
4. Add comments explaining the fix if it's not obvious
5. Return the COMPLETE file content, not just a diff

Return a JSON object with:
- "fixed_content": the complete fixed file content
- "explanation": brief explanation of what was changed and why
- "confidence": float 0-1 indicating confidence in the fix"""

    try:
        response = provider.complete(prompt, max_tokens=12000)
        result = _extract_json(response)
        fixed_content = result.get("fixed_content", "")
        if not fixed_content or len(fixed_content.strip()) < 10:
            raise ValueError("Invalid fixed_content returned")
        return {
            "fixed_content": fixed_content,
            "explanation": result.get("explanation", "AI generated a fix"),
            "confidence": float(result.get("confidence", 0.7)),
            "source": provider.source_label
        }
    except Exception as e:
        # Fall back to Local AI Engine fix synthesizer so the user never gets an error
        logger.warning(f"Cloud AI fix generation failed: {e}. Falling back to Local AI Engine.")
        local_fix = local_generate_fix(finding, file_content)
        local_fix["explanation"] = f"{local_fix.get('explanation', '')} [Generated via Local AI Engine]"
        return local_fix


def _demo_fix(finding: dict, file_content: str) -> dict:
    """Demo fallback that adds a comment suggesting what to fix."""
    lines = file_content.splitlines(keepends=True)
    line_num = finding.get("line_start", 1)

    if 0 < line_num <= len(lines):
        # Insert a comment before the problematic line
        comment_prefix = "// " if any(ext in finding.get("file_path", "") for ext in [".js", ".ts", ".java", ".c", ".cpp"]) else "# "
        comment = f"{comment_prefix}TODO: Fix {finding.get('rule_id', 'issue')}: {finding.get('title', 'See analysis')}\n"
        lines.insert(line_num - 1, comment)

    return {
        "fixed_content": "".join(lines),
        "explanation": f"[DEMO] Added a TODO comment at line {line_num}. In real mode, AI would generate an actual fix.",
        "confidence": 0.3,
        "source": "demo"
    }


def generate_improvements(provider: BaseProvider, findings: list[dict], metrics: dict, graph: Optional[dict]) -> dict:
    """Generate AI-powered improvement suggestions for the entire project."""
    if isinstance(provider, LocalAIProvider):
        return local_generate_improvements(findings, metrics, graph)
    if provider.is_demo:
        return _demo_improvements(findings, metrics)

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
        out = _demo_improvements(findings, metrics)
        out["ai_error"] = "The AI reply could not be parsed. Showing rule-based suggestions instead."
        return out


def _demo_improvements(findings: list[dict], metrics: dict) -> dict:
    """Demo fallback for improvement suggestions."""
    sev = metrics.get("findings_by_severity", {})
    critical = sev.get("critical", 0)
    high = sev.get("high", 0)
    total_issues = sum(sev.values())

    # Calculate simple health score
    files = metrics.get("files_analyzed", 1)
    issues_per_file = total_issues / files if files > 0 else 0
    health_score = max(0, min(100, 100 - (issues_per_file * 10)))

    recommendations = []

    # Security recommendations
    sec_findings = [f for f in findings if f.get("category") == "security"]
    if sec_findings:
        for f in sec_findings[:3]:
            recommendations.append({
                "category": "security",
                "priority": f.get("severity", "high"),
                "title": f"Fix security issue: {f.get('title', 'Security vulnerability')}",
                "issue": f"Security vulnerability found in {f.get('file_path', 'file')}",
                "impact": "Potential security breach, data leak, or unauthorized access",
                "recommendation": f.get("recommendation", "Review and fix the security issue"),
                "effort": "medium" if f.get("severity") == "critical" else "low",
                "affected_files": [f.get("file_path", "unknown")],
                "estimated_hours": 2 if f.get("severity") == "critical" else 1
            })

    # Code quality recommendations
    if high > 0:
        recommendations.append({
            "category": "quality",
            "priority": "high",
            "title": f"Address {high} high-severity code quality issues",
            "issue": "Multiple code quality issues detected that affect maintainability",
            "impact": "Technical debt accumulation, harder to maintain and extend code",
            "recommendation": "Review high-severity findings and refactor problematic code sections. Start with most-imported files.",
            "effort": "high",
            "affected_files": [f.get("file_path", "") for f in findings if f.get("severity") == "high"][:5],
            "estimated_hours": high * 0.5
        })

    # Architecture recommendations
    if metrics.get("graph_edges", 0) > 100:
        recommendations.append({
            "category": "architecture",
            "priority": "medium",
            "title": "Consider modularization for better maintainability",
            "issue": f"Project has {metrics.get('graph_nodes', 0)} files with {metrics.get('graph_edges', 0)} dependencies",
            "impact": "Complex dependency graph makes changes risky and testing difficult",
            "recommendation": "Identify and extract core modules. Consider implementing dependency injection for better testability.",
            "effort": "high",
            "affected_files": [],
            "estimated_hours": 20
        })

    # Testing recommendations
    recommendations.append({
        "category": "testing",
        "priority": "medium",
        "title": "Increase test coverage for critical paths",
        "issue": "No test coverage metrics available",
        "impact": "Risk of regression bugs, harder to refactor with confidence",
        "recommendation": "Add unit tests for high fan-in modules and critical business logic. Aim for 70%+ coverage.",
        "effort": "high",
        "affected_files": [],
        "estimated_hours": 40
    })

    quick_wins = [
        {
            "title": "Fix low-severity linting issues",
            "description": "Address low-priority findings that can be fixed automatically",
            "effort_hours": 2
        },
        {
            "title": "Add code documentation",
            "description": "Document public APIs and complex functions",
            "effort_hours": 4
        },
        {
            "title": "Setup CI/CD pipeline",
            "description": "Automate testing and deployment",
            "effort_hours": 8
        }
    ]

    long_term_goals = [
        "Achieve 80%+ test coverage",
        "Reduce technical debt by 50%",
        "Implement comprehensive logging and monitoring",
        "Establish code review process",
        "Create architecture documentation"
    ]

    return {
        "overall_health_score": health_score,
        "critical_issues_count": critical,
        "recommendations": recommendations,
        "quick_wins": quick_wins,
        "long_term_goals": long_term_goals,
        "confidence": 0.35,
        "source": "demo"
    }


__all__ = ["AIError", "generate_scenarios", "suggest_tests", "explain_findings", "candidate_files", "generate_fix", "generate_improvements"]
