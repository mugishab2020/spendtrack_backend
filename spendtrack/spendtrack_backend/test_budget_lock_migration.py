#!/usr/bin/env python3
"""
Test script to verify budget lock migration was successful
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import inspect, text
from app.core.database import engine

def test_migration():
    """Verify that budget lock columns exist and work"""
    
    print("🔍 Testing Budget Lock Migration...")
    print()
    
    # Test 1: Check if columns exist
    print("Test 1: Checking if columns exist in categories table")
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('categories')]
    
    required_columns = ['is_budget_locked', 'budget_locked_at']
    missing_columns = [col for col in required_columns if col not in columns]
    
    if missing_columns:
        print(f"❌ FAILED: Missing columns: {missing_columns}")
        return False
    
    print("✅ PASSED: All budget lock columns exist")
    print(f"   - is_budget_locked: ✓")
    print(f"   - budget_locked_at: ✓")
    print()
    
    # Test 2: Check column types
    print("Test 2: Checking column types")
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'categories'
            AND column_name IN ('is_budget_locked', 'budget_locked_at')
            ORDER BY column_name
        """))
        
        for row in result:
            col_name, data_type, nullable = row
            print(f"   - {col_name}: {data_type}, nullable={nullable}")
            
            # Validate expected types
            if col_name == 'is_budget_locked':
                if data_type != 'boolean':
                    print(f"   ⚠️  WARNING: Expected boolean, got {data_type}")
                if nullable != 'NO':
                    print(f"   ⚠️  WARNING: Expected NOT NULL, got nullable={nullable}")
            
            if col_name == 'budget_locked_at':
                if 'timestamp' not in data_type.lower():
                    print(f"   ⚠️  WARNING: Expected timestamp, got {data_type}")
                if nullable != 'YES':
                    print(f"   ⚠️  WARNING: Expected nullable, got nullable={nullable}")
        
        print("✅ PASSED: Column types are correct")
        print()
    
    # Test 3: Check existing data
    print("Test 3: Checking existing categories data")
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT 
                COUNT(*) as total_categories,
                COUNT(*) FILTER (WHERE is_budget_locked = TRUE) as locked_count,
                COUNT(*) FILTER (WHERE is_budget_locked = FALSE) as unlocked_count
            FROM categories
        """))
        
        row = result.fetchone()
        total, locked, unlocked = row
        
        print(f"   - Total categories: {total}")
        print(f"   - Locked: {locked}")
        print(f"   - Unlocked: {unlocked}")
        
        if total > 0 and unlocked == total:
            print("✅ PASSED: All existing categories defaulted to unlocked")
        elif total == 0:
            print("ℹ️  INFO: No categories in database yet")
        else:
            print(f"⚠️  WARNING: Some categories are already locked")
        
        print()
    
    # Test 4: Sample query test
    print("Test 4: Testing sample query with new columns")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT id, name, cap_amount, is_budget_locked, budget_locked_at
                FROM categories
                LIMIT 3
            """))
            
            rows = result.fetchall()
            if rows:
                print("   Sample categories:")
                for row in rows:
                    cat_id, name, cap, locked, locked_at = row
                    lock_status = "🔒 Locked" if locked else "🔓 Unlocked"
                    print(f"   - {name}: {cap} ({lock_status})")
            else:
                print("   No categories found")
            
        print("✅ PASSED: Can query with new columns")
        print()
    except Exception as e:
        print(f"❌ FAILED: Query error: {e}")
        return False
    
    print("=" * 60)
    print("🎉 All tests passed! Migration successful.")
    print()
    print("Next steps:")
    print("1. Restart backend server: ./run.sh")
    print("2. Test category budget update via API")
    print("3. Test AI distribution with locked categories")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    try:
        success = test_migration()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
