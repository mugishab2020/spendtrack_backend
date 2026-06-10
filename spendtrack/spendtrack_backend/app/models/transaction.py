from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Foreign keys
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    
    # Transaction data
    amount = Column(Float, nullable=False)
    type = Column(String(10), nullable=False)  # "income" or "expense"
    category = Column(String(255), nullable=True)  # Legacy category name
    source = Column(String(50), default="manual", nullable=False)  # "manual", "flutterwave", etc.
    tx_ref = Column(String(255), nullable=True)  # Transaction reference for payments
    flw_transaction_id = Column(String(255), nullable=True)  # Flutterwave transaction ID
    status = Column(String(20), default="completed", nullable=False)  # "completed", "pending", "failed"
    description = Column(String, nullable=True)
    month = Column(Integer, nullable=False)  # 1-12
    year = Column(Integer, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    category_rel = relationship("Category", foreign_keys=[category_id])
    
    # Constraints
    __table_args__ = (
        CheckConstraint("type IN ('income', 'expense')", name="transactions_type_check"),
    )
