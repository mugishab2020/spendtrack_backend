from sqlalchemy import Column, String, Float, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.core.database import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=True, index=True)  # Added username
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=True)  # Nullable for social login
    phone_number = Column(String(20), nullable=True)
    address = Column(String(500), nullable=True)
    currency = Column(String(3), default="RWF", nullable=False)
    monthly_income = Column(Float, nullable=True)
    savings_target_type = Column(String(50), nullable=True)
    savings_target_value = Column(Float, nullable=True)
    
    # Social login fields
    google_id = Column(String(255), nullable=True, unique=True, index=True)
    apple_id = Column(String(255), nullable=True, unique=True, index=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    categories = relationship("Category", back_populates="user")
    expenses = relationship("Expense", back_populates="user")
    incomes = relationship("Income", back_populates="user")
    saving_goals = relationship("SavingGoal", back_populates="user")
    ai_insights = relationship("AIInsight", back_populates="user")
    alerts = relationship("Alert", back_populates="user")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
