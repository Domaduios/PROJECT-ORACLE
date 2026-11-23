#!/usr/bin/env python3
"""
Simple Ollama Cloud + PROJECT ORACLE Integration Test
"""
import sys

sys.path.insert(0, 'backend')

from app.core.config import settings
from app.services.ai.providers import get_provider, wrap_untrusted, parse_json_output, ScenarioSet

print("=" * 70)
print("🚀 Ollama Cloud + PROJECT ORACLE - Simple Test")
print("=" * 70)

# Configuration
print(f"\n📋 Configuration:")
print(f"   API Key: {'✅ Set' if settings.OLLAMA_API_KEY else '❌ Missing'}")
print(f"   Model: {settings.OLLAMA_MODEL}")
print(f"   Base URL: {settings.OLLAMA_BASE_URL}")

# Get provider
print(f"\n🎯 Getting Provider...")
try:
    provider = get_provider()
    print(f"   ✅ Provider: {provider.source_label}")
    print(f"   Is Demo: {provider.is_demo}")
except Exception as e:
    print(f"   ❌ Failed: {e}")
    sys.exit(1)

# Test AI call
print(f"\n🧪 Testing AI Generation...")
print(f"   Prompt: Generate scenarios for adding user authentication")

# Build prompt
untrusted_code = wrap_untrusted("repository_snippet", """
# auth.py
def login(username, password):
    # TODO: Implement JWT authentication
    pass

# user.py
class User:
    def __init__(self, username):
        self.username = username
""")

prompt = f"""
{untrusted_code}

The user wants to: "Add user authentication with JWT tokens"

Generate 2-3 different implementation approaches.
Each scenario must include:
- title: short descriptive name
- approach: detailed implementation strategy
- complexity: 1-10 (float)
- risk: 1-10 (float)
- maintainability: 1-10 (float)
- performance_impact: brief description
- effort_hours_low: minimum hours (float)
- effort_hours_high: maximum hours (float)
- pros: list of advantages (3-5 items)
- cons: list of disadvantages (3-5 items)
- assumptions: list of assumptions (2-4 items)
- affected_files: list of file paths
- test_impact: list of testing considerations
- confidence: 0-1 (float, how confident are you)
- confidence_reason: why this confidence level

Return JSON: {{"scenarios": [...]}}
"""

try:
    raw_output = provider.complete_json(prompt)
    print(f"\n   ✅ Got response from AI ({len(raw_output)} chars)")
    print(f"   First 200 chars: {raw_output[:200]}...")

    # Parse and validate
    print(f"\n📊 Parsing and validating...")
    result = parse_json_output(raw_output, ScenarioSet)

    print(f"   ✅ Generated {len(result.scenarios)} scenarios!")

    for i, sc in enumerate(result.scenarios, 1):
        print(f"\n   Scenario {i}: {sc.title}")
        print(f"      Complexity: {sc.complexity}/10")
        print(f"      Risk: {sc.risk}/10")
        print(f"      Effort: {sc.effort_hours_low}-{sc.effort_hours_high}h")
        print(f"      Confidence: {sc.confidence*100:.0f}%")
        print(f"      Pros: {len(sc.pros)} | Cons: {len(sc.cons)}")
        print(f"      Files: {len(sc.affected_files)}")

except Exception as e:
    print(f"   ❌ Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Success
print("\n" + "=" * 70)
print("🎉 SUCCESS! Ollama Cloud is working perfectly!")
print("=" * 70)

print(f"\n✅ Confirmed Working:")
print(f"   • Configuration loaded ✅")
print(f"   • Provider initialized ✅")
print(f"   • AI generation ✅")
print(f"   • JSON parsing ✅")
print(f"   • Schema validation ✅")

print(f"\n🚀 Ready for Production!")
print(f"   1. Start backend: cd backend && uvicorn app.main:app --reload")
print(f"   2. Start frontend: cd frontend && npm run dev")
print(f"   3. Open: http://localhost:5173")

print(f"\n💰 Monitor usage: https://ollama.com/dashboard")
print("=" * 70)
