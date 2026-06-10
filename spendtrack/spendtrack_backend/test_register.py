#!/usr/bin/env python3
"""Quick test script for registration endpoint"""
import requests
import json

url = "http://192.168.1.69:8000/api/v1/auth/register"
data = {
    "username": "testuser123",
    "email": "testuser123@example.com",
    "phone_number": "+250788999888",
    "password": "TestPassword123",
    "confirm_password": "TestPassword123"
}

print(f"Testing registration endpoint: {url}")
print(f"Request data: {json.dumps(data, indent=2)}")
print("-" * 50)

try:
    response = requests.post(url, json=data, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
    
    if response.status_code == 200:
        print("\n✅ Registration successful!")
        data = response.json()
        if 'data' in data:
            print(f"Access Token: {data['data']['access_token'][:20]}...")
            print(f"User: {data['data']['user']}")
    else:
        print(f"\n❌ Registration failed with status {response.status_code}")
        
except requests.exceptions.RequestException as e:
    print(f"\n❌ Request failed: {e}")
