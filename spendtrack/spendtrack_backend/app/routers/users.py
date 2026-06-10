from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.schemas.user import UserResponse, UpdateUserRequest

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current authenticated user information."""
    
    user_data = {
        "id": str(current_user.id),
        "email": current_user.email,
        "full_name": current_user.full_name,
        "phone_number": current_user.phone_number,
        "currency": current_user.currency,
        "monthly_income": current_user.monthly_income,
        "savings_target_type": current_user.savings_target_type,
        "savings_target_value": current_user.savings_target_value,
        "created_at": current_user.created_at
    }
    
    return success_response(user_data)


@router.put("/me")
async def update_current_user(
    data: UpdateUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user profile."""
    
    # Update fields if provided
    if data.full_name is not None:
        current_user.full_name = data.full_name
    if data.phone_number is not None:
        current_user.phone_number = data.phone_number
    if data.currency is not None:
        current_user.currency = data.currency
    if data.monthly_income is not None:
        current_user.monthly_income = data.monthly_income
    if data.savings_target_type is not None:
        current_user.savings_target_type = data.savings_target_type
    if data.savings_target_value is not None:
        current_user.savings_target_value = data.savings_target_value
    
    db.commit()
    db.refresh(current_user)
    
    user_data = {
        "id": str(current_user.id),
        "email": current_user.email,
        "full_name": current_user.full_name,
        "phone_number": current_user.phone_number,
        "currency": current_user.currency,
        "monthly_income": current_user.monthly_income,
        "savings_target_type": current_user.savings_target_type,
        "savings_target_value": current_user.savings_target_value,
        "created_at": current_user.created_at
    }
    
    return success_response(user_data)
