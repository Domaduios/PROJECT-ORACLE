#!/usr/bin/env python3
"""
Quick visual status check for Oracle configuration
"""
from pathlib import Path

def check_files():
    """Check that all important files exist"""
    files = {
        ".env": "Configuration file",
        "backend/app/api/endpoints/projects.py": "Projects API (Git support)",
        "backend/app/schemas/__init__.py": "Schemas (Ollama support)",
        "frontend/src/pages/Settings.tsx": "Settings UI (Ollama UI)",
        "START-APP.bat": "Quick start script",
        "CHECK-CONFIG.bat": "Config checker",
        "quick_check.py": "Verification script",
        "START_HERE_AR.md": "Quick start guide (Arabic)",
        "FIXES_APPLIED_AR.md": "Detailed fixes (Arabic)",
        "CHANGES_SUMMARY.md": "Technical summary",
        "SUCCESS_REPORT.txt": "Success report",
    }

    print("\n╔══════════════════════════════════════════╗")
    print("║   PROJECT ORACLE - Files Status         ║")
    print("╚══════════════════════════════════════════╝\n")

    all_ok = True
    for file, desc in files.items():
        path = Path(__file__).parent / file
        if path.exists():
            print(f"✓ {desc:40} [{file}]")
        else:
            print(f"✗ {desc:40} [{file}] - MISSING!")
            all_ok = False

    if all_ok:
        print("\n✅ All files present!\n")
        return 0
    else:
        print("\n⚠️ Some files are missing!\n")
        return 1

if __name__ == "__main__":
    exit(check_files())
