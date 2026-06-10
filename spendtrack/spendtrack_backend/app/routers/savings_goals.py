from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.models.saving_goal import SavingGoal
from app.models.transaction import Transaction
from app.schemas.saving_goal import CreateSavingGoalRequest, UpdateSavingGoalRequest

router = APIRouter(prefix="/savings-goals", tags=["savings-goals"])


def calculate_current_saved(user_id: str, month: int, year: int, db: Session) -> float:
    """Calculate current saved amount for a specific month/year."""
    
    # Get income for the month
    income = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "income",
        Transaction.month == month,
        Transaction.year == year
    ).scalar() or 0.0
    
    # Get expenses for the month
    expenses = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == user_id,
        Transaction.type == "expense",
        Transaction.month == month,
        Transaction.year == year
    ).scalar() or 0.0
    
    return max(0, income - expenses)


@router.get("")
async def get_saving_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all saving goals for current user."""
    
    goals = db.query(SavingGoal).filter(SavingGoal.user_id == current_user.id).all()
    
    # If no goals exist, return the user's default savings target
    if not goals:
        now = datetime.utcnow()
        current_saved = calculate_current_saved(str(current_user.id), now.month, now.year, db)
        
        # Calculate target based on user's settings
        target_amount = 0.0
        if current_user.savings_target_type == "percentage" and current_user.monthly_income:
            target_amount = (current_user.monthly_income * current_user.savings_target_value) / 100
        elif current_user.savings_target_type == "fixed":
            target_amount = current_user.savings_target_value or 0.0
        
        result = [{
            "id": "goal",
            "user_id": str(current_user.id),
            "month": now.month,
            "year": now.year,
            "target_amount": target_amount,
            "current_saved": current_saved,
            "description": None,
            "created_at": now.isoformat(),
            "updated_at": now.isoformat()
        }]
        return success_response(result)
    
    # Return existing goals with calculated current_saved
    result = []
    for goal in goals:
        # Use target_amount if available, otherwise calculate from percentage
        target = goal.target_amount
        if target is None and goal.target_percentage and current_user.monthly_income:
            target = (current_user.monthly_income * goal.target_percentage) / 100
        
        result.append({
            "id": str(goal.id),
            "user_id": str(goal.user_id),
            "target_amount": target or 0.0,
            "target_percentage": goal.target_percentage,
            "created_at": goal.created_at.isoformat(),
            "updated_at": goal.updated_at.isoformat()
        })
    
    return success_response(result)


@router.post("")
async def create_saving_goal(
    data: CreateSavingGoalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new saving goal."""
    
    # Use current month/year if not provided
    now = datetime.utcnow()
    month = data.month if data.month else now.month
    year = data.year if data.year else now.year
    
    # Create goal
    goal = SavingGoal(
        user_id=current_user.id,
        target_amount=data.target_amount
    )
    
    db.add(goal)
    db.commit()
    db.refresh(goal)
    
    result = {
        "id": str(goal.id),
        "user_id": str(goal.user_id),
        "target_amount": goal.target_amount,
        "target_percentage": goal.target_percentage,
        "created_at": goal.created_at.isoformat(),
        "updated_at": goal.updated_at.isoformat()
    }
    
    return success_response(result)


@router.put("/{goal_id}")
async def update_saving_goal(
    goal_id: str,
    data: UpdateSavingGoalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update existing saving goal."""
    
    goal = db.query(SavingGoal).filter(
        SavingGoal.id == goal_id,
        SavingGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saving goal not found"
        )
    
    # Update fields
    if data.target_amount is not None:
        goal.target_amount = data.target_amount
    
    goal.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(goal)
    
    result = {
        "id": str(goal.id),
        "user_id": str(goal.user_id),
        "target_amount": goal.target_amount,
        "target_percentage": goal.target_percentage,
        "created_at": goal.created_at.isoformat(),
        "updated_at": goal.updated_at.isoformat()
    }
    
    return success_response(result)


@router.delete("/{goal_id}")
async def delete_saving_goal(
    goal_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete saving goal."""
    
    goal = db.query(SavingGoal).filter(
        SavingGoal.id == goal_id,
        SavingGoal.user_id == current_user.id
    ).first()
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saving goal not found"
        )
    
    db.delete(goal)
    db.commit()
    
    return success_response({"message": "Saving goal deleted successfully"})
