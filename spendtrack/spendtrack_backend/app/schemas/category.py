from pydantic import BaseModel, Field
from typing import Optional


class CreateCategoryRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    icon: str = Field(..., min_length=1, max_length=100)
    type: str = Field(default="expense", pattern="^(income|expense)$")
    cap_amount: Optional[float] = Field(None, gt=0)


class UpdateCategoryRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    icon: Optional[str] = Field(None, min_length=1, max_length=100)
    type: Optional[str] = Field(None, pattern="^(income|expense)$")
    cap_amount: Optional[float] = Field(None, gt=0)


class CategoryResponse(BaseModel):
    id: str
    name: str
    icon: str
    type: Optional[str]
    cap_amount: Optional[float]
    user_id: str
    
    class Config:
        from_attributes = True
