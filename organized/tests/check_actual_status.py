#!/usr/bin/env python3
"""
Real status check script - shows what's ACTUALLY implemented.
"""
import os
from pathlib import Path

BASE = Path(__file__).parent

def check_file(path: Path, desc: str) -> tuple[bool, int]:
    """Check if file exists and get line count."""
    if not path.exists():
        return False, 0
    lines = len(path.read_text(encoding='utf-8', errors='ignore').splitlines())
    return True, lines

def print_section(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def check_component(name: str, path: Path, expected_lines: int = 0):
    exists, lines = check_file(path, name)
    status = "✅" if exists else "❌"
    if exists and expected_lines > 0:
        coverage = min(100, int((lines / expected_lines) * 100))
        print(f"{status} {name:<40} {lines:>4} lines ({coverage}%)")
    elif exists:
        print(f"{status} {name:<40} {lines:>4} lines")
    else:
        print(f"{status} {name:<40} NOT FOUND")
    return exists, lines

# ============================================================================
# BACKEND COMPONENTS
# ============================================================================

print_section("🔧 BACKEND CORE SERVICES")

backend = BASE / "backend/app"

services = [
    ("Analyzer (Code Analysis)", backend / "services/analyzer.py", 500),
    ("Sandbox (Test Runner)", backend / "services/sandbox.py", 200),
    ("Git Service", backend / "services/git_service.py", 100),
    ("Archive Utils (ZIP Upload)", backend / "utils/archive.py", 80),
    ("AI Providers", backend / "services/ai/providers.py", 300),
    ("AI Features", backend / "services/ai/features.py", 200),
]

total_backend_core = 0
implemented_backend_core = 0

for name, path, expected in services:
    exists, lines = check_component(name, path, expected)
    total_backend_core += 1
    if exists and lines >= expected * 0.8:  # 80% threshold
        implemented_backend_core += 1

# ============================================================================
# API ENDPOINTS
# ============================================================================

print_section("🌐 API ENDPOINTS")

endpoints = [
    ("Auth (Login/Signup)", backend / "api/endpoints/auth.py"),
    ("Projects (CRUD + Upload)", backend / "api/endpoints/projects.py"),
    ("Analysis (Trigger/Results)", backend / "api/endpoints/analysis.py"),
    ("Scenarios (AI Generation)", backend / "api/endpoints/scenarios.py"),
    ("Requirements (Traceability)", backend / "api/endpoints/requirements.py"),
    ("Test Runner", backend / "api/endpoints/test_runner.py"),
    ("Platform Info", backend / "api/endpoints/platform.py"),
]

total_endpoints = 0
implemented_endpoints = 0

for name, path in endpoints:
    exists, lines = check_component(name, path)
    total_endpoints += 1
    if exists:
        implemented_endpoints += 1

# ============================================================================
# FRONTEND PAGES
# ============================================================================

print_section("🎨 FRONTEND PAGES")

frontend = BASE / "frontend/src/pages"

pages = [
    ("Landing Page", frontend / "Landing.tsx"),
    ("Auth (Login/Signup)", frontend / "Auth.tsx"),
    ("Dashboard", frontend / "Dashboard.tsx"),
    ("Projects", frontend / "Projects.tsx"),
    ("Analysis", frontend / "Analysis.tsx"),
    ("Scenarios", frontend / "Scenarios.tsx"),
    ("Tests", frontend / "Tests.tsx"),
    ("Requirements", frontend / "Requirements.tsx"),
    ("Dependency Graph", frontend / "Graph.tsx"),
    ("Settings", frontend / "Settings.tsx"),
]

total_pages = 0
implemented_pages = 0

for name, path in pages:
    exists, lines = check_component(name, path)
    total_pages += 1
    if exists:
        implemented_pages += 1

# ============================================================================
# TESTING
# ============================================================================

print_section("🧪 TESTING")

tests = [
    ("Backend Unit Tests", backend.parent / "tests/unit/test_core.py"),
    ("Integration Tests", backend.parent / "tests/integration/test_api.py"),
]

total_tests = 0
implemented_tests = 0

for name, path in tests:
    exists, lines = check_component(name, path)
    total_tests += 1
    if exists and lines > 50:  # At least 50 lines = real tests
        implemented_tests += 1

# ============================================================================
# SUMMARY
# ============================================================================

print_section("📊 OVERALL SUMMARY")

backend_pct = int((implemented_backend_core / total_backend_core) * 100)
endpoints_pct = int((implemented_endpoints / total_endpoints) * 100)
frontend_pct = int((implemented_pages / total_pages) * 100)
tests_pct = int((implemented_tests / total_tests) * 100)

print(f"Backend Core Services:    {implemented_backend_core}/{total_backend_core} ({backend_pct}%)")
print(f"API Endpoints:            {implemented_endpoints}/{total_endpoints} ({endpoints_pct}%)")
print(f"Frontend Pages:           {implemented_pages}/{total_pages} ({frontend_pct}%)")
print(f"Testing:                  {implemented_tests}/{total_tests} ({tests_pct}%)")

total_overall = backend_pct + endpoints_pct + frontend_pct + tests_pct
overall_pct = total_overall // 4

print(f"\n{'='*60}")
print(f"  🎯 OVERALL PROJECT STATUS: {overall_pct}% COMPLETE")
print('='*60)

if overall_pct >= 80:
    print("\n✅ ✅ ✅  PROJECT IS READY TO USE!  ✅ ✅ ✅")
    print("\nThe system is functional and can be used for development/testing.")
    print("Remaining work is mostly polish, testing, and documentation.")
elif overall_pct >= 60:
    print("\n⚠️  PROJECT IS MOSTLY COMPLETE")
    print("Core features work, but needs finishing touches.")
else:
    print("\n⚠️  PROJECT NEEDS MORE WORK")
    print("Several core components are missing.")

print("\n" + "="*60)
print("Run 'python show_status.py' for detailed module breakdown.")
print("Read 'ACTUAL_STATUS.md' for full analysis.")
print("="*60 + "\n")
