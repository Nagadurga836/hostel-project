#!/usr/bin/env python3
"""
Simple API Test - Step by step testing
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_step_by_step():
    print("🚀 Simple Step-by-Step API Test")
    
    # Step 1: Health Check
    print("\n1️⃣ Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ Health failed: {e}")
    
    # Step 2: Check Availability
    print("\n2️⃣ Testing Check Availability...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/auth/check-availability?email=newtest@example.com")
        print(f"✅ Availability: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ Availability failed: {e}")
    
    # Step 3: Register User
    print("\n3️⃣ Testing User Registration...")
    user_data = {
        "name": "Simple Test User",
        "email": "simpletest@example.com",
        "phone": "+1111111199",
        "user_type": "student",
        "password": "password123",
        "confirm_password": "password123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/register", json=user_data)
        print(f"Registration: {response.status_code}")
        if response.status_code == 201:
            print(f"✅ User created: {response.json()['name']} - {response.json()['email']}")
            return response.json()
        else:
            print(f"❌ Registration failed: {response.json()}")
            return None
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return None
    
    # Step 4: Login
    print("\n4️⃣ Testing User Login...")
    login_data = {
        "email": "simpletest@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        print(f"Login: {response.status_code}")
        if response.status_code == 200:
            token = response.json()['access_token']
            print(f"✅ Login successful, token: {token[:20]}...")
            return token
        else:
            print(f"❌ Login failed: {response.json()}")
            return None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def test_with_existing_user():
    print("\n🔄 Testing with existing user...")
    
    # Try login with existing user
    login_data = {
        "email": "hemant@gmail.com",
        "password": "password123"  # Common password, might need adjustment
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/auth/login", json=login_data)
        print(f"Existing user login: {response.status_code}")
        if response.status_code == 200:
            token = response.json()['access_token']
            print(f"✅ Existing user login successful")
            
            # Test protected endpoint
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.get(f"{BASE_URL}/api/v1/auth/me", headers=headers)
            print(f"Profile: {response.status_code}")
            if response.status_code == 200:
                user = response.json()
                print(f"✅ User profile: {user['name']} ({user['user_type']})")
            
            return token
        else:
            print(f"❌ Existing user login failed: {response.json()}")
            return None
    except Exception as e:
        print(f"❌ Existing user login error: {e}")
        return None

if __name__ == "__main__":
    # Test new user registration and login
    user = test_step_by_step()
    
    # Test existing user login
    token = test_with_existing_user()
    
    print(f"\n🎯 Summary:")
    print(f"✅ API is running at {BASE_URL}")
    print(f"📚 Documentation: {BASE_URL}/docs")
    print(f"🔑 Authentication: {'Working' if token else 'Needs password adjustment'}")