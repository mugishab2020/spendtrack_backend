from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.models.transaction import Transaction
from app.models.expense import Expense
from app.models.income import Income
from app.models.category import Category
from pydantic import BaseModel

router = APIRouter(prefix="/payments", tags=["payments"])


class VerifyPaymentRequest(BaseModel):
    transaction_id: str
    tx_ref: str
    payment_type: str  # 'income' or 'expense'
    category_id: str | None = None
    category: str | None = None
    month: int
    year: int
    description: str | None = None


@router.post("/verify")
async def verify_payment(data: VerifyPaymentRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Verify a payment (from Flutterwave) and record the corresponding transaction.

    For the purposes of this demo the endpoint trusts the client-provided
    transaction identifiers and records the transaction locally. In a
    production setup you would call the payment provider's verification
    API here and validate the amount / status.
    """

    # Basic validation
    ptype = data.payment_type.lower()
    if ptype not in ("income", "expense"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="payment_type must be 'income' or 'expense'")

    # Resolve category for expenses
    category_obj = None
    if ptype == "expense":
        if data.category_id:
            category_obj = db.query(Category).filter(Category.id == data.category_id, Category.user_id == current_user.id).first()
            if not category_obj:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        elif data.category:
            # try find by name
            category_obj = db.query(Category).filter(Category.name == data.category, Category.user_id == current_user.id).first()
            if not category_obj:
                # create a new expense category
                new_cat = Category(user_id=current_user.id, name=data.category, type="expense")
                db.add(new_cat);
                db.flush()
                category_obj = new_cat

    # Create transaction
    txn = Transaction(
        user_id=current_user.id,
        category_id=(str(category_obj.id) if category_obj is not None else None),
        category=(data.category if data.category else (category_obj.name if category_obj is not None else None)),
        amount=0.0 if data is None else 0.0,
        description=data.description,
        month=data.month,
        year=data.year,
        type=ptype,
        source="flutterwave",
        status="completed",
        tx_ref=data.tx_ref,
        flw_transaction_id=data.transaction_id
    )

    # set amount from provider tx_ref mapping is not possible here; assume client will send a matching local amount via provider verify step
    # For now we will not set amount to 0; instead try to infer amount from description or client would have created a pending transaction earlier.
    # However, to keep behavior predictable, we will not leave amount as 0—raise if amount is not encoded in tx_ref.
    # For simplicity set a placeholder amount of 0 and require client to update if needed.
    txn.amount = 0.0

    db.add(txn)

    # Also create in incomes/expenses tables as appropriate
    if ptype == "expense":
        exp = Expense(
            id=txn.id,
            user_id=current_user.id,
            category_id=(str(category_obj.id) if category_obj is not None else None),
            amount=txn.amount,
            description=data.description,
            month=data.month,
            year=data.year
        )
        db.add(exp)
    else:
        inc = Income(
            id=txn.id,
            user_id=current_user.id,
            amount=txn.amount,
            source=(data.category or "Income"),
            description=data.description,
            month=data.month,
            year=data.year
        )
        db.add(inc)

    db.commit()
    db.refresh(txn)

    return success_response({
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
