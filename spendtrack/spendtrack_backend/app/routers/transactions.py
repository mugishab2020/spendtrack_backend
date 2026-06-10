from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.models.transaction import Transaction
from app.models.expense import Expense
from app.models.category import Category
from app.schemas.transaction import CreateTransactionRequest, UpdateTransactionRequest

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("")
async def get_transactions(
    type: Optional[str] = Query(None, description="Filter by type: income or expense"),
    category: Optional[str] = Query(None, description="Filter by category_id"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Filter by month (1-12)"),
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter by year"),
    start: Optional[str] = Query(None, description="Start date (ISO format)"),
    end: Optional[str] = Query(None, description="End date (ISO format)"),
    limit: int = Query(50, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get filtered and paginated transactions for current user."""

    # Start with base query
    query = db.query(Transaction).filter(Transaction.user_id == current_user.id)

    # Apply type filter
    if type:
        query = query.filter(Transaction.type == type)

    # Apply category filter
    if category:
        query = query.filter(Transaction.category_id == category)

    # Apply month/year filters
    if month is not None:
        query = query.filter(Transaction.month == month)

    if year is not None:
        query = query.filter(Transaction.year == year)

    # Apply date range filters
    if start:
        start_date = datetime.fromisoformat(start.replace('Z', '+00:00'))
        query = query.filter(Transaction.created_at >= start_date)

    if end:
        end_date = datetime.fromisoformat(end.replace('Z', '+00:00'))
        query = query.filter(Transaction.created_at <= end_date)

    # Order by created_at descending
    query = query.order_by(Transaction.created_at.desc())

    # Apply pagination
    transactions = query.limit(limit).offset(offset).all()

    # Format response - mobile app expects expense_id field and items array
    items = []
    for txn in transactions:
        items.append({
            "expense_id": str(txn.id),
            "id": str(txn.id),
            "category_id": str(txn.category_id) if txn.category_id else None,
            "amount": txn.amount,
            "type": txn.type,
            "category": txn.category,
            "description": txn.description,
            "month": txn.month,
            "year": txn.year,
            "created_at": txn.created_at.isoformat()
        })

    return success_response({"items": items})


@router.get("/{transaction_id}")
async def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get single transaction by ID."""

    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    result = {
        "expense_id": str(transaction.id),
        "id": str(transaction.id),
        "category_id": str(transaction.category_id) if transaction.category_id else None,
        "amount": transaction.amount,
        "type": transaction.type,
        "category": transaction.category,
        "description": transaction.description,
        "month": transaction.month,
        "year": transaction.year,
        "created_at": transaction.created_at.isoformat()
    }

    return success_response(result)


@router.post("")
async def create_transaction(
    data: CreateTransactionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new transaction."""

    # Resolve category if provided. For incomes the client may omit category.
    category = None
    category_label = None
    transaction_type = None

    if data.category_id:
        category = db.query(Category).filter(
            Category.id == data.category_id,
            Category.user_id == current_user.id
        ).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
        transaction_type = category.type if category.type else "expense"
    elif data.category:
        # If the client explicitly intends this to be an income, do not
        # lookup or auto-create an expense category. Treat the provided
        # string as a legacy category/label stored on the transaction.
        if data.type == 'income':
            transaction_type = 'income'
            category_label = data.category
        else:
            # find by name (expense)
            category = db.query(Category).filter(
                Category.name == data.category,
                Category.user_id == current_user.id
            ).first()
            if not category:
                # Auto-create an expense category for the user when a name is provided.
                new_cat = Category(
                    user_id=current_user.id,
                    name=(data.category or "Uncategorized"),
                    type="expense"
                )
                db.add(new_cat)
                db.flush()
                category = new_cat
            transaction_type = category.type if category.type else "expense"
    else:
        # No category provided. If client sent explicit type use it, otherwise reject.
        if data.type == 'income':
            transaction_type = 'income'
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either category/category_id is required for expenses or set type='income' to create income without category"
            )

    # If resolved via category ensure types are consistent
    if category and transaction_type != 'income' and transaction_type != 'expense':
        transaction_type = 'expense'

    # If this is an expense and the resolved category (if any) is not an expense, reject
    if transaction_type == 'expense' and category and (category.type and category.type != 'expense'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category is not an expense category"
        )

    # Create transaction. If the client provided a label for an income,
    # keep it in the legacy `category` string column but do not set
    # `category_id` (we only set category_id for real Category rows).
    transaction = Transaction(
        user_id=current_user.id,
        category_id=(str(category.id) if category is not None else None),
        category=(category_label if category_label is not None else (category.name if category is not None else None)),
        amount=data.amount,
        description=data.description,
        month=data.month,
        year=data.year,
        type=transaction_type,
        source="manual",
        status="completed"
    )

    db.add(transaction)

    # Also create in expenses table if it's an expense
    if transaction_type == "expense":
        expense = Expense(
            id=transaction.id,
            user_id=current_user.id,
            category_id=(str(category.id) if category is not None else None),
            amount=data.amount,
            description=data.description,
            month=data.month,
            year=data.year
        )
        db.add(expense)

    db.commit()
    db.refresh(transaction)

    result = {
        "expense_id": str(transaction.id),
        "id": str(transaction.id),
        "category_id": str(transaction.category_id) if transaction.category_id else None,
        "amount": transaction.amount,
        "type": transaction.type,
        "category": transaction.category,
        "description": transaction.description,
        "month": transaction.month,
        "year": transaction.year,
        "created_at": transaction.created_at.isoformat()
    }

    return success_response(result)


@router.put("/{transaction_id}")
async def update_transaction(
    transaction_id: str,
    data: UpdateTransactionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update existing transaction."""

    # Find transaction
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    # Update fields if provided
    if data.category_id is not None:
        # Validate category
        category = db.query(Category).filter(
            Category.id == data.category_id,
            Category.user_id == current_user.id
        ).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
        transaction.category_id = data.category_id

    if data.amount is not None:
        transaction.amount = data.amount
    if data.description is not None:
        transaction.description = data.description
    if data.month is not None:
        transaction.month = data.month
    if data.year is not None:
        transaction.year = data.year

    transaction.updated_at = datetime.utcnow()

    # Also update in expenses table if exists
    expense = db.query(Expense).filter(Expense.id == transaction_id).first()
    if expense:
        if data.category_id is not None:
            expense.category_id = data.category_id
        if data.amount is not None:
            expense.amount = data.amount
        if data.description is not None:
            expense.description = data.description
        if data.month is not None:
            expense.month = data.month
        if data.year is not None:
            expense.year = data.year
        expense.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(transaction)

    result = {
        "expense_id": str(transaction.id),
        "id": str(transaction.id),
        "category_id": str(transaction.category_id) if transaction.category_id else None,
        "amount": transaction.amount,
        "type": transaction.type,
        "category": transaction.category,
        "description": transaction.description,
        "month": transaction.month,
        "year": transaction.year,
        "created_at": transaction.created_at.isoformat()
    }

    return success_response(result)


@router.delete("/{transaction_id}")
async def delete_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete transaction."""

    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    # Delete from expenses table if exists
    expense = db.query(Expense).filter(Expense.id == transaction_id).first()
    if expense:
        db.delete(expense)

    db.delete(transaction)
    db.commit()

    return success_response({"message": "Transaction deleted successfully"})
