"""
Quick test to verify AI service is working properly.
Tests demo mode, provider detection, and scenario generation.
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.services.ai.providers import get_provider, available_providers, DemoProvider
from app.services.ai.features import generate_scenarios, suggest_tests


def test_providers():
    """Test provider availability and configuration."""
    print("🔍 Testing AI Providers...")
    print("-" * 60)

    providers = available_providers()
    for p in providers:
        status = "✅ Configured" if p.configured else "❌ Not configured"
        demo_label = " (DEMO)" if p.is_demo else ""
        print(f"{p.id:12} | {status:20} | {p.model}{demo_label}")
        print(f"             {p.note}")

    print("\n" + "=" * 60)
    return providers


def test_demo_scenario():
    """Test demo scenario generation."""
    print("\n🎯 Testing Scenario Generation (Demo Mode)...")
    print("-" * 60)

    provider = get_provider("demo")
    assert isinstance(provider, DemoProvider), "Should get demo provider"
    print(f"✅ Provider: {provider.source_label}")

    # Test scenario generation
    change_request = "Add user authentication with JWT tokens"
    mock_graph = {
        "nodes": [
            {"id": "app/auth.py", "type": "file", "fan_in": 5, "fan_out": 2},
            {"id": "app/models/user.py", "type": "file", "fan_in": 8, "fan_out": 1},
            {"id": "app/api/auth.py", "type": "file", "fan_in": 2, "fan_out": 3},
        ],
        "edges": []
    }

    result, files = generate_scenarios(provider, change_request, mock_graph)

    print(f"✅ Generated {len(result.scenarios)} scenarios")
    print(f"   Candidate files: {len(files)}")

    for i, scenario in enumerate(result.scenarios, 1):
        print(f"\n  📋 Scenario {i}: {scenario.title}")
        print(f"     Complexity: {scenario.complexity}/10")
        print(f"     Risk: {scenario.risk}/10")
        print(f"     Maintainability: {scenario.maintainability}/10")
        print(f"     Effort: {scenario.effort_hours_low}-{scenario.effort_hours_high}h")
        print(f"     Confidence: {scenario.confidence:.0%}")
        print(f"     Affected files: {len(scenario.affected_files)}")

    print("\n" + "=" * 60)
    return result


def test_demo_tests():
    """Test demo test generation."""
    print("\n🧪 Testing Test Generation (Demo Mode)...")
    print("-" * 60)

    provider = get_provider("demo")
    result = suggest_tests(
        provider,
        "User can login with email and password",
        "Users must authenticate before accessing protected resources",
        "- Valid credentials return JWT token\n- Invalid credentials rejected\n- Token expires after 24h"
    )

    print(f"✅ Generated {len(result.tests)} test cases")

    by_kind = {}
    for test in result.tests:
        by_kind.setdefault(test.kind, []).append(test)

    for kind, tests in by_kind.items():
        print(f"\n  🔹 {kind.upper()} tests: {len(tests)}")
        for t in tests[:2]:  # Show first 2 of each kind
            print(f"     - {t.title[:80]}")

    print("\n" + "=" * 60)
    return result


def main():
    print("\n" + "=" * 60)
    print("🚀 PROJECT ORACLE - AI Service Test")
    print("=" * 60)

    try:
        # Test 1: Provider detection
        providers = test_providers()

        # Test 2: Demo scenario generation
        scenarios = test_demo_scenario()

        # Test 3: Demo test generation
        tests = test_demo_tests()

        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        print("\n📝 Summary:")
        print(f"   - Providers available: {len(providers)}")
        print(f"   - Scenarios generated: {len(scenarios.scenarios)}")
        print(f"   - Test cases generated: {len(tests.tests)}")
        print("\n💡 The AI service is working correctly!")
        print("   To use real AI, set OPENAI_API_KEY or ANTHROPIC_API_KEY in .env")
        print("=" * 60 + "\n")

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
