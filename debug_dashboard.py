#!/usr/bin/env python3
"""
Debug dashboard metrics endpoint
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def debug_dashboard():
    # Login first
    login_data = {
        "email": "supervisor@test.com",
        "password": "supervisor123"
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/auth/supervisor/login", json=login_data)
    if response.status_code != 200:
        print(f"Login failed: {response.text}")
        return
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test dashboard metrics with detailed error
    print("Testing dashboard metrics...")
    response = requests.get(f"{BASE_URL}/api/v1/supervisor/dashboard/metrics", headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code != 200:
        print("❌ Dashboard metrics failed")
    else:
        print("✅ Dashboard metrics working")
        print(f"Data: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    debug_dashboard()