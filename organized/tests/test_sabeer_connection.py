"""
Quick test for Sabeer.ai API connection
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.services.ai.providers import get_provider, available_providers
from app.services.ai.features import generate_scenarios

print("=" * 60)
print("🔍 Testing Sabeer.ai Connection")
print("=" * 60)

# Check providers
providers = available_providers()
for p in providers:
    status = "✅" if p.configured else "❌"
    print(f"{status} {p.id:12} | {p.model}")

print("\n" + "=" * 60)

# Try to get provider
try:
    provider = get_provider()
    print(f"✅ Active Provider: {provider.source_label}")
    print(f"   Is Demo: {provider.is_demo}")

    if not provider.is_demo:
        print("\n🧪 Testing real AI call...")

        # Test scenario generation
        change = "Add user authentication"
        graph = {
            "nodes": [
                {"id": "app/auth.py", "type": "file", "fan_in": 5, "fan_out": 2},
            ],
            "edges": []
        }

        result, files = generate_scenarios(provider, change, graph)

        print(f"✅ AI Call Succeeded!")
        print(f"   Generated {len(result.scenarios)} scenarios")
        print(f"\n   Example scenario: {result.scenarios[0].title}")
        print(f"   Complexity: {result.scenarios[0].complexity}/10")
        print(f"   Confidence: {result.scenarios[0].confidence:.0%}")
        print("\n✅ Sabeer.ai is working perfectly!")
    else:
        print("\n⚠️  Still using Demo mode")
        print("   Make sure you added the API key to .env")

except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Check API key in .env file")
    print("2. Make sure key starts with 'sk-'")
    print("3. No extra spaces around the key")
    print("4. Restart backend if running")

print("=" * 60)
