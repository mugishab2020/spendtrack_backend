from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import Optional

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.models.user import User
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.expense import Expense
from app.models.income import Income
from app.models.saving_goal import SavingGoal
from app.models.ai_insight import AIInsight
from app.models.alert import Alert

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("")
async def get_financial_report(
    month: Optional[int] = Query(None, ge=1, le=12, description="Filter report by month (1-12)"),
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter report by year"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate a comprehensive financial report for the user by combining data 
    from users, transactions, categories, expenses, incomes, saving goals, 
    alerts, and AI insights.
    """
    now = datetime.utcnow()
    m = month if month is not None else now.month
    y = year if year is not None else now.year

    # 1. User Profile Details
    user_info = {
        "id": str(current_user.id),
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "currency": current_user.currency,
        "monthly_income": current_user.monthly_income,
        "savings_target_type": current_user.savings_target_type,
        "savings_target_value": current_user.savings_target_value
    }

    # 2. Transactions & Summary Statistics
    transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.month == m,
        Transaction.year == y
    ).order_by(Transaction.created_at.desc()).all()

    total_income = 0.0
    total_expenses = 0.0
    transactions_list = []
    
    for tx in transactions:
        transactions_list.append({
            "id": str(tx.id),
            "amount": tx.amount,
            "type": tx.type,
            "category": tx.category,
            "description": tx.description,
            "source": tx.source,
            "status": tx.status,
            "created_at": tx.created_at.isoformat()
        })
        if tx.type == "income":
            total_income += tx.amount
        elif tx.type == "expense":
            total_expenses += tx.amount

    net_savings = total_income - total_expenses
    savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0.0

    # 3. Categories & Expense budget utilization
    categories = db.query(Category).filter(Category.user_id == current_user.id).all()
    
    # Fetch total spending per category for this month
    category_expenses = db.query(
        Expense.category_id,
        func.sum(Expense.amount).label("total")
    ).filter(
        Expense.user_id == current_user.id,
        Expense.month == m,
        Expense.year == y
    ).group_by(Expense.category_id).all()

    expense_map = {str(ce[0]): ce[1] for ce in category_expenses}

    categories_list = []
    for cat in categories:
        actual_spent = expense_map.get(str(cat.id), 0.0)
        utilization = (actual_spent / cat.cap_amount * 100) if cat.cap_amount and cat.cap_amount > 0 else 0.0
        categories_list.append({
            "id": str(cat.id),
            "name": cat.name,
            "icon": cat.icon,
            "type": cat.type,
            "cap_amount": cat.cap_amount,
            "is_budget_locked": cat.is_budget_locked,
            "actual_spent": actual_spent,
            "utilization_percentage": utilization,
            "is_exceeded": (actual_spent > cat.cap_amount) if cat.cap_amount and cat.cap_amount > 0 else False
        })

    # 4. Incomes detailed records
    incomes = db.query(Income).filter(
        Income.user_id == current_user.id,
        Income.month == m,
        Income.year == y
    ).all()
    incomes_list = [{
        "id": str(inc.id),
        "amount": inc.amount,
        "source": inc.source,
        "description": inc.description,
        "created_at": inc.created_at.isoformat()
    } for inc in incomes]

    # 5. Expenses detailed records
    expenses = db.query(Expense).filter(
        Expense.user_id == current_user.id,
        Expense.month == m,
        Expense.year == y
    ).all()
    expenses_list = [{
        "id": str(exp.id),
        "amount": exp.amount,
        "description": exp.description,
        "category_id": str(exp.category_id),
        "created_at": exp.created_at.isoformat()
    } for exp in expenses]

    # 6. Saving Goals status
    saving_goals = db.query(SavingGoal).filter(SavingGoal.user_id == current_user.id).all()
    saving_goals_list = []
    for goal in saving_goals:
        target = goal.target_amount
        if target is None and goal.target_percentage and current_user.monthly_income:
            target = (current_user.monthly_income * goal.target_percentage) / 100
        
        saving_goals_list.append({
            "id": str(goal.id),
            "target_amount": target or 0.0,
            "target_percentage": goal.target_percentage,
            "created_at": goal.created_at.isoformat()
        })

    # 7. Recent Alerts status
    alerts = db.query(Alert).filter(Alert.user_id == current_user.id).order_by(Alert.created_at.desc()).limit(5).all()
    alerts_list = [{
        "id": str(alt.id),
        "alert_type": alt.alert_type,
        "title": alt.title,
        "message": alt.message,
        "is_read": alt.is_read,
        "created_at": alt.created_at.isoformat()
    } for alt in alerts]

    # 8. AI Insight
    ai_insight = db.query(AIInsight).filter(
        AIInsight.user_id == current_user.id,
        AIInsight.month == m,
        AIInsight.year == y
    ).first()
    
    ai_insight_data = None
    if ai_insight:
        ai_insight_data = {
            "id": str(ai_insight.id),
            "summary": ai_insight.summary,
            "suggestions": ai_insight.suggestions,
            "created_at": ai_insight.created_at.isoformat()
        }

    report_data = {
        "month": m,
        "year": y,
        "user_profile": user_info,
        "summary": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": net_savings,
            "savings_rate": savings_rate
        },
        "categories": categories_list,
        "incomes": incomes_list,
        "expenses": expenses_list,
        "saving_goals": saving_goals_list,
        "alerts": alerts_list,
        "ai_insight": ai_insight_data,
        "transactions": transactions_list
    }

    return success_response(report_data)
