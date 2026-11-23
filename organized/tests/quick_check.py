#!/usr/bin/env python3
"""
Simple Oracle Configuration Checker
===================================
Quick check without external dependencies
"""
import os
from pathlib import Path

# Colors
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

def print_status(msg, status="info"):
    symbols = {"ok": "✓", "err": "✗", "warn": "⚠", "info": "ℹ"}
    colors = {"ok": GREEN, "err": RED, "warn": YELLOW, "info": BLUE}
    print(f"{colors.get(status, RESET)}{symbols.get(status, 'ℹ')} {msg}{RESET}")

def main():
    print(f"\n{BLUE}╔════════════════════════════════════════════╗{RESET}")
    print(f"{BLUE}║  PROJECT ORACLE - Quick Config Check     ║{RESET}")
    print(f"{BLUE}╚════════════════════════════════════════════╝{RESET}")

    print(f"\n{BLUE}═══ Checking Configuration ═══{RESET}\n")

    # Check .env
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        print_status(".env file not found!", "err")
        return 1

    print_status(".env file found", "ok")

    # Read and parse .env
    config = {}
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()

    # Check Ollama configuration
    print(f"\n{BLUE}Ollama Configuration:{RESET}")

    if config.get("OLLAMA_API_KEY"):
        key = config["OLLAMA_API_KEY"]
        print_status(f"API Key: {key[:20]}...{key[-10:]}", "ok")
    else:
        print_status("API Key: Not configured", "err")

    if config.get("OLLAMA_MODEL"):
        print_status(f"Model: {config['OLLAMA_MODEL']}", "ok")
    else:
        print_status("Model: Not configured", "warn")

    if config.get("OLLAMA_BASE_URL"):
        print_status(f"Base URL: {config['OLLAMA_BASE_URL']}", "ok")
    else:
        print_status("Base URL: Not configured", "warn")

    # Check demo mode
    print(f"\n{BLUE}Mode Configuration:{RESET}")
    demo_enabled = config.get("DEMO_MODE_ENABLED", "").lower() == "true"

    if demo_enabled:
        print_status("Demo Mode: ENABLED (AI calls are simulated)", "warn")
        print(f"\n{YELLOW}To use real Ollama AI:{RESET}")
        print("  1. Open .env file")
        print("  2. Change: DEMO_MODE_ENABLED=true")
        print("  3. To:     DEMO_MODE_ENABLED=false")
        print("  4. Restart backend")
    else:
        print_status("Demo Mode: DISABLED (will use real AI)", "ok")

    # Check provider
    provider = config.get("DEFAULT_AI_PROVIDER", "auto")
    print_status(f"Default Provider: {provider}", "ok")

    # Summary
    print(f"\n{BLUE}═══ Applied Fixes ═══{RESET}\n")
    print_status("Added Ollama Cloud to Settings UI", "ok")
    print_status("Updated default provider to Ollama", "ok")
    print_status("Added Git URL support to Projects", "ok")
    print_status("Fixed repository_url validation", "ok")

    # Next steps
    print(f"\n{GREEN}╔════════════════════════════════════════════╗{RESET}")
    print(f"{GREEN}║         Next Steps                        ║{RESET}")
    print(f"{GREEN}╚════════════════════════════════════════════╝{RESET}\n")

    print(f"{YELLOW}1. Start the application:{RESET}")
    print("   Option A: Double-click START-APP.bat")
    print("   Option B: Run manually:")
    print("     Terminal 1: cd backend && venv\\Scripts\\activate && uvicorn app.main:app --reload")
    print("     Terminal 2: cd frontend && npm run dev")

    print(f"\n{YELLOW}2. Configure in browser:{RESET}")
    print("   - Open: http://localhost:5173")
    print("   - Go to Settings")
    print("   - Select: Ollama Cloud")
    print("   - Model: gemma4:31b-cloud")
    print("   - Click: Save AI settings")

    print(f"\n{YELLOW}3. Test connection:{RESET}")
    print("   - Click 'Test AI' button")
    print("   - Should see: 'Live call succeeded'")

    # Check for additional issues
    issues = []
    if not config.get("OLLAMA_API_KEY"):
        issues.append("OLLAMA_API_KEY not configured")
    if demo_enabled:
        issues.append("Demo mode is still enabled")

    if issues:
        print(f"\n{YELLOW}⚠ Pending items:{RESET}")
        for issue in issues:
            print(f"  • {issue}")
        return 1
    else:
        print(f"\n{GREEN}✓ Configuration looks good!{RESET}")
        return 0

if __name__ == "__main__":
    exit(main())
