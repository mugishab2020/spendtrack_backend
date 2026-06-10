"""
Migration: Add budget lock fields to categories table
Run this to add is_budget_locked and budget_locked_at columns
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from app.core.database import engine

def upgrade():
    """Add budget lock fields"""
    with engine.connect() as conn:
        # Add is_budget_locked column (default False)
        conn.execute(text("""
            ALTER TABLE categories 
            ADD COLUMN IF NOT EXISTS is_budget_locked BOOLEAN DEFAULT FALSE NOT NULL
        """))
        
        # Add budget_locked_at column (nullable timestamp)
        conn.execute(text("""
            ALTER TABLE categories 
            ADD COLUMN IF NOT EXISTS budget_locked_at TIMESTAMP
        """))
        
        conn.commit()
        print("✅ Migration complete: Added budget lock fields to categories table")

def downgrade():
    """Remove budget lock fields"""
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE categories DROP COLUMN IF EXISTS is_budget_locked"))
        conn.execute(text("ALTER TABLE categories DROP COLUMN IF EXISTS budget_locked_at"))
        conn.commit()
        print("✅ Rollback complete: Removed budget lock fields from categories table")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "downgrade":
        downgrade()
    else:
        upgrade()
