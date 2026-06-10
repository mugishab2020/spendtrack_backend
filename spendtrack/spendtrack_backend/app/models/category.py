from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.core.database import Base


class Category(Base):
    __tablename__ = "categories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Category data
    name = Column(String(255), nullable=False)
    icon = Column(String(100), default="circle", nullable=True)
    type = Column(String(20), nullable=True)  # "income" or "expense"
    cap_amount = Column(Float, nullable=True)  # Budget cap for this category
    is_budget_locked = Column(Boolean, default=False, nullable=False)  # True if user manually set budget
    budget_locked_at = Column(DateTime, nullable=True)  # When budget was locked
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="categories")
    expenses = relationship("Expense", back_populates="category")
