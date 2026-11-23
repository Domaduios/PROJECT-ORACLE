"""
Test Ollama integration with PROJECT ORACLE
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

print("\n" + "=" * 70)
print("🦙 PROJECT ORACLE - Ollama Integration Test")
print("=" * 70)

# Test 1: Check if Ollama is running
print("\n📡 Step 1: Checking Ollama server...")
import httpx

try:
    r = httpx.get("http://localhost:11434/api/tags", timeout=3)
    if r.status_code == 200:
        models = r.json().get("models", [])
        print(f"✅ Ollama is running")
        print(f"   Available models: {len(models)}")
        for m in models[:5]:
            print(f"   - {m['name']}")
    else:
        print("❌ Ollama returned unexpected status")
        sys.exit(1)
except Exception as e:
    print(f"❌ Cannot connect to Ollama: {e}")
    print("\n💡 Make sure Ollama is running:")
    print("   1. Download from: https://ollama.ai/download")
    print("   2. Install and start Ollama")
    print("   3. Run: ollama pull llama3.2")
    sys.exit(1)

# Test 2: Check provider configuration
print("\n⚙️  Step 2: Checking PROJECT ORACLE configuration...")
from app.services.ai.providers import available_providers, get_provider

providers = available_providers()
for p in providers:
    status = "✅" if p.configured else "❌"
    print(f"{status} {p.id:12} | {p.model:30} | {p.note}")

# Test 3: Try AI call
print("\n🧪 Step 3: Testing AI generation...")
try:
    provider = get_provider()
    print(f"✅ Active Provider: {provider.source_label}")
    print(f"   Is Demo: {provider.is_demo}")

    if provider.is_demo:
        print("\n⚠️  Still using Demo mode!")
        print("   Check .env file configuration")
        sys.exit(1)

    # Test scenario generation
    from app.services.ai.features import generate_scenarios

    print("\n🎬 Generating scenarios with Ollama...")
    change = "Add user login feature"
    graph = {
        "nodes": [
            {"id": "src/auth.py", "type": "file", "fan_in": 3, "fan_out": 5},
            {"id": "src/user.py", "type": "file", "fan_in": 2, "fan_out": 4},
        ],
        "edges": [{"from": "src/auth.py", "to": "src/user.py", "type": "import"}]
    }

    result, files = generate_scenarios(provider, change, graph)

    print(f"\n✅ AI Call Succeeded!")
    print(f"   Generated: {len(result.scenarios)} scenarios")

    for i, sc in enumerate(result.scenarios, 1):
        print(f"\n   Scenario {i}: {sc.title}")
        print(f"   - Complexity: {sc.complexity}/10")
        print(f"   - Risk: {sc.risk}/10")
        print(f"   - Effort: {sc.effort_hours_low}-{sc.effort_hours_high}h")
        print(f"   - Confidence: {sc.confidence:.0%}")
        print(f"   - Approach: {sc.approach[:100]}...")

    print("\n" + "=" * 70)
    print("🎉 Ollama integration is working perfectly!")
    print("=" * 70)
    print("\n📊 Performance Notes:")
    print("   - Ollama runs locally (no API costs)")
    print("   - Response time depends on your hardware")
    print("   - First call may be slower (model loading)")
    print("   - Quality depends on model size")
    print("\n💡 Recommended models:")
    print("   - llama3.2:latest (lightweight, fast)")
    print("   - llama3.1:8b (better quality)")
    print("   - qwen2.5-coder:7b (optimized for code)")
    print("=" * 70 + "\n")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

    print("\n🔧 Troubleshooting:")
    print("1. Check Ollama is running: http://localhost:11434")
    print("2. Pull a model: ollama pull llama3.2")
    print("3. Check .env has correct settings")
    print("4. Restart backend if running")
    sys.exit(1)
