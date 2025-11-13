#!/usr/bin/env python3
"""Test login endpoint"""
import requests
import json

# Test login
url = "http://localhost:8000/api/v1/auth/login"
data = {
    "email": "supervisor@hostel.com",
    "password": "supervisor123"
}

print("Testing login...")
print(f"URL: {url}")
print(f"Data: {json.dumps(data, indent=2)}")

try:
    response = requests.post(url, json=data)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"\nError: {e}")
    print(f"Response text: {response.text if 'response' in locals() else 'No response'}")
