from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.models.transaction import Transaction
from app.models.income import Income
from app.models.category import Category
from app.schemas.wallet import WalletBalanceResponse, AddIncomeRequest

router = APIRouter(prefix="/wallet", tags=["wallet"])


@router.get("/balance")
async def get_wallet_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get wallet balance summary."""
    
    # Calculate total income
    total_income = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == "income"
    ).scalar() or 0.0
    
    # Calculate total expenses
    total_expenses = db.query(func.sum(Transaction.amount)).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == "expense"
    ).scalar() or 0.0
    
    # Calculate balance
    balance = total_income - total_expenses
    
    result = {
        "income": total_income,
        "expenses": total_expenses,
        "balance": balance
    }
    
    return success_response(result)


@router.post("/income")
async def add_income(
    data: AddIncomeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add income transaction."""
    
    # Validate category if provided
    category = None
    if data.category:
        category = db.query(Category).filter(
            Category.id == data.category,
            Category.user_id == current_user.id
        ).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
    
    # Parse date
    try:
        transaction_date = datetime.fromisoformat(data.date.replace('Z', '+00:00'))
    except:
        transaction_date = datetime.utcnow()
    
    # Create transaction
    transaction = Transaction(
        user_id=current_user.id,
        category_id=(data.category if data.category else None),
        amount=data.amount,
        description=data.title,
        month=transaction_date.month,
        year=transaction_date.year,
        type="income",
        source="manual",
        status="completed",
        created_at=transaction_date
    )
    
    db.add(transaction)
    
    # Also create in incomes table
    income = Income(
        id=transaction.id,
        user_id=current_user.id,
        amount=data.amount,
        source=data.title,
        description=data.title,
        month=transaction_date.month,
        year=transaction_date.year,
        created_at=transaction_date
    )
    
    db.add(income)
    db.commit()
    db.refresh(transaction)
    
    result = {
        "id": str(transaction.id),
        "title": data.title,
        "amount": transaction.amount,
        "type": "income",
        "category": (str(transaction.category_id) if transaction.category_id else None),
        "date": transaction.created_at.isoformat(),
        "createdAt": transaction.created_at.isoformat()
    }
    
    return success_response(result)
