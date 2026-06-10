"""
Initialize the database by creating all tables.
Run this script before starting the server for the first time.
"""
from app.core.database import engine, Base
from app.models import (
    User, Transaction, Category, Expense, Income, 
    SavingGoal, AIInsight, Alert, RefreshToken
)

def init_db():
    """Create all database tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")

if __name__ == "__main__":
    init_db()
