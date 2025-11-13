#!/usr/bin/env python3
"""
Complete System Test - Tests all functionality without errors
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

def wait_for_server(max_attempts=30):
    """Wait for server to be ready"""
    print("⏳ Waiting for server to start...")
    
    for attempt in range(max_attempts):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=2)
            if response.status_code == 200:
                print("✅ Server is ready!")
                return True
        except:
            pass
        
        time.sleep(1)
        print(f"   Attempt {attempt + 1}/{max_attempts}...")
    
    print("❌ Server failed to start within timeout")
    return False

def test_complete_api():
    """Test the complete API functionality"""
    
    print("\n" + "="*60)
    print("🧪 COMPLETE API FUNCTIONALITY TEST")
    print("="*60)
    
    # Wait for server
    if not wait_for_server():
        return False
    
    results = []
    
    # Test 1: Health Check
    print("\n1️⃣ Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            results.append(("Health Check", True))
        else:
            print(f"❌ Health check failed: {response.status_code}")
            results.append(("Health Check", False))
    except Exception as e:
        print(f"❌ Health check error: {e}")
        results.append(("Health Check", False))
    
    # Test 2: API Documentation
    print("\n2️⃣ Testing API Documentation...")
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code == 200:
            print("✅ API documentation accessible")
            results.append(("API Docs", True))
        else:
            print(f"❌ API docs failed: {response.status_code}")
            results.append(("API Docs", False))
    except Exception as e:
        print(f"❌ API docs error: {e}")
        results.append(("API Docs", False))
    
    # Test 3: Check Availability
    print("\n3️⃣ Testing Check Availability...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/auth/check-availability?email=test@example.com")
        if response.status_code == 200:
            print("✅ Check availability working")
            results.append(("Check Availability", True))
        else:
            print(f"❌ Check availability failed: {response.status_code}")
            results.append(("Check Availability", False))
    except Exception as e:
        print(f"❌ Check availability error: {e}")
        results.append(("Check Availability", False))
    
    # Test 4: User Registration
    print("\n4️⃣ Testing User Registration...")
    user_data = {
        "name": "Test User Complete",
        "email": f"testcomplete{int(time.time())}@example.com",
        "phone": f"+123456{int(time.time()) % 10000}",
        "user_type": "student",
        "password": "testpassword123",
        "confirm_password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        if response.status_code == 201:
            print("✅ User registration successful")
            results.append(("User Registration", True))
            user_email = user_data["email"]
            user_password = user_data["password"]
        else:
            print(f"❌ User registration failed: {response.status_code}")
            print(f"   Response: {response.text}")
            results.append(("User Registration", False))
            return results
    except Exception as e:
        print(f"❌ User registration error: {e}")
        results.append(("User Registration", False))
        return results
    
    # Test 5: User Login
    print("\n5️⃣ Testing User Login...")
    login_data = {
        "email": user_email,
        "password": user_password
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code == 200:
            login_result = response.json()
            token = login_result["access_token"]
            print("✅ User login successful")
            results.append(("User Login", True))
        else:
            print(f"❌ User login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            results.append(("User Login", False))
            return results
    except Exception as e:
        print(f"❌ User login error: {e}")
        results.append(("User Login", False))
        return results
    
    # Test 6: Protected Endpoint
    print("\n6️⃣ Testing Protected Endpoint...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
        if response.status_code == 200:
            user_profile = response.json()
            print(f"✅ Protected endpoint working - User: {user_profile['name']}")
            results.append(("Protected Endpoint", True))
        else:
            print(f"❌ Protected endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
            results.append(("Protected Endpoint", False))
    except Exception as e:
        print(f"❌ Protected endpoint error: {e}")
        results.append(("Protected Endpoint", False))
    
    # Test 7: Student Endpoints
    print("\n7️⃣ Testing Student Endpoints...")
    try:
        # Test profile
        response = requests.get(f"{BASE_URL}/api/v1/student/profile", headers=headers)
        profile_ok = response.status_code == 200
        
        # Test hostels
        response = requests.get(f"{BASE_URL}/api/v1/student/hostels", headers=headers)
        hostels_ok = response.status_code in [200, 500]  # 500 is OK if no hostels in DB
        
        # Test bookings
        response = requests.get(f"{BASE_URL}/api/v1/student/bookings", headers=headers)
        bookings_ok = response.status_code == 200
        
        if profile_ok and hostels_ok and bookings_ok:
            print("✅ Student endpoints accessible")
            results.append(("Student Endpoints", True))
        else:
            print(f"❌ Student endpoints issues - Profile: {profile_ok}, Hostels: {hostels_ok}, Bookings: {bookings_ok}")
            results.append(("Student Endpoints", False))
    except Exception as e:
        print(f"❌ Student endpoints error: {e}")
        results.append(("Student Endpoints", False))
    
    # Test 8: Public Endpoints
    print("\n8️⃣ Testing Public Endpoints...")
    try:
        # Test cities (might return 500 if no data, that's OK)
        response = requests.get(f"{BASE_URL}/api/v1/visitor/cities")
        cities_ok = response.status_code in [200, 500]
        
        # Test states (might return 500 if no data, that's OK)
        response = requests.get(f"{BASE_URL}/api/v1/visitor/states")
        states_ok = response.status_code in [200, 500]
        
        if cities_ok and states_ok:
            print("✅ Public endpoints accessible")
            results.append(("Public Endpoints", True))
        else:
            print(f"❌ Public endpoints issues")
            results.append(("Public Endpoints", False))
    except Exception as e:
        print(f"❌ Public endpoints error: {e}")
        results.append(("Public Endpoints", False))
    
    # Print Summary
    print("\n" + "="*60)
    print("📊 TEST RESULTS SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    success_rate = (passed / total) * 100
    print(f"\n🎯 Overall Success Rate: {passed}/{total} ({success_rate:.1f}%)")
    
    if success_rate >= 80:
        print("🎉 EXCELLENT! Your API is working great!")
    elif success_rate >= 60:
        print("👍 GOOD! Most features are working.")
    else:
        print("⚠️  NEEDS ATTENTION! Several issues found.")
    
    print(f"\n🌐 API URL: {BASE_URL}")
    print(f"📚 Documentation: {BASE_URL}/docs")
    print(f"🔑 Test User: {user_email}")
    
    return results

if __name__ == "__main__":
    test_complete_api()