import os
import httpx

api_key = os.getenv("OLLAMA_API_KEY", "")
base_url = "https://api.ollama.com"
headers = {"Authorization": f"Bearer {api_key}"}

print("=" * 70)
print("🧪 Testing Ollama Cloud with correct model")
print("=" * 70)

# Try gemma4:31b-cloud (free plan)
model = "gemma4:31b-cloud"

print(f"\n✅ Using model: {model}")
print(f"   (This is in the Free plan)")

body = {
    "model": model,
    "prompt": "Respond with exactly: 'Integration successful!'",
    "stream": False,
    "options": {"temperature": 0.1}
}

print(f"\n📡 POST {base_url}/api/generate")
r = httpx.post(
    f"{base_url}/api/generate",
    json=body,
    headers=headers,
    timeout=60,
    follow_redirects=True
)

print(f"   Status: {r.status_code}")

if r.status_code == 200:
    data = r.json()
    response = data.get("response", "").strip()
    print(f"   ✅ AI Response: '{response}'")
    print(f"\n📊 Stats:")
    print(f"   Total duration: {data.get('total_duration', 0) / 1e9:.2f}s")
    print(f"   Load duration: {data.get('load_duration', 0) / 1e9:.2f}s")
    print(f"   Eval count: {data.get('eval_count', 0)} tokens")
    print("\n" + "=" * 70)
    print("🎉 Ollama Cloud is working!")
    print("=" * 70)
elif r.status_code == 402:
    print(f"   💳 Payment Required")
    print(f"   {r.json().get('error', 'Unknown error')}")
    print(f"\n💡 This model needs a paid plan")
    print(f"   Check: https://ollama.com/pricing")
else:
    print(f"   ❌ Error: {r.text}")

print("\n📋 Available models for you:")
r_models = httpx.get(f"{base_url}/v1/models", headers=headers, timeout=10, follow_redirects=True)
if r_models.status_code == 200:
    models = r_models.json().get("data", [])
    print(f"\n   Total: {len(models)} models")
    print(f"\n   🆓 Recommended for free plan:")
    for m in models:
        if 'free' in m['id'].lower() or 'cloud' in m['id'].lower():
            print(f"   - {m['id']}")
