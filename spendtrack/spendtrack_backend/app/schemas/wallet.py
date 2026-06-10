from pydantic import BaseModel, Field
from typing import Optional


class WalletBalanceResponse(BaseModel):
    income: float
    expenses: float
    balance: float


class AddIncomeRequest(BaseModel):
    title: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    category: Optional[str] = None  # optional category_id
    date: Optional[str] = None  # ISO date string, optional
