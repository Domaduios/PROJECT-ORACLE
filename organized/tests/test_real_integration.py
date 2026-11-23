#!/usr/bin/env python3
"""Test real AI integration with Ollama Cloud"""
import os
import sys
import httpx

sys.path.insert(0, 'backend')
from app.core.config import settings

print("=" * 70)
print("🔗 Testing Ollama Cloud Integration")
print("=" * 70)

# Test 1: Configuration
print(f"\n📋 Configuration:")
print(f"   Base URL: {settings.OPENAI_BASE_URL}")
print(f"   Model: {settings.OPENAI_MODEL}")
print(f"   Key: ...{settings.OPENAI_API_KEY[-20:]}")

# Test 2: List models
print(f"\n🔍 Step 1: Fetching available models...")
try:
    headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
    r = httpx.get(
        f"{settings.OPENAI_BASE_URL.rstrip('/')}/models",
        headers=headers,
        timeout=10,
        follow_redirects=True
    )

    if r.status_code == 200:
        models = r.json().get("data", [])
        print(f"✅ Found {len(models)} models")
        print(f"\n   Recommended for coding:")
        for m in models:
            if 'code' in m['id'].lower() or 'qwen' in m['id'].lower():
                print(f"   - {m['id']}")
    elif r.status_code == 401:
        print(f"❌ Authentication failed!")
        print(f"   Get new key: https://ollama.com/settings/keys")
        sys.exit(1)
    else:
        print(f"❌ Status {r.status_code}: {r.text[:200]}")
        sys.exit(1)
except Exception as e:
    print(f"❌ Failed: {e}")
    sys.exit(1)

# Test 3: Simple AI call
print(f"\n🧪 Step 2: Testing AI completion...")
try:
    body = {
        "model": settings.OPENAI_MODEL,
        "messages": [{"role": "user", "content": "Respond with exactly: 'Integration test passed'"}],
        "max_tokens": 20,
        "temperature": 0.1
    }

    r = httpx.post(
        f"{settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions",
        json=body,
        headers=headers,
        timeout=45,
        follow_redirects=True
    )

    if r.status_code == 200:
        data = r.json()
        response = data["choices"][0]["message"]["content"].strip()
        tokens_used = data.get("usage", {}).get("total_tokens", "?")
        print(f"✅ AI Response: '{response}'")
        print(f"   Tokens used: {tokens_used}")
        print(f"   Model: {data.get('model')}")
    else:
        print(f"❌ API Error {r.status_code}")
        print(f"   {r.text[:300]}")
        sys.exit(1)
except Exception as e:
    print(f"❌ AI call failed: {e}")
    sys.exit(1)

# Test 4: PROJECT ORACLE integration
print(f"\n🎯 Step 3: Testing PROJECT ORACLE AI service...")
try:
    from app.services.ai.providers import get_provider

    provider = get_provider()
    print(f"✅ Provider initialized")
    print(f"   Type: {provider.source_label}")
    print(f"   Is Demo: {provider.is_demo}")

    if provider.is_demo:
        print(f"\n⚠️  WARNING: Still using Demo mode!")
        print(f"   .env changes require backend restart")
    else:
        print(f"\n🎉 Real AI is active!")

except Exception as e:
    print(f"❌ Provider init failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("✅ Ollama Cloud is connected and ready!")
print("=" * 70)
print(f"\n💡 Next steps:")
print(f"   1. Restart backend: npm run dev")
print(f"   2. Open UI: http://localhost:3000")
print(f"   3. Create project and test AI features")
print(f"\n💰 Monitor usage at: https://ollama.com/pricing")
print("=" * 70)
