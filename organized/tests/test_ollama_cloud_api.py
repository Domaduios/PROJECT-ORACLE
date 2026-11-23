import os
import httpx
import json

api_key = os.getenv("OLLAMA_API_KEY", "")
base_url = "https://api.ollama.com/v1"
headers = {"Authorization": f"Bearer {api_key}"}

print("=" * 70)
print("🔍 Testing Ollama Cloud API Endpoints")
print("=" * 70)

# Test 1: GET /models
print(f"\n1️⃣ GET {base_url}/models")
r = httpx.get(f"{base_url}/models", headers=headers, timeout=10, follow_redirects=True)
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    models = r.json().get("data", [])
    print(f"   ✅ Found {len(models)} models")
    print(f"   First 5: {[m['id'] for m in models[:5]]}")
else:
    print(f"   ❌ {r.text[:200]}")

# Test 2: POST /chat/completions (OpenAI-compatible)
print(f"\n2️⃣ POST {base_url}/chat/completions")
body = {
    "model": "llama3.2",
    "messages": [{"role": "user", "content": "Say OK"}],
    "max_tokens": 10
}
r = httpx.post(
    f"{base_url}/chat/completions", 
    json=body, 
    headers=headers, 
    timeout=45,
    follow_redirects=True
)
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   ✅ Response: {r.json()['choices'][0]['message']['content']}")
elif r.status_code == 405:
    print(f"   ⚠️  Method Not Allowed - trying alternative...")
    
# Test 3: POST /api/chat (Native Ollama API)
print(f"\n3️⃣ POST {base_url.replace('/v1', '')}/api/chat")
body2 = {
    "model": "llama3.2",
    "messages": [{"role": "user", "content": "Say OK"}],
    "stream": False
}
r = httpx.post(
    f"{base_url.replace('/v1', '')}/api/chat",
    json=body2,
    headers=headers,
    timeout=45,
    follow_redirects=True
)
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   ✅ Response: {r.json().get('message', {}).get('content', 'N/A')}")
else:
    print(f"   ❌ {r.text[:200]}")

# Test 4: POST /api/generate (Native Ollama API)
print(f"\n4️⃣ POST {base_url.replace('/v1', '')}/api/generate")
body3 = {
    "model": "llama3.2",
    "prompt": "Say OK in one word",
    "stream": False
}
r = httpx.post(
    f"{base_url.replace('/v1', '')}/api/generate",
    json=body3,
    headers=headers,
    timeout=45,
    follow_redirects=True
)
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   ✅ Response: {r.json().get('response', 'N/A')}")
else:
    print(f"   ❌ {r.text[:200]}")

print("\n" + "=" * 70)
