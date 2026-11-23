import os
import httpx

api_key = os.getenv("OLLAMA_API_KEY", "")
headers = {"Authorization": f"Bearer {api_key}"}

urls = [
    "https://api.ollama.com/v1",
    "https://api.ollama.com",
    "https://cloud.ollama.com/v1",
    "https://ollama.com/api/v1",
]

print("Testing different API URLs...\n")

for base_url in urls:
    try:
        print(f"🔍 {base_url}")
        r = httpx.get(f"{base_url}/models", headers=headers, timeout=10, follow_redirects=True)
        print(f"   Status: {r.status_code}")
        if r.status_code == 200:
            print(f"   ✅ SUCCESS!")
            print(f"   Models: {len(r.json().get('data', []))}")
            break
        else:
            print(f"   Response: {r.text[:100]}")
    except Exception as e:
        print(f"   ❌ {type(e).__name__}: {e}")
    print()
