#!/usr/bin/env python3
"""
Quick test script to verify all API endpoints are accessible.
Run this after starting the server with ./run.sh
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"

def test_health():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get("http://localhost:8000/health")
    print(f"  Status: {response.status_code}")
    print(f"  Response: {response.json()}")
    return response.status_code == 200

def test_register():
    """Test user registration"""
    print("\nTesting user registration...")
    data = {
        "email": f"test_{datetime.now().timestamp()}@example.com",
        "password": "Test123!@#",
        "full_name": "Test User"
    }
    response = requests.post(f"{BASE_URL}/auth/register", json=data)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"  User created: {result.get('data', {}).get('user', {}).get('email')}")
        return result.get('data', {}).get('access_token')
    else:
        print(f"  Error: {response.text}")
        return None

def test_login():
    """Test user login"""
    print("\nTesting user login...")
    # Use existing user credentials
    data = {
        "email": "test@example.com",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=data)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"  Login successful")
        return result.get('data', {}).get('access_token')
    else:
        print(f"  Error: {response.text}")
        return None

def test_authenticated_endpoints(token):
    """Test endpoints that require authentication"""
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test GET /users/me
    print("\nTesting GET /users/me...")
    response = requests.get(f"{BASE_URL}/users/me", headers=headers)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        user = response.json().get('data', {})
        print(f"  User: {user.get('email')}")
    
    # Test GET /categories
    print("\nTesting GET /categories...")
    response = requests.get(f"{BASE_URL}/categories", headers=headers)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        categories = response.json().get('data', [])
        print(f"  Categories count: {len(categories)}")
    
    # Test GET /transactions
    print("\nTesting GET /transactions...")
    response = requests.get(f"{BASE_URL}/transactions", headers=headers)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        transactions = response.json().get('data', [])
        print(f"  Transactions count: {len(transactions)}")
    
    # Test GET /savings-goals
    print("\nTesting GET /savings-goals...")
    response = requests.get(f"{BASE_URL}/savings-goals", headers=headers)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        goals = response.json().get('data', [])
        print(f"  Saving goals count: {len(goals)}")
    
    # Test GET /wallet/balance
    print("\nTesting GET /wallet/balance...")
    response = requests.get(f"{BASE_URL}/wallet/balance", headers=headers)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        balance = response.json().get('data', {})
        print(f"  Balance: ${balance.get('balance', 0)}")
    
    # Test GET /ai/daily-digest
    print("\nTesting GET /ai/daily-digest...")
    response = requests.get(f"{BASE_URL}/ai/daily-digest", headers=headers)
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        digest = response.json().get('data', {})
        print(f"  Digest: {digest.get('title')}")

def main():
    print("=" * 60)
    print("SpendTrack API Endpoint Tests")
    print("=" * 60)
    
    # Test health check
    if not test_health():
        print("\n❌ Server is not running!")
        return
    
    # Try to login with existing user
    token = test_login()
    
    # If login fails, try to register
    if not token:
        print("\nLogin failed, trying registration...")
        token = test_register()
    
    if token:
        print("\n✅ Authentication successful!")
        test_authenticated_endpoints(token)
    else:
        print("\n❌ Authentication failed!")
    
    print("\n" + "=" * 60)
    print("Tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
