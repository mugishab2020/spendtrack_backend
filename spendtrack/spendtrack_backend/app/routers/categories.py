from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.models.category import Category
from app.models.expense import Expense
from app.schemas.category import CreateCategoryRequest, UpdateCategoryRequest

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("")
async def get_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all categories for current user."""
    
    categories = db.query(Category).filter(Category.user_id == current_user.id).all()
    
    result = []
    for cat in categories:
        result.append({
            "id": str(cat.id),
            "name": cat.name,
            "icon": cat.icon,
            "type": cat.type,
            "cap_amount": float(cat.cap_amount) if cat.cap_amount is not None else None,
            "is_locked": cat.is_budget_locked if hasattr(cat, 'is_budget_locked') else False
        })
    
    return success_response(result)


@router.post("")
async def create_category(
    data: CreateCategoryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new category."""
    
    # Check if category name already exists for this user
    existing = db.query(Category).filter(
        Category.user_id == current_user.id,
        Category.name == data.name
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category with this name already exists"
        )
    
    # Create category
    category = Category(
        user_id=current_user.id,
        name=data.name,
        icon=data.icon,
        type=data.type,
        cap_amount=data.cap_amount
    )
    
    db.add(category)
    db.commit()
    db.refresh(category)
    
    result = {
        "id": str(category.id),
        "name": category.name,
        "icon": category.icon,
        "type": category.type,
        "cap_amount": float(category.cap_amount) if category.cap_amount is not None else None,
        "is_locked": category.is_budget_locked if hasattr(category, 'is_budget_locked') else False
    }
    
    return success_response(result)


@router.put("/{category_id}")
async def update_category(
    category_id: str,
    data: UpdateCategoryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update existing category."""
    
    # Find category
    category = db.query(Category).filter(
        Category.id == category_id,
        Category.user_id == current_user.id
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Check name uniqueness if updating name
    if data.name and data.name != category.name:
        existing = db.query(Category).filter(
            Category.user_id == current_user.id,
            Category.name == data.name
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category with this name already exists"
            )
    
    # Update fields
    if data.name is not None:
        category.name = data.name
    if data.icon is not None:
        category.icon = data.icon
    if data.type is not None:
        category.type = data.type
    if data.cap_amount is not None:
        category.cap_amount = data.cap_amount
        # Lock budget when manually updated
        category.is_budget_locked = True
        category.budget_locked_at = datetime.utcnow()
    
    db.commit()
    db.refresh(category)
    
    result = {
        "id": str(category.id),
        "name": category.name,
        "icon": category.icon,
        "type": category.type,
        "cap_amount": float(category.cap_amount) if category.cap_amount is not None else None,
        "is_locked": category.is_budget_locked if hasattr(category, 'is_budget_locked') else False
    }
    
    return success_response(result)


@router.delete("/{category_id}")
async def delete_category(
    category_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete category."""
    
    category = db.query(Category).filter(
        Category.id == category_id,
        Category.user_id == current_user.id
    ).first()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Check if category has expenses
    has_expenses = db.query(Expense).filter(Expense.category_id == category_id).first()
    if has_expenses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete category with existing transactions"
        )
    
    db.delete(category)
    db.commit()
    
    return success_response({"message": "Category deleted successfully"})
