from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import datetime


class CreateTransactionRequest(BaseModel):
    # Allow either a category_id (UUID) or a category name to be provided.
    # For expenses, if a category name is given and not found, the backend will create
    # an expense category for the user.
    category_id: Optional[str] = None
    category: Optional[str] = None
    type: Optional[str] = None
    amount: float = Field(..., gt=0)
    description: Optional[str] = None
    month: int = Field(..., ge=1, le=12)
    year: int = Field(..., ge=2000)

    @model_validator(mode='after')
    def must_have_category(self):
        cid, cname, t = self.category_id, self.category, self.type
        # If transaction type is income, category is optional. Otherwise require category.
        if t == 'income':
            return self
        if not cid and not cname:
            raise ValueError('Either category_id or category (name) must be provided for expenses')
        return self


class UpdateTransactionRequest(BaseModel):
    category_id: Optional[str] = None
    amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = None
    month: Optional[int] = Field(None, ge=1, le=12)
    year: Optional[int] = Field(None, ge=2000)


class TransactionResponse(BaseModel):
    expense_id: str  # Mobile app expects this field name
    category_id: str
    amount: float
    description: Optional[str]
    month: int
    year: int
    type: str # 'income' or 'expense'
    created_at: datetime
    
    class Config:
        from_attributes = True
