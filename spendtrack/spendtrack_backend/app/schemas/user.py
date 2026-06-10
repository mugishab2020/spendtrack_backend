from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    phone_number: Optional[str]
    currency: str
    monthly_income: float
    savings_target_type: str
    savings_target_value: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class UpdateUserRequest(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    currency: Optional[str] = None
    monthly_income: Optional[float] = None
    savings_target_type: Optional[str] = None
    savings_target_value: Optional[float] = None
