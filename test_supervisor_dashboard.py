#!/usr/bin/env python3
"""Test supervisor dashboard"""
import requests
import json

# First login
print("Step 1: Login...")
login_url = "http://localhost:8000/api/v1/auth/login"
login_data = {
    "email": "supervisor@hostel.com",
    "password": "supervisor123"
}

response = requests.post(login_url, json=login_data)
if response.status_code != 200:
    print(f"Login failed: {response.text}")
    exit(1)

token_data = response.json()
access_token = token_data["access_token"]
print(f"Login successful! Token: {access_token[:50]}...")

# Test supervisor dashboard
print("\nStep 2: Testing supervisor dashboard...")
dashboard_url = "http://localhost:8000/api/v1/supervisor/dashboard/metrics"
headers = {
    "Authorization": f"Bearer {access_token}"
}

response = requests.get(dashboard_url, headers=headers)
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

if response.status_code == 200:
    print("\n✓ SUCCESS! Supervisor dashboard is working!")
else:
    print("\n✗ ERROR! Dashboard returned an error")
