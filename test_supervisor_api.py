"""
Test script to verify all 4 supervisor features are working
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_feature_1_authentication():
    """Test Feature 1: Supervisor Authentication"""
    print("\n" + "="*60)
    print("TEST 1: Supervisor Authentication")
    print("="*60)
    
    url = f"{BASE_URL}/api/v1/auth/supervisor/login"
    payload = {
        "email": "admin@hostelmanagement.com",
        "password": "admin123"
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Supervisor login successful")
            print(f"   Access Token: {data['access_token'][:50]}...")
            print(f"   User Type: {data['user']['user_type']}")
            print(f"   User Email: {data['user']['email']}")
            return data['access_token']
        else:
            print(f"❌ FAIL - {response.text}")
            return None
    except Exception as e:
        print(f"❌ ERROR - {e}")
        return None


def test_feature_2_dashboard(token):
    """Test Feature 2: Supervisor Dashboard APIs"""
    print("\n" + "="*60)
    print("TEST 2: Supervisor Dashboard APIs")
    print("="*60)
    
    if not token:
        print("❌ SKIP - No token available")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test dashboard metrics
    url = f"{BASE_URL}/api/v1/supervisor/dashboard/metrics"
    try:
        response = requests.get(url, headers=headers)
        print(f"\n2a. Dashboard Metrics - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Dashboard metrics retrieved")
            print(f"   Active Complaints: {data.get('active_complaints', 0)}")
            print(f"   Pending Tasks: {data.get('pending_tasks', 0)}")
            print(f"   Today's Attendance: {data.get('today_attendance', 0)}")
            print(f"   Total Students: {data.get('total_students', 0)}")
        else:
            print(f"❌ FAIL - {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")
    
    # Test quick stats
    url = f"{BASE_URL}/api/v1/supervisor/dashboard/quick-stats"
    try:
        response = requests.get(url, headers=headers)
        print(f"\n2b. Quick Stats - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Quick stats retrieved")
            print(f"   Today Present: {data.get('today_present', 0)}")
            print(f"   Today Absent: {data.get('today_absent', 0)}")
            print(f"   Pending Leaves: {data.get('pending_leaves', 0)}")
            print(f"   Critical Complaints: {data.get('critical_complaints', 0)}")
        else:
            print(f"❌ FAIL - {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")


def test_feature_3_complaints(token):
    """Test Feature 3: Supervisor Complaint Handling"""
    print("\n" + "="*60)
    print("TEST 3: Supervisor Complaint Handling")
    print("="*60)
    
    if not token:
        print("❌ SKIP - No token available")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test get complaints
    url = f"{BASE_URL}/api/v1/supervisor/complaints?page=1&size=10"
    try:
        response = requests.get(url, headers=headers)
        print(f"\n3a. Get Complaints - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Complaints list retrieved")
            print(f"   Total Complaints: {data.get('total', 0)}")
            print(f"   Current Page: {data.get('page', 1)}")
            print(f"   Items Returned: {len(data.get('items', []))}")
        else:
            print(f"❌ FAIL - {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")
    
    # Test with filters
    url = f"{BASE_URL}/api/v1/supervisor/complaints?status=open&assigned_to_me=true"
    try:
        response = requests.get(url, headers=headers)
        print(f"\n3b. Get Complaints (Filtered) - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Filtered complaints retrieved")
            print(f"   Filtered Results: {data.get('total', 0)}")
        else:
            print(f"❌ FAIL - {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")


def test_feature_4_attendance(token):
    """Test Feature 4: Supervisor Attendance Operations"""
    print("\n" + "="*60)
    print("TEST 4: Supervisor Attendance Operations")
    print("="*60)
    
    if not token:
        print("❌ SKIP - No token available")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test get attendance records
    url = f"{BASE_URL}/api/v1/supervisor/attendance?page=1&size=10"
    try:
        response = requests.get(url, headers=headers)
        print(f"\n4a. Get Attendance Records - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Attendance records retrieved")
            print(f"   Total Records: {data.get('total', 0)}")
            print(f"   Items Returned: {len(data.get('items', []))}")
        else:
            print(f"❌ FAIL - {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")
    
    # Test get leave applications
    url = f"{BASE_URL}/api/v1/supervisor/leave-applications?pending_only=true"
    try:
        response = requests.get(url, headers=headers)
        print(f"\n4b. Get Leave Applications - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Leave applications retrieved")
            print(f"   Pending Leaves: {data.get('total', 0)}")
        else:
            print(f"❌ FAIL - {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")
    
    # Test get students
    url = f"{BASE_URL}/api/v1/supervisor/students?page=1&size=10"
    try:
        response = requests.get(url, headers=headers)
        print(f"\n4c. Get Students - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PASS - Students list retrieved")
            print(f"   Total Students: {data.get('total', 0)}")
        else:
            print(f"❌ FAIL - {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")


def main():
    print("\n" + "="*60)
    print("SUPERVISOR MODULE - FEATURE VERIFICATION TEST")
    print("="*60)
    print("\nTesting all 4 required features from the image:")
    print("1. Supervisor Authentication")
    print("2. Supervisor Dashboard APIs")
    print("3. Supervisor Complaint Handling")
    print("4. Supervisor Attendance Operations")
    
    # Test Feature 1: Authentication
    token = test_feature_1_authentication()
    
    # Test Feature 2: Dashboard
    test_feature_2_dashboard(token)
    
    # Test Feature 3: Complaints
    test_feature_3_complaints(token)
    
    # Test Feature 4: Attendance
    test_feature_4_attendance(token)
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print("All 4 features have been tested.")
    print("Check the results above to verify each feature is working.")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
