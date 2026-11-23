#!/usr/bin/env python3
"""
Final integration test for Ollama Cloud with PROJECT ORACLE
"""
import os
import sys

sys.path.insert(0, 'backend')

from app.core.config import settings
from app.services.ai.providers import get_provider, available_providers
from app.services.ai.features import generate_scenarios

print("=" * 70)
print("🚀 PROJECT ORACLE + Ollama Cloud Integration Test")
print("=" * 70)

# Test 1: Configuration
print(f"\n📋 Step 1: Configuration Check")
print(f"   OLLAMA_API_KEY: {'✅ Set' if settings.OLLAMA_API_KEY else '❌ Missing'}")
print(f"   OLLAMA_MODEL: {settings.OLLAMA_MODEL}")
print(f"   OLLAMA_BASE_URL: {settings.OLLAMA_BASE_URL}")

# Test 2: Available providers
print(f"\n🔍 Step 2: Available AI Providers")
providers = available_providers()
for p in providers:
    status = "✅ Configured" if p.configured else "❌ Not configured"
    demo_flag = " (DEMO)" if p.is_demo else ""
    print(f"   {p.id:12} | {status:20} | {p.model}{demo_flag}")
    print(f"              {p.note}")

# Test 3: Get active provider
print(f"\n🎯 Step 3: Active Provider")
try:
    provider = get_provider()
    print(f"   ✅ Provider: {provider.source_label}")
    print(f"   Is Demo: {provider.is_demo}")

    if provider.is_demo:
        print(f"\n⚠️  WARNING: Still using Demo mode!")
        print(f"   Backend might need restart to pick up .env changes")
        sys.exit(1)

except Exception as e:
    print(f"   ❌ Failed: {e}")
    sys.exit(1)

# Test 4: Simple AI call
print(f"\n🧪 Step 4: Testing AI Generation")
try:
    print(f"   Generating test scenarios...")

    result, files = generate_scenarios(
        provider,
        "Add user authentication with JWT tokens",
        {
            "nodes": [
                {"id": "auth.py", "type": "file", "fan_in": 2, "fan_out": 5},
                {"id": "user.py", "type": "file", "fan_in": 3, "fan_out": 4}
            ],
            "edges": [
                {"from": "auth.py", "to": "user.py"}
            ]
        }
    )

    print(f"   ✅ Generated {len(result.scenarios)} scenarios!")
    print(f"\n   📊 Example Scenario:")
    sc = result.scenarios[0]
    print(f"      Title: {sc.title}")
    print(f"      Complexity: {sc.complexity}/10")
    print(f"      Risk: {sc.risk}/10")
    print(f"      Effort: {sc.effort_hours_low}-{sc.effort_hours_high}h")
    print(f"      Confidence: {sc.confidence*100:.0f}%")
    print(f"      Affected files: {len(sc.affected_files)}")

except Exception as e:
    print(f"   ❌ AI generation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Success!
print("\n" + "=" * 70)
print("🎉 SUCCESS! Ollama Cloud is fully integrated!")
print("=" * 70)
print(f"\n✅ What works:")
print(f"   • Configuration loaded from .env")
print(f"   • Ollama Cloud provider active")
print(f"   • AI generation working")
print(f"   • Scenario analysis successful")

print(f"\n📝 Next Steps:")
print(f"   1. Start backend: cd backend && uvicorn app.main:app --reload")
print(f"   2. Start frontend: cd frontend && npm run dev")
print(f"   3. Open UI: http://localhost:5173")
print(f"   4. Create a project and test AI features!")

print(f"\n💰 Monitor your usage:")
print(f"   • Dashboard: https://ollama.com/dashboard")
print(f"   • Pricing: https://ollama.com/pricing")
print(f"   • Free tier: {settings.OLLAMA_MODEL}")

print("=" * 70)
