#!/usr/bin/env python3
"""Quick test script for login endpoint"""
import requests
import json

url = "http://192.168.1.69:8000/api/v1/auth/login"
data = {
    "email": "user@example.com",
    "password": "StrongPassword123"
}

print(f"Testing login endpoint: {url}")
print(f"Request data: {json.dumps(data, indent=2)}")
print("-" * 50)

try:
    response = requests.post(url, json=data, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body: {response.text}")
    
    if response.status_code == 200:
        print("\n✅ Login successful!")
        data = response.json()
        if 'data' in data:
            print(f"Access Token: {data['data']['access_token'][:20]}...")
            print(f"User: {data['data']['user']}")
    else:
        print(f"\n❌ Login failed with status {response.status_code}")
        
except requests.exceptions.RequestException as e:
    print(f"\n❌ Request failed: {e}")
