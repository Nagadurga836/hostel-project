#!/usr/bin/env python3
"""
Comprehensive API Test Script for Hostel Management System
This script demonstrates all the key API endpoints and their functionality.
"""
import requests
import json
import time
from datetime import datetime, date

# Base URL for the API
BASE_URL = "http://127.0.0.1:8000"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*60)
    print(f"🎯 {title}")
    print("="*60)

def print_response(response, title="Response"):
    """Print formatted API response"""
    print(f"\n📡 {title}:")
    print(f"Status Code: {response.status_code}")
    try:
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2, default=str)}")
    except:
        print(f"Response: {response.text}")
    print("-" * 40)

def test_health_check():
    """Test the health check endpoint"""
    print_section("HEALTH CHECK")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print_response(response, "Health Check")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_root_endpoint():
    """Test the root endpoint"""
    print_section("ROOT ENDPOINT")
    
    try:
        response = requests.get(f"{BASE_URL}/")
        print_response(response, "Root Endpoint")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Root endpoint failed: {e}")
        return False

def test_check_availability():
    """Test the check availability endpoint"""
    print_section("CHECK AVAILABILITY")
    
    try:
        # Check existing email
        response = requests.get(f"{BASE_URL}/api/v1/auth/check-availability?email=hemant@gmail.com")
        print_response(response, "Check Existing Email")
        
        # Check new email
        response = requests.get(f"{BASE_URL}/api/v1/auth/check-availability?email=newuser@example.com")
        print_response(response, "Check New Email")
        
        # Check existing phone
        response = requests.get(f"{BASE_URL}/api/v1/auth/check-availability?phone=9130665527")
        print_response(response, "Check Existing Phone")
        
        # Check new phone
        response = requests.get(f"{BASE_URL}/api/v1/auth/check-availability?phone=+1234567999")
        print_response(response, "Check New Phone")
        
        return True
    except Exception as e:
        print(f"❌ Check availability failed: {e}")
        return False

def test_user_registration():
    """Test user registration"""
    print_section("USER REGISTRATION")
    
    # Test data for new user
    new_user = {
        "name": "API Test User",
        "email": "apitest@example.com",
        "phone": "+1234567999",
        "user_type": "student",
        "password": "testpassword123",
        "confirm_password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=new_user)
        print_response(response, "User Registration")
        
        if response.status_code == 201:
            return response.json()
        else:
            return None
    except Exception as e:
        print(f"❌ User registration failed: {e}")
        return None

def test_user_login(email, password):
    """Test user login"""
    print_section("USER LOGIN")
    
    login_data = {
        "email": email,
        "password": password
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        print_response(response, "User Login")
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        print(f"❌ User login failed: {e}")
        return None

def test_supervisor_login():
    """Test supervisor login with existing user"""
    print_section("SUPERVISOR LOGIN")
    
    # Try to login as supervisor (this might fail if user is not supervisor)
    login_data = {
        "email": "hemant@gmail.com",  # Using existing user
        "password": "password123"  # You might need to adjust this
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/supervisor/login", json=login_data)
        print_response(response, "Supervisor Login")
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        print(f"❌ Supervisor login failed: {e}")
        return None

def test_protected_endpoint(token):
    """Test protected endpoint with authentication"""
    print_section("PROTECTED ENDPOINT")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
        print_response(response, "Get Current User")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Protected endpoint failed: {e}")
        return False

def test_visitor_endpoints():
    """Test visitor/public endpoints"""
    print_section("VISITOR ENDPOINTS")
    
    try:
        # Test hostel search
        response = requests.get(f"{BASE_URL}/api/v1/visitor/hostels?page=1&size=5")
        print_response(response, "Search Hostels")
        
        # Test cities
        response = requests.get(f"{BASE_URL}/api/v1/visitor/cities")
        print_response(response, "Get Cities")
        
        # Test states
        response = requests.get(f"{BASE_URL}/api/v1/visitor/states")
        print_response(response, "Get States")
        
        # Test price range
        response = requests.get(f"{BASE_URL}/api/v1/visitor/price-range")
        print_response(response, "Get Price Range")
        
        # Test featured hostels
        response = requests.get(f"{BASE_URL}/api/v1/visitor/featured-hostels")
        print_response(response, "Get Featured Hostels")
        
        return True
    except Exception as e:
        print(f"❌ Visitor endpoints failed: {e}")
        return False

def test_student_endpoints(token):
    """Test student endpoints"""
    print_section("STUDENT ENDPOINTS")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        # Test profile
        response = requests.get(f"{BASE_URL}/api/v1/student/profile", headers=headers)
        print_response(response, "Get Student Profile")
        
        # Test hostel search
        response = requests.get(f"{BASE_URL}/api/v1/student/hostels?page=1&size=3", headers=headers)
        print_response(response, "Student Hostel Search")
        
        # Test bookings
        response = requests.get(f"{BASE_URL}/api/v1/student/bookings", headers=headers)
        print_response(response, "Get Student Bookings")
        
        # Test payments
        response = requests.get(f"{BASE_URL}/api/v1/student/payments", headers=headers)
        print_response(response, "Get Student Payments")
        
        # Test complaints
        response = requests.get(f"{BASE_URL}/api/v1/student/complaints", headers=headers)
        print_response(response, "Get Student Complaints")
        
        # Test notices
        response = requests.get(f"{BASE_URL}/api/v1/student/notices", headers=headers)
        print_response(response, "Get Student Notices")
        
        # Test leave applications
        response = requests.get(f"{BASE_URL}/api/v1/student/leave-applications", headers=headers)
        print_response(response, "Get Leave Applications")
        
        return True
    except Exception as e:
        print(f"❌ Student endpoints failed: {e}")
        return False

def test_api_documentation():
    """Test API documentation endpoints"""
    print_section("API DOCUMENTATION")
    
    try:
        # Test OpenAPI docs
        response = requests.get(f"{BASE_URL}/docs")
        print(f"📚 API Documentation: {response.status_code}")
        if response.status_code == 200:
            print("✅ API docs are accessible at http://127.0.0.1:8000/docs")
        
        # Test OpenAPI JSON
        response = requests.get(f"{BASE_URL}/openapi.json")
        print(f"📋 OpenAPI JSON: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"❌ API documentation test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting Hostel Management System API Tests")
    print(f"🌐 Base URL: {BASE_URL}")
    print(f"⏰ Test started at: {datetime.now()}")
    
    results = []
    
    # Test 1: Health Check
    results.append(("Health Check", test_health_check()))
    
    # Test 2: Root Endpoint
    results.append(("Root Endpoint", test_root_endpoint()))
    
    # Test 3: Check Availability
    results.append(("Check Availability", test_check_availability()))
    
    # Test 4: User Registration
    new_user = test_user_registration()
    results.append(("User Registration", new_user is not None))
    
    # Test 5: User Login
    token = None
    if new_user:
        login_result = test_user_login("apitest@example.com", "testpassword123")
        results.append(("User Login", login_result is not None))
        if login_result:
            token = login_result.get("access_token")
    else:
        # Try with existing user
        login_result = test_user_login("hemant@gmail.com", "password123")
        results.append(("User Login (existing)", login_result is not None))
        if login_result:
            token = login_result.get("access_token")
    
    # Test 6: Supervisor Login
    results.append(("Supervisor Login", test_supervisor_login() is not None))
    
    # Test 7: Protected Endpoint
    if token:
        results.append(("Protected Endpoint", test_protected_endpoint(token)))
    else:
        results.append(("Protected Endpoint", False))
    
    # Test 8: Visitor Endpoints
    results.append(("Visitor Endpoints", test_visitor_endpoints()))
    
    # Test 9: Student Endpoints
    if token:
        results.append(("Student Endpoints", test_student_endpoints(token)))
    else:
        results.append(("Student Endpoints", False))
    
    # Test 10: API Documentation
    results.append(("API Documentation", test_api_documentation()))
    
    # Print Summary
    print_section("TEST SUMMARY")
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n📊 Results: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
    
    if passed == total:
        print("🎉 All tests passed! Your API is working perfectly!")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    print(f"\n🌐 Access your API at: {BASE_URL}")
    print(f"📚 API Documentation: {BASE_URL}/docs")
    print(f"⏰ Test completed at: {datetime.now()}")

if __name__ == "__main__":
    main()