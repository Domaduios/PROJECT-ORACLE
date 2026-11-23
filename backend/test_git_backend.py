#!/usr/bin/env python3
"""
Test Git and ZIP functionality for PROJECT ORACLE
"""
import sys
import shutil
from pathlib import Path

def check_git():
    """Check if git is installed"""
    print("Checking Git installation...")
    if shutil.which("git"):
        print("✅ Git is installed")
        import subprocess
        result = subprocess.run(["git", "--version"], capture_output=True, text=True)
        print(f"   Version: {result.stdout.strip()}")
        return True
    else:
        print("❌ Git is NOT installed")
        print("   Download from: https://git-scm.com")
        return False

def check_backend_running():
    """Check if backend is responding"""
    print("\nChecking Backend...")
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Backend is NOT running")
        print("   Run START-APP.bat first")
        return False
    except ImportError:
        print("⚠️  requests module not installed")
        print("   Installing...")
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "requests", "--break-system-packages"],
                      capture_output=True)
        return check_backend_running()

def test_git_clone():
    """Test git clone with a small public repo"""
    print("\nTesting Git Clone...")
    if not shutil.which("git"):
        print("⚠️  Skipped - Git not installed")
        return False

    test_dir = Path("./test_git_clone")
    if test_dir.exists():
        shutil.rmtree(test_dir)

    try:
        import subprocess
        result = subprocess.run(
            ["git", "clone", "--depth", "1",
             "https://github.com/octocat/Hello-World.git",
             str(test_dir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            print("✅ Git clone works!")
            shutil.rmtree(test_dir)
            return True
        else:
            print(f"❌ Git clone failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Git clone timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print(" PROJECT ORACLE - Git & Backend Test")
    print("=" * 60)
    print()

    results = {
        "git": check_git(),
        "backend": check_backend_running(),
        "clone": test_git_clone()
    }

    print()
    print("=" * 60)
    print(" Test Summary")
    print("=" * 60)
    for test, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test:.<20} {status}")

    all_passed = all(results.values())
    print()
    if all_passed:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed - see details above")

    sys.exit(0 if all_passed else 1)
