"""
Test Ollama Cloud API connection
"""
import httpx
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.core.config import settings

print("=" * 70)
print("🌐 Testing Ollama Cloud Connection")
print("=" * 70)

print(f"\n📋 Configuration:")
print(f"   Base URL: {settings.OPENAI_BASE_URL}")
print(f"   Model: {settings.OPENAI_MODEL}")
print(f"   API Key: {settings.OPENAI_API_KEY[:20]}...{settings.OPENAI_API_KEY[-10:]}")

# Test 1: Models endpoint
print(f"\n🔍 Step 1: Checking available models...")
try:
    headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
    r = httpx.get(f"{settings.OPENAI_BASE_URL.rstrip('/')}/models", headers=headers, timeout=10)

    if r.status_code == 200:
        models = r.json().get("data", [])
        print(f"✅ Connected successfully!")
        print(f"   Available models: {len(models)}")
        for m in models[:5]:
            print(f"   - {m['id']}")
    elif r.status_code == 401:
        print(f"❌ Authentication failed!")
        print(f"   API key is invalid or expired")
        print(f"\n💡 Get a new key from: https://ollama.com/settings/keys")
        sys.exit(1)
    else:
        print(f"❌ Unexpected status: {r.status_code}")
        print(f"   Response: {r.text}")
        sys.exit(1)

except Exception as e:
    print(f"❌ Connection failed: {e}")
    print(f"\n💡 Troubleshooting:")
    print(f"   1. Check your internet connection")
    print(f"   2. Verify API key at: https://ollama.com/settings/keys")
    print(f"   3. Make sure base URL is correct")
    sys.exit(1)

# Test 2: Simple completion
print(f"\n🧪 Step 2: Testing AI completion...")
try:
    body = {
        "model": settings.OPENAI_MODEL,
        "messages": [{"role": "user", "content": "Say 'OK' if you can read this"}],
        "max_tokens": 10
    }

    r = httpx.post(
        f"{settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions",
        json=body,
        headers=headers,
        timeout=30
    )

    if r.status_code == 200:
        data = r.json()
        response = data["choices"][0]["message"]["content"]
        print(f"✅ AI responded: {response}")
        print(f"   Model: {data.get('model')}")
        print(f"   Tokens: {data.get('usage', {})}")
    else:
        print(f"❌ Request failed: {r.status_code}")
        print(f"   {r.text}")
        sys.exit(1)

except Exception as e:
    print(f"❌ AI call failed: {e}")
    sys.exit(1)

# Test 3: Integration with PROJECT ORACLE
print(f"\n🔗 Step 3: Testing PROJECT ORACLE integration...")
try:
    from app.services.ai.providers import get_provider
    from app.services.ai.features import generate_scenarios

    provider = get_provider()
    print(f"✅ Provider: {provider.source_label}")
    print(f"   Is Demo: {provider.is_demo}")

    if provider.is_demo:
        print(f"\n⚠️  Still using Demo mode!")
        print(f"   This means the API key is not being used")
        print(f"   Check .env file and restart backend")
        sys.exit(1)

    print(f"\n🎬 Generating scenarios with Ollama Cloud...")
    result, files = generate_scenarios(
        provider,
        "Add user authentication",
        {"nodes": [{"id": "auth.py", "type": "file", "fan_in": 2, "fan_out": 3}], "edges": []}
    )

    print(f"✅ Generated {len(result.scenarios)} scenarios!")
    print(f"\n   Example: {result.scenarios[0].title}")
    print(f"   Complexity: {result.scenarios[0].complexity}/10")
    print(f"   Effort: {result.scenarios[0].effort_hours_low}-{result.scenarios[0].effort_hours_high}h")

    print("\n" + "=" * 70)
    print("🎉 Ollama Cloud is working perfectly with PROJECT ORACLE!")
    print("=" * 70)
    print(f"\n💰 Pricing:")
    print(f"   Check your usage at: https://ollama.com/pricing")
    print(f"   Most models are pay-per-token")

except Exception as e:
    print(f"❌ Integration test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("=" * 70)
