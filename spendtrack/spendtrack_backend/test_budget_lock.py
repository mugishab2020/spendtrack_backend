"""
Test script to verify budget lock feature implementation
Run this after starting the backend server to test the functionality
"""

import requests
import json

BASE_URL = "http://192.168.1.69:8000/api/v1"

def test_budget_lock_feature(token: str):
    """Test the budget lock feature end-to-end"""
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print("🧪 Testing Budget Lock Feature\n")
    print("=" * 60)
    
    # Step 1: Get categories
    print("\n1️⃣  Getting current categories...")
    response = requests.get(f"{BASE_URL}/categories", headers=headers)
    if response.status_code == 200:
        categories = response.json()["data"]
        print(f"✅ Found {len(categories)} categories")
        
        if categories:
            test_category = categories[0]
            print(f"   Using category: {test_category['name']}")
            category_id = test_category['id']
        else:
            print("❌ No categories found. Create a category first.")
            return
    else:
        print(f"❌ Failed to get categories: {response.status_code}")
        return
    
    # Step 2: Manually update category budget (should lock it)
    print(f"\n2️⃣  Manually updating budget for '{test_category['name']}'...")
    update_data = {
        "cap_amount": 50000.0
    }
    response = requests.put(
        f"{BASE_URL}/categories/{category_id}",
        headers=headers,
        json=update_data
    )
    if response.status_code == 200:
        print("✅ Budget updated successfully (should be locked now)")
        print(f"   New budget: {response.json()['data']['cap_amount']} RWF")
    else:
        print(f"❌ Failed to update budget: {response.status_code}")
        print(f"   Error: {response.json()}")
        return
    
    # Step 3: Get distribution preview (locked category should be excluded)
    print("\n3️⃣  Getting distribution preview...")
    response = requests.get(f"{BASE_URL}/ai/distribute-funds/preview", headers=headers)
    if response.status_code == 200:
        preview = response.json()["data"]
        print("✅ Preview generated successfully")
        print(f"   Total balance: {preview['balance']} RWF")
        print(f"   Categories in preview: {len(preview['categories'])}")
        
        # Check if our locked category appears with is_locked=True
        locked_found = False
        for cat in preview['categories']:
            if cat['id'] == category_id:
                if cat.get('is_locked', False):
                    print(f"   ✅ Category '{cat['name']}' is marked as LOCKED")
                    locked_found = True
                else:
                    print(f"   ⚠️  Category '{cat['name']}' should be locked but isn't")
                break
        
        if not locked_found:
            print(f"   ⚠️  Locked category not found in preview")
    else:
        print(f"❌ Failed to get preview: {response.status_code}")
        print(f"   Error: {response.json()}")
    
    # Step 4: Apply distribution
    print("\n4️⃣  Applying distribution...")
    response = requests.post(f"{BASE_URL}/ai/distribute-funds/apply", headers=headers)
    if response.status_code == 200:
        result = response.json()["data"]
        print("✅ Distribution applied successfully")
        
        # Check if locked category budget was preserved
        for cat in result['categories']:
            if cat['id'] == category_id:
                if cat['budget'] == 50000.0:
                    print(f"   ✅ Locked budget PRESERVED: {cat['budget']} RWF")
                else:
                    print(f"   ❌ Locked budget CHANGED: {cat['budget']} RWF (should be 50000)")
                break
    else:
        print(f"❌ Failed to apply distribution: {response.status_code}")
        print(f"   Error: {response.json()}")
    
    print("\n" + "=" * 60)
    print("✅ Budget Lock Feature Test Complete\n")


if __name__ == "__main__":
    print("Budget Lock Feature Test")
    print("=" * 60)
    print("\nThis test will:")
    print("1. Get your categories")
    print("2. Manually update a category budget (locks it)")
    print("3. Generate distribution preview (should show locked)")
    print("4. Apply distribution (should preserve locked budget)")
    print("\n" + "=" * 60)
    
    token = input("\nEnter your auth token: ").strip()
    
    if not token:
        print("❌ Token is required")
    else:
        test_budget_lock_feature(token)
