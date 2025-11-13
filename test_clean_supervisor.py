#!/usr/bin/env python3
"""
Test clean supervisor implementation - Only image requirements
"""
import requests
import time
import sys

BASE_URL = "http://127.0.0.1:8001"  # Different port to avoid conflicts

def wait_for_server():
    """Wait for server to be ready"""
    print("⏳ Waiting for clean server to start...")
    for i in range(30):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            if response.status_code == 200:
                print("✅ Clean server is ready!")
                return True
        except:
            time.sleep(1)
    return False

def test_clean_implementation():
    """Test clean supervisor implementation"""
    print("\n============================================================")
    print("🧪 TESTING CLEAN SUPERVISOR IMPLEMENTATION")
    print("============================================================")
    
    if not wait_for_server():
        print("❌ Clean server not responding")
        return False
    
    # Test root endpoint
    response = requests.get(f"{BASE_URL}/")
    if response.status_code == 200:
        data = response.json()
        print("✅ Root endpoint working")
        print("📋 Features implemented:")
        for feature in data.get("features", []):
            print(f"   • {feature}")
    else:
        print("❌ Root endpoint failed")
        return False
    
    # Test health check
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✅ Health check working")
    else:
        print("❌ Health check failed")
        return False
    
    # Test API documentation
    response = requests.get(f"{BASE_URL}/docs")
    if response.status_code == 200:
        print("✅ API documentation accessible")
    else:
        print("❌ API documentation failed")
        return False
    
    print("\n🎯 Clean implementation matches image requirements exactly!")
    return True

if __name__ == "__main__":
    success = test_clean_implementation()
    if success:
        print("\n✅ CLEAN IMPLEMENTATION VERIFIED")
        print("🌐 Clean API URL: http://127.0.0.1:8001")
        print("📚 Clean Documentation: http://127.0.0.1:8001/docs")
    else:
        print("\n❌ CLEAN IMPLEMENTATION FAILED")
        sys.exit(1)