#!/usr/bin/env python3
"""Create the refresh_tokens table in the database"""
from app.core.database import engine
from app.models.refresh_token import RefreshToken
from app.core.database import Base

print("Creating refresh_tokens table...")
try:
    # Create only the refresh_tokens table
    RefreshToken.__table__.create(engine, checkfirst=True)
    print("✅ refresh_tokens table created successfully!")
except Exception as e:
    print(f"❌ Error creating table: {e}")
