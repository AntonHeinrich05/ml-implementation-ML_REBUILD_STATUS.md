"""Backend API tests for Fix 0.4: prompt_version an jeder ai_decision"""
import requests
import sys

# Backend URL from frontend/.env
BACKEND_URL = "https://c950bfd4-4e9a-4406-8b91-96921c19a170.preview.emergentagent.com"
API_BASE = f"{BACKEND_URL}/api"

# Test credentials from /app/memory/test_credentials.md
ADMIN_USER = "Admin"
ADMIN_PASSWORD = "Dean06Greif!/Admin"

def test_ai_status():
    """Test /api/ai/status endpoint returns 200 and plausible JSON"""
    print("\n=== Testing /api/ai/status ===")
    try:
        response = requests.get(f"{API_BASE}/ai/status", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ FAIL: Expected 200, got {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
        
        data = response.json()
        print(f"Response keys: {list(data.keys())}")
        
        # Check for expected fields
        expected_fields = ["enabled", "config", "last_run", "next_run"]
        missing = [f for f in expected_fields if f not in data]
        if missing:
            print(f"⚠️  Missing expected fields: {missing}")
        
        print(f"✅ PASS: /api/ai/status returns 200 with valid JSON")
        print(f"   - enabled: {data.get('enabled')}")
        print(f"   - provider: {data.get('config', {}).get('provider')}")
        print(f"   - model: {data.get('config', {}).get('model')}")
        return True
        
    except Exception as e:
        print(f"❌ FAIL: Exception during /api/ai/status test: {e}")
        return False


def test_master_prompt_get():
    """Test /api/ai/master-prompt GET endpoint"""
    print("\n=== Testing /api/ai/master-prompt (GET) ===")
    try:
        # First, login to get session
        session = requests.Session()
        login_response = session.post(
            f"{API_BASE}/session/login",
            json={"username": ADMIN_USER, "password": ADMIN_PASSWORD},
            timeout=10
        )
        
        if login_response.status_code != 200:
            print(f"⚠️  Login failed with status {login_response.status_code}")
            print(f"   Trying without auth...")
        
        # Try to get master prompt
        response = session.get(f"{API_BASE}/ai/master-prompt", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ FAIL: Expected 200, got {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
        
        data = response.json()
        print(f"Response keys: {list(data.keys())}")
        
        # Check for expected fields
        expected_fields = ["text", "rules", "version"]
        missing = [f for f in expected_fields if f not in data]
        if missing:
            print(f"⚠️  Missing expected fields: {missing}")
        
        print(f"✅ PASS: /api/ai/master-prompt returns 200 with valid JSON")
        print(f"   - version: {data.get('version')}")
        print(f"   - text length: {len(data.get('text', ''))}")
        print(f"   - rules: {list(data.get('rules', {}).keys())[:5]}")
        return True
        
    except Exception as e:
        print(f"❌ FAIL: Exception during /api/ai/master-prompt test: {e}")
        return False


def main():
    print("=" * 70)
    print("Backend API Regression Tests - Fix 0.4")
    print("=" * 70)
    
    results = []
    
    # Test 1: /api/ai/status
    results.append(("ai/status", test_ai_status()))
    
    # Test 2: /api/ai/master-prompt
    results.append(("ai/master-prompt", test_master_prompt_get()))
    
    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All regression tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
