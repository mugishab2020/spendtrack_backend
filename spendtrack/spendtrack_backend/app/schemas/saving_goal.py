from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CreateSavingGoalRequest(BaseModel):
    target_amount: float = Field(..., gt=0)
    month: Optional[int] = Field(None, ge=1, le=12)
    year: Optional[int] = Field(None, ge=2000)
    description: Optional[str] = None


class UpdateSavingGoalRequest(BaseModel):
    target_amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = None


class SavingGoalResponse(BaseModel):
    id: str
    user_id: str
    month: int
    year: int
    target_amount: float
    current_saved: float
    description: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
