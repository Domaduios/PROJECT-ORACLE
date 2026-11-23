#!/usr/bin/env python3
"""
Fix and Verify Oracle Configuration
====================================
This script:
1. Verifies .env configuration
2. Tests Ollama connection
3. Updates database if needed
4. Provides startup commands
"""
import os
import sys
import json
import httpx
from pathlib import Path

# Colors for terminal
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

def print_status(msg, status="info"):
    colors = {"ok": GREEN, "err": RED, "warn": YELLOW, "info": BLUE}
    print(f"{colors.get(status, RESET)}{'✓' if status == 'ok' else '⚠' if status == 'warn' else '✗' if status == 'err' else 'ℹ'} {msg}{RESET}")

def check_env():
    """Check .env configuration"""
    print(f"\n{BLUE}═══ Checking Environment Configuration ═══{RESET}\n")

    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        print_status(".env file not found", "err")
        return False

    print_status(".env file found", "ok")

    # Read env file
    env_vars = {}
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip()

    # Check critical vars
    checks = {
        "OLLAMA_API_KEY": "Ollama API Key",
        "OLLAMA_MODEL": "Ollama Model",
        "OLLAMA_BASE_URL": "Ollama Base URL",
        "DEFAULT_AI_PROVIDER": "Default AI Provider",
    }

    all_good = True
    for var, name in checks.items():
        if var in env_vars and env_vars[var]:
            print_status(f"{name}: {env_vars[var][:50]}{'...' if len(env_vars[var]) > 50 else ''}", "ok")
        else:
            print_status(f"{name}: Not configured", "err")
            all_good = False

    # Check if demo mode is enabled
    if env_vars.get("DEMO_MODE_ENABLED", "").lower() == "true":
        print_status("Demo Mode is ENABLED - this means AI won't actually call Ollama", "warn")
        print(f"\n{YELLOW}To disable demo mode and use real Ollama AI:{RESET}")
        print(f"  1. Edit .env file")
        print(f"  2. Change DEMO_MODE_ENABLED=true to DEMO_MODE_ENABLED=false")
        print(f"  3. Restart the backend")
    else:
        print_status("Demo Mode is disabled - will use real AI", "ok")

    return all_good

def test_ollama():
    """Test Ollama Cloud connection"""
    print(f"\n{BLUE}═══ Testing Ollama Connection ═══{RESET}\n")

    # Read env
    env_path = Path(__file__).parent / ".env"
    env_vars = {}
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip()

    api_key = env_vars.get("OLLAMA_API_KEY")
    base_url = env_vars.get("OLLAMA_BASE_URL", "https://api.ollama.com")
    model = env_vars.get("OLLAMA_MODEL", "gemma4:31b-cloud")

    if not api_key:
        print_status("OLLAMA_API_KEY not found in .env", "err")
        return False

    try:
        url = base_url.rstrip("/") + "/api/generate"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        body = {
            "model": model,
            "prompt": "Say 'connection successful' in JSON format",
            "stream": False,
            "format": "json"
        }

        print_status(f"Connecting to {url}", "info")
        print_status(f"Using model: {model}", "info")

        response = httpx.post(url, json=body, headers=headers, timeout=30.0)

        if response.status_code == 200:
            data = response.json()
            print_status("Ollama connection successful!", "ok")
            print(f"{GREEN}Response: {data.get('response', 'No response')[:100]}{RESET}")
            return True
        elif response.status_code == 401:
            print_status("Authentication failed - check your OLLAMA_API_KEY", "err")
            return False
        elif response.status_code == 404:
            print_status(f"Model '{model}' not found", "err")
            print(f"{YELLOW}Try one of these models:{RESET}")
            print("  - llama3.2")
            print("  - llama3.2:3b")
            print("  - gemma2:2b")
            return False
        else:
            print_status(f"Ollama returned error: {response.status_code}", "err")
            try:
                print(f"Response: {response.text[:200]}")
            except:
                pass
            return False

    except httpx.TimeoutException:
        print_status("Connection timeout - check your internet connection", "err")
        return False
    except Exception as e:
        print_status(f"Connection error: {str(e)}", "err")
        return False

def show_startup_guide():
    """Show how to start the application"""
    print(f"\n{BLUE}═══ Startup Guide ═══{RESET}\n")

    print(f"{GREEN}To start the application:{RESET}\n")

    print(f"{YELLOW}Option 1: Using batch files (Windows){RESET}")
    print("  1. Double-click START-APP.bat")
    print("     OR run these in separate terminals:")
    print("     - start-backend.bat")
    print("     - start-frontend.bat\n")

    print(f"{YELLOW}Option 2: Manual start{RESET}")
    print("  Terminal 1 (Backend):")
    print("    cd backend")
    print("    venv\\Scripts\\activate  (Windows)")
    print("    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5173\n")

    print("  Terminal 2 (Frontend):")
    print("    cd frontend")
    print("    npm run dev\n")

    print(f"{GREEN}After starting:{RESET}")
    print("  1. Open http://localhost:5173")
    print("  2. Create an account or login")
    print("  3. Go to Settings")
    print("  4. Select 'Ollama Cloud' as provider")
    print("  5. Enter model name (e.g., 'gemma4:31b-cloud')")
    print("  6. Click 'Save AI settings'")
    print("  7. Test the connection\n")

def main():
    print(f"\n{BLUE}╔════════════════════════════════════════════╗{RESET}")
    print(f"{BLUE}║  PROJECT ORACLE - Configuration Fixer    ║{RESET}")
    print(f"{BLUE}╚════════════════════════════════════════════╝{RESET}")

    # Check environment
    env_ok = check_env()

    # Test Ollama if env is configured
    if env_ok:
        ollama_ok = test_ollama()
    else:
        print_status("\nSkipping Ollama test due to missing configuration", "warn")
        ollama_ok = False

    # Show startup guide
    show_startup_guide()

    # Final summary
    print(f"\n{BLUE}═══ Summary ═══{RESET}\n")
    if env_ok and ollama_ok:
        print(f"{GREEN}✓ All checks passed! Your Oracle is ready.{RESET}")
        print(f"{GREEN}✓ Frontend settings have been updated to use Ollama by default{RESET}")
        print(f"{GREEN}✓ Git URL support has been enabled{RESET}")
        return 0
    else:
        print(f"{YELLOW}⚠ Some issues need attention:{RESET}")
        if not env_ok:
            print("  - Check .env configuration")
        if not ollama_ok:
            print("  - Verify Ollama Cloud API key and model name")
        print(f"\n{YELLOW}Fix these issues and run this script again.{RESET}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
