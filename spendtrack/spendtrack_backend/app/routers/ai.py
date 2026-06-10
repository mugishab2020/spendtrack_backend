from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, desc
import google.generativeai as genai
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any
import json

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.responses import success_response
from app.core.config import settings
from app.models.user import User
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.saving_goal import SavingGoal
from app.models.ai_insight import AIInsight
from app.schemas.ai import ChatRequest

router = APIRouter(prefix="/ai", tags=["ai"])


def categories_modified_since(db: Session, user_id, since_dt) -> bool:
    """Return True if any category for the user has updated_at > since_dt."""
    if not since_dt:
        return True
    count = db.query(Category).filter(
        Category.user_id == user_id,
        Category.updated_at > since_dt
    ).count()
    return count > 0

# Initialize Gemini
if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your-gemini-api-key-here":
    raise RuntimeError(
        "GEMINI_API_KEY is not configured. "
        "Get your API key from https://makersuite.google.com/app/apikey "
        "and add it to the .env file."
    )

genai.configure(api_key=settings.GEMINI_API_KEY)
# Use Gemini 2.5 Flash - latest stable model with 1M token context
model = genai.GenerativeModel('models/gemini-2.5-flash')


# Currency formatting helper
def format_currency(amount: float, currency: str = "RWF") -> str:
    """Format amount with correct currency symbol and formatting"""
    currency_symbols = {
        "RWF": "RWF",
        "USD": "$",
        "EUR": "€",
        "GBP": "£"
    }
    symbol = currency_symbols.get(currency, currency)
    
    # For RWF, no decimals needed
    if currency == "RWF":
        return f"{symbol} {int(amount):,}"
    else:
        return f"{symbol}{amount:,.2f}"


def rules_based_distribution(balance: float, categories: List[Category], transactions: List[Transaction]) -> Dict[str, Any]:
    """
    Fallback rules-based distribution when AI is unavailable.
    Uses 50/30/20 rule adapted for spending categories.
    """
    
    # Category priority tiers
    essential = ["Housing & Bills", "Food & Dining", "Transport", "Health"]
    important = ["Education", "Personal Care"]
    discretionary = ["Shopping", "Entertainment", "Other"]
    
    # Allocate percentages
    distribution = []
    
    for cat in categories:
        if cat.name in essential:
            # Essential: 50% of balance divided among essential categories
            pct = 0.50 / len([c for c in categories if c.name in essential])
        elif cat.name in important:
            # Important: 30% of balance divided among important categories
            pct = 0.30 / len([c for c in categories if c.name in important])
        else:
            # Discretionary: 20% of balance divided among discretionary categories
            discretionary_cats = [c for c in categories if c.name not in essential and c.name not in important]
            pct = 0.20 / len(discretionary_cats) if discretionary_cats else 0.10
        
        allocated = balance * pct
        
        distribution.append({
            "category_id": str(cat.id),
            "category_name": cat.name,
            "allocated_amount": round(allocated, 2),
            "percentage": round(pct * 100, 1),
            "reasoning": f"Allocated {pct*100:.1f}% based on category priority tier"
        })
    
    return {
        "distribution": distribution,
        "total_allocated": balance
    }
    """
    Fallback rules-based distribution when AI is unavailable.
    Uses 50/30/20 budgeting principle with category priority weighting.
    """
    # Category priorities (higher = more important)
    CATEGORY_PRIORITIES = {
        "Housing & Bills": 10,
        "Food & Dining": 9,
        "Health": 8,
        "Transport": 7,
        "Education": 6,
        "Personal Care": 5,
        "Shopping": 4,
        "Entertainment": 3,
        "Other": 2,
    }
    
    # Calculate total priority weight
    total_weight = sum(CATEGORY_PRIORITIES.get(cat.name, 2) for cat in categories)
    
    # Distribute based on weighted priorities
    distribution = []
    total_allocated = 0
    
    for cat in categories:
        priority = CATEGORY_PRIORITIES.get(cat.name, 2)
        percentage = (priority / total_weight) * 100
        allocated = (priority / total_weight) * balance
        
        # Reasoning based on category
        if priority >= 8:
            reasoning = f"Essential category with high priority. Allocated {percentage:.1f}% of total balance for critical needs."
        elif priority >= 5:
            reasoning = f"Important category. Allocated {percentage:.1f}% of total balance for regular needs."
        else:
            reasoning = f"Discretionary category. Allocated {percentage:.1f}% of total balance for optional spending."
        
        distribution.append({
            "category_id": str(cat.id),
            "category_name": cat.name,
            "allocated_amount": round(allocated, 2),
            "percentage": round(percentage, 1),
            "reasoning": reasoning
        })
        
        total_allocated += allocated
    
    return {
        "distribution": distribution,
        "total_allocated": round(total_allocated, 2)
    }


def get_user_financial_context(db: Session, user: User) -> Dict[str, Any]:
    """Get comprehensive financial context for AI analysis."""
    now = datetime.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # Get transactions
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user.id,
        Transaction.created_at >= month_start
    ).all()
    
    # Calculate totals
    total_income = sum(t.amount for t in transactions if t.type == "income")
    total_expenses = sum(t.amount for t in transactions if t.type == "expense")
    
    # Get categories with spending
    categories = db.query(Category).filter(Category.user_id == user.id).all()
    category_spending = {}
    for cat in categories:
        spent = sum(t.amount for t in transactions if t.category_id == cat.id and t.type == "expense")
        category_spending[cat.name] = {
            "spent": float(spent),
            "budget": float(cat.cap_amount) if cat.cap_amount else 0,
            "icon": cat.icon
        }
    
    # Get saving goal
    saving_goal = db.query(SavingGoal).filter(SavingGoal.user_id == user.id).first()
    
    return {
        "month": now.strftime("%B %Y"),
        "total_income": float(total_income),
        "total_expenses": float(total_expenses),
        "balance": float(total_income - total_expenses),
        "categories": category_spending,
        "saving_goal": {
            "target": float(saving_goal.target_amount) if saving_goal else 0,
            "current": float(total_income - total_expenses) if saving_goal else 0
        },
        "transaction_count": len(transactions)
    }


@router.post("/chat")
async def chat(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat with AI financial advisor using Gemini."""
    
    try:
        # Get user's financial context
        context = get_user_financial_context(db, current_user)
        currency = current_user.currency or "RWF"
        
        # Build system prompt with financial context
        system_prompt = f"""You are a helpful financial advisor AI assistant. You have access to the user's financial data:

Current Month: {context['month']}
Total Income: {format_currency(context['total_income'], currency)}
Total Expenses: {format_currency(context['total_expenses'], currency)}
Current Balance: {format_currency(context['balance'], currency)}
Transactions: {context['transaction_count']}

Category Spending:
{json.dumps(context['categories'], indent=2)}

Saving Goal: {format_currency(context['saving_goal']['target'], currency)} (Current: {format_currency(context['saving_goal']['current'], currency)})

IMPORTANT: All amounts should be in {currency}. When suggesting budgets or amounts, use {currency} only.

Provide personalized, actionable financial advice based on this data. Be concise, friendly, and helpful."""

        # Build conversation history
        messages = [{"role": "user", "parts": [system_prompt]}]
        
        for msg in data.messages:
            role = "model" if msg.role == "assistant" else "user"
            messages.append({"role": role, "parts": [msg.content]})
        
        # Get last user message
        last_message = data.messages[-1].content if data.messages else ""
        
        # Generate response with Gemini
        chat = model.start_chat(history=messages[:-1])
        response = chat.send_message(last_message)
        
        result = {
            "reply": response.text
        }
        
        return success_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI service error: {str(e)}"
        )


@router.get("/status")
async def ai_status(
    month: int = None,
    year: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Return whether AI-generated insights/distributions are up-to-date for the given month/year.
    This endpoint does NOT trigger generation. It only checks the last AIInsight timestamp against
    category updates and income transactions to determine if regeneration is required.
    """
    try:
        now = datetime.now()
        m = month if month is not None else now.month
        y = year if year is not None else now.year

        latest_ai = db.query(AIInsight).filter(
            AIInsight.user_id == current_user.id,
            AIInsight.month == m,
            AIInsight.year == y
        ).order_by(desc(AIInsight.created_at)).first()

        if not latest_ai:
            return success_response({"upToDate": False, "reason": "no_ai_record"})

        last_ts = latest_ai.created_at

        # Any category updated since last AI run?
        cat_changes = db.query(Category).filter(
            Category.user_id == current_user.id,
            Category.updated_at > last_ts
        ).count()

        # Any new income transactions since last AI run?
        income_changes = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "income",
            Transaction.created_at > last_ts
        ).count()

        needs_update = (cat_changes > 0) or (income_changes > 0)

        return success_response({
            "upToDate": not needs_update,
            "category_changes": cat_changes,
            "income_changes": income_changes,
            "last_ai_created_at": last_ts.isoformat()
        })
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/daily-digest")
async def daily_digest(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate daily spending digest with insights using Gemini."""
    
    try:
        currency = current_user.currency or "RWF"
        now = datetime.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Get spending data
        total_spent = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "expense",
            Transaction.created_at >= month_start
        ).scalar() or Decimal(0)
        
        today_spent = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "expense",
            Transaction.created_at >= today_start
        ).scalar() or Decimal(0)
        
        total_income = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "income",
            Transaction.created_at >= month_start
        ).scalar() or Decimal(0)
        
        saving_goal = db.query(SavingGoal).filter(
            SavingGoal.user_id == current_user.id
        ).first()
        
        current_saved = total_income - total_spent
        
        # Determine level and message
        level = "info"
        title = "📊 Daily Spending Update"
        body = f"Today you spent {format_currency(float(today_spent), currency)}. This month's total: {format_currency(float(total_spent), currency)}."
        
        if saving_goal:
            target = saving_goal.target_amount
            saved_percentage = (float(current_saved) / float(target) * 100) if target > 0 else 0
            
            if saved_percentage >= 100:
                level = "success"
                title = "🎉 Saving Goal Achieved!"
                body = f"Amazing! You've saved {format_currency(float(current_saved), currency)} of your {format_currency(float(target), currency)} goal ({saved_percentage:.0f}%). Keep it up!"
            elif saved_percentage < 50:
                level = "warning"
                title = "⚠️ Saving Target at Risk"
                body = f"You've saved {format_currency(float(current_saved), currency)} of your {format_currency(float(target), currency)} goal ({saved_percentage:.0f}%). Consider reducing expenses."
            else:
                level = "info"
                title = "💰 On Track with Savings"
                body = f"You've saved {format_currency(float(current_saved), currency)} of your {format_currency(float(target), currency)} goal ({saved_percentage:.0f}%). Good progress!"
        
        if float(today_spent) > 100:
            level = "danger"
            title = "🚨 High Spending Alert"
            body = f"You've spent {format_currency(float(today_spent), currency)} today! This month's total: {format_currency(float(total_spent), currency)}. Time to slow down."
        
        result = {
            "title": title,
            "body": body,
            "level": level
        }
        
        return success_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate daily digest: {str(e)}"
        )


@router.get("/insights")
async def get_insights(
    month: int,
    year: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered financial insights using Gemini."""
    
    try:
        # Get month data
        month_start = datetime(year, month, 1)
        if month == 12:
            month_end = datetime(year + 1, 1, 1)
        else:
            month_end = datetime(year, month + 1, 1)
        
        transactions = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.created_at >= month_start,
            Transaction.created_at < month_end
        ).all()
        
        if not transactions:
            return success_response({
                "insights": [],
                "month": month_start.strftime("%B %Y")
            })
        
        # Calculate metrics
        total_income = sum(t.amount for t in transactions if t.type == "income")
        total_expenses = sum(t.amount for t in transactions if t.type == "expense")
        
        # Category analysis
        categories = db.query(Category).filter(Category.user_id == current_user.id).all()
        category_data = []
        for cat in categories:
            spent = sum(t.amount for t in transactions if t.category_id == cat.id and t.type == "expense")
            if spent > 0:
                category_data.append({
                    "name": cat.name,
                    "spent": float(spent),
                    "budget": float(cat.cap_amount) if cat.cap_amount else 0,
                    "percentage": (float(spent) / float(cat.cap_amount) * 100) if cat.cap_amount else 0
                })
        
        # If we already generated an AIInsight for this user/month, return it (generate once per month)
        existing_insight = db.query(AIInsight).filter(
            AIInsight.user_id == current_user.id,
            AIInsight.month == month,
            AIInsight.year == year
        ).first()

        if existing_insight:
            # Return the stored insight (deserialize suggestions for API response if needed)
            try:
                suggestions = json.loads(existing_insight.suggestions)
            except Exception:
                # stored suggestions might be plain text, fall back to minimal reconstruction
                suggestions = [
                    {
                        "title": existing_insight.summary or "AI Insight",
                        "body": existing_insight.suggestions or "",
                        "icon": "lightbulb-o",
                        "color": "#F59E0B"
                    }
                ]

            return success_response({
                "insights": suggestions,
                "month": month_start.strftime("%B %Y"),
                "cached": True
            })

        # Generate insights with Gemini
        prompt = f"""Analyze this financial data and provide 3-5 key insights:

Month: {month_start.strftime("%B %Y")}
Income: ${float(total_income):.2f}
Expenses: ${float(total_expenses):.2f}
Balance: ${float(total_income - total_expenses):.2f}

Category Spending:
{json.dumps(category_data, indent=2)}

Provide insights as a JSON array with this format:
[
  {{
    "title": "Brief insight title",
    "body": "Detailed explanation and actionable advice",
    "icon": "lightbulb-o",
    "color": "#F59E0B"
  }}
]

Focus on: overspending categories, savings opportunities, spending patterns, and actionable recommendations."""

        response = model.generate_content(prompt)
        
        # Parse JSON from response
        try:
            insights_text = response.text.strip()
            # Remove markdown code blocks if present
            if insights_text.startswith("```"):
                insights_text = insights_text.split("```")[1]
                if insights_text.startswith("json"):
                    insights_text = insights_text[4:]
            insights = json.loads(insights_text)
        except:
            # Fallback insights
            insights = [
                {
                    "title": "Monthly Overview",
                    "body": f"You spent ${float(total_expenses):.2f} this month with an income of ${float(total_income):.2f}.",
                    "icon": "bar-chart",
                    "color": "#3B82F6"
                }
            ]
        
        result = {
            "insights": insights,
            "month": month_start.strftime("%B %Y")
        }

        # Persist the generated insight so we only generate once per month per user
        try:
            # Create a concise summary (use first insight title/body if available)
            if isinstance(insights, list) and len(insights) > 0:
                first = insights[0]
                summary_text = (first.get("title", "") + " - " + first.get("body", "")).strip()
            else:
                summary_text = str(insights)[:1024]

            suggestions_text = json.dumps(insights)

            ai_rec = AIInsight(
                user_id=current_user.id,
                month=month,
                year=year,
                summary=summary_text or "",
                suggestions=suggestions_text
            )
            db.add(ai_rec)
            db.commit()
        except Exception as persist_err:
            # If persisting fails, log and continue returning the generated result
            print(f"Failed to persist AIInsight: {persist_err}")

        return success_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate insights: {str(e)}"
        )


@router.get("/plan")
async def get_spending_plan(
    month: int,
    year: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI spending plan using Gemini."""
    
    try:
        # Get historical data (last 3 months)
        target_month = datetime(year, month, 1)
        three_months_ago = target_month - timedelta(days=90)
        # If a plan/insight already exists for this target month and categories haven't changed since,
        # skip regenerating the plan.
        latest_ai = db.query(AIInsight).filter(
            AIInsight.user_id == current_user.id,
            AIInsight.month == month,
            AIInsight.year == year
        ).order_by(desc(AIInsight.created_at)).first()

        if latest_ai and not categories_modified_since(db, current_user.id, latest_ai.created_at):
            return success_response({
                "plan": [],
                "projected_income": 0,
                "avg_savings_rate": 0,
                "message": "No category budget changes since last plan generation",
                "cached": True
            })
        
        transactions = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.created_at >= three_months_ago
        ).all()
        
        if not transactions:
            return success_response({
                "plan": [],
                "projected_income": 0,
                "avg_savings_rate": 0
            })
        
        # Calculate averages
        monthly_income = {}
        monthly_expenses = {}
        
        for t in transactions:
            month_key = t.created_at.strftime("%Y-%m")
            if t.type == "income":
                monthly_income[month_key] = monthly_income.get(month_key, 0) + float(t.amount)
            else:
                monthly_expenses[month_key] = monthly_expenses.get(month_key, 0) + float(t.amount)
        
        avg_income = sum(monthly_income.values()) / len(monthly_income) if monthly_income else 0
        avg_expenses = sum(monthly_expenses.values()) / len(monthly_expenses) if monthly_expenses else 0
        avg_savings_rate = ((avg_income - avg_expenses) / avg_income * 100) if avg_income > 0 else 0
        
        # Get categories
        categories = db.query(Category).filter(Category.user_id == current_user.id).all()
        category_history = {}
        for cat in categories:
            spent = [float(t.amount) for t in transactions if t.category_id == cat.id and t.type == "expense"]
            if spent:
                category_history[cat.name] = {
                    "avg": sum(spent) / len(set(t.created_at.strftime("%Y-%m") for t in transactions if t.category_id == cat.id)),
                    "budget": float(cat.cap_amount) if cat.cap_amount else 0
                }
        
        # Generate plan with Gemini
        prompt = f"""Create a spending plan for {target_month.strftime("%B %Y")} based on this data:

Average Monthly Income: ${avg_income:.2f}
Average Monthly Expenses: ${avg_expenses:.2f}
Current Savings Rate: {avg_savings_rate:.1f}%

Category History:
{json.dumps(category_history, indent=2)}

Provide a spending plan as JSON array with this format:
[
  {{
    "section": "Income",
    "title": "Expected Income",
    "body": "Detailed advice",
    "icon": "money",
    "color": "#10B981"
  }},
  {{
    "section": "Savings",
    "title": "Savings Goal",
    "body": "Recommended savings amount and strategy",
    "icon": "piggy-bank",
    "color": "#3B82F6"
  }},
  {{
    "section": "Spending",
    "title": "Category recommendations",
    "body": "Budget recommendations for each category",
    "icon": "shopping-cart",
    "color": "#F59E0B"
  }}
]

Focus on: realistic budgets, savings optimization, and actionable spending guidelines."""

        try:
            response = model.generate_content(prompt)
            plan_text = response.text.strip()
            if plan_text.startswith("```"):
                plan_text = plan_text.split("```")[1]
                if plan_text.startswith("json"):
                    plan_text = plan_text[4:]
            plan = json.loads(plan_text)
        except Exception as e:
            # On any model error (including rate limits), fall back to a simple rules-based plan
            print(f"Gemini model error while generating plan: {e}")
            plan = [
                {
                    "section": "Overview",
                    "title": "Monthly Plan",
                    "body": f"Based on your average income of ${avg_income:.2f}, aim to save {max(20, avg_savings_rate):.0f}% this month.",
                    "icon": "calendar",
                    "color": "#3B82F6"
                }
            ]
        
        result = {
            "plan": plan,
            "projected_income": avg_income,
            "avg_savings_rate": round(avg_savings_rate, 1)
        }
        
        return success_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate plan: {str(e)}"
        )


@router.get("/optimize")
async def optimize_spending(
    month: int,
    year: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate spending optimization recommendations using Gemini."""
    
    try:
        # Get last 3 months of data
        target_month = datetime(year, month, 1)
        three_months_ago = target_month - timedelta(days=90)
        
        transactions = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.created_at >= three_months_ago
        ).all()
        
        if not transactions:
            return success_response(None)
        
        # Calculate category spending
        categories = db.query(Category).filter(Category.user_id == current_user.id).all()
        category_analysis = []
        
        total_income = sum(t.amount for t in transactions if t.type == "income")
        
        for cat in categories:
            cat_transactions = [t for t in transactions if t.category_id == cat.id and t.type == "expense"]
            if not cat_transactions:
                continue
            
            total_spent = sum(t.amount for t in cat_transactions)
            avg_monthly = float(total_spent) / 3  # 3 months average
            income_share = (float(total_spent) / float(total_income) * 100) if total_income > 0 else 0
            
            category_analysis.append({
                "name": cat.name,
                "icon": cat.icon or "tag",
                "avg_monthly_spend": avg_monthly,
                "income_share": round(income_share, 1),
                "transaction_count": len(cat_transactions)
            })
        
        # Generate optimization with Gemini
        prompt = f"""Analyze these spending categories and provide optimization advice:

Total Monthly Income: ${float(total_income) / 3:.2f}

Categories:
{json.dumps(category_analysis, indent=2)}

For each category, determine:
1. Necessity score (0-100): How essential is this spending?
2. Necessity label: "Essential", "Important", or "Discretionary"
3. Badge emoji: 🔴 (Essential), 🟡 (Important), 🟢 (Discretionary)
4. Color: "#EF4444" (Essential), "#F59E0B" (Important), "#10B981" (Discretionary)
5. Advice: Specific actionable advice
6. Potential saving: Realistic monthly saving amount

Return JSON:
{{
  "summary": {{
    "potential_monthly_saving": 0,
    "potential_annual_saving": 0
  }},
  "currency": "USD",
  "categories": [
    {{
      "name": "Category name",
      "icon": "icon-name",
      "avg_monthly_spend": 0,
      "income_share": 0,
      "necessity_score": 0,
      "necessity_label": "Essential",
      "badge": "🔴",
      "color": "#EF4444",
      "advice": "Specific advice",
      "potential_saving": 0
    }}
  ]
}}"""

        try:
            response = model.generate_content(prompt)
            optimize_text = response.text.strip()
            if optimize_text.startswith("```"):
                optimize_text = optimize_text.split("```")[1]
                if optimize_text.startswith("json"):
                    optimize_text = optimize_text[4:]
            result = json.loads(optimize_text)
        except Exception as e:
            # On model failure (quota/rate-limit), return a safe fallback
            print(f"Gemini model error while generating optimization: {e}")
            result = {
                "summary": {
                    "potential_monthly_saving": 0,
                    "potential_annual_saving": 0
                },
                "currency": "USD",
                "categories": []
            }
        
        return success_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate optimization: {str(e)}"
        )


@router.get("/lifestyle-plan")
async def lifestyle_plan(
    month: int,
    year: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate lifestyle budget plan using Gemini."""
    
    try:
        # Get current month data
        month_start = datetime(year, month, 1)
        if month == 12:
            month_end = datetime(year + 1, 1, 1)
        else:
            month_end = datetime(year, month + 1, 1)
        
        transactions = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.created_at >= month_start,
            Transaction.created_at < month_end
        ).all()
        
        total_income = sum(t.amount for t in transactions if t.type == "income")
        total_expenses = sum(t.amount for t in transactions if t.type == "expense")
        
        # Get saving goal
        saving_goal = db.query(SavingGoal).filter(
            SavingGoal.user_id == current_user.id
        ).first()
        
        saving_target = float(saving_goal.target_amount) if saving_goal else float(total_income) * 0.2
        spendable = float(total_income) - saving_target
        
        if float(total_income) == 0:
            return success_response(None)
        
        # Get categories
        categories = db.query(Category).filter(Category.user_id == current_user.id).all()
        category_spending = {}
        for cat in categories:
            spent = sum(t.amount for t in transactions if t.category_id == cat.id and t.type == "expense")
            category_spending[cat.name] = {
                "spent": float(spent),
                "budget": float(cat.cap_amount) if cat.cap_amount else 0
            }
        
        # Generate lifestyle plan with Gemini
        prompt = f"""Create a lifestyle budget plan:

Monthly Income: ${float(total_income):.2f}
Saving Goal: ${saving_target:.2f}
Spendable Amount: ${spendable:.2f}

Current Spending:
{json.dumps(category_spending, indent=2)}

Provide:
1. AI personalized tips (2-3 sentences)
2. Budget tiers for major lifestyle categories (Food, Transport, Entertainment, Shopping, etc.)

Return JSON:
{{
  "income": {float(total_income)},
  "saving_goal": {saving_target},
  "spendable": {spendable},
  "currency": "USD",
  "ai_tips": "Personalized tips based on spending patterns",
  "tiers": [
    {{
      "category": "Food & Dining",
      "budget": 0,
      "actual": 0,
      "status": "Under budget by $X" or "Over budget by $X",
      "tip": "Specific actionable tip"
    }}
  ]
}}

Distribute the spendable amount across categories using the 50/30/20 rule as a guide."""

        try:
            response = model.generate_content(prompt)
            lifestyle_text = response.text.strip()
            if lifestyle_text.startswith("```"):
                lifestyle_text = lifestyle_text.split("```")[1]
                if lifestyle_text.startswith("json"):
                    lifestyle_text = lifestyle_text[4:]
            result = json.loads(lifestyle_text)
        except Exception as e:
            print(f"Gemini model error while generating lifestyle plan: {e}")
            result = {
                "income": float(total_income),
                "saving_goal": saving_target,
                "spendable": spendable,
                "currency": "USD",
                "ai_tips": "Focus on saving at least 20% of your income and tracking your daily expenses.",
                "tiers": []
            }
        
        return success_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate lifestyle plan: {str(e)}"
        )


@router.get("/distribute-funds/preview")
async def preview_distribution(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI distribution preview WITHOUT saving to database."""
    
    try:
        # Prevent unnecessary runs: if an AI insight exists for the current month and
        # categories haven't changed since it was generated, skip re-running distribution.
        now = datetime.now()
        current_m = now.month
        current_y = now.year
        latest_ai = db.query(AIInsight).filter(
            AIInsight.user_id == current_user.id,
            AIInsight.month == current_m,
            AIInsight.year == current_y
        ).order_by(desc(AIInsight.created_at)).first()

        if latest_ai and not categories_modified_since(db, current_user.id, latest_ai.created_at):
            return success_response({
                "message": "No category budget changes since last AI run; distribution skipped",
                "cached": True
            })

        # Get ALL transactions (not just current month) to calculate total balance
        all_transactions = db.query(Transaction).filter(
            Transaction.user_id == current_user.id
        ).all()
        
        # Calculate total balance
        total_income = sum(t.amount for t in all_transactions if t.type == "income")
        total_expenses = sum(t.amount for t in all_transactions if t.type == "expense")
        balance = float(total_income - total_expenses)
        
        if balance <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No available balance to distribute. Your expenses equal or exceed your income."
            )
        
        # Get categories (exclude Savings category)
        categories = db.query(Category).filter(
            Category.user_id == current_user.id,
            Category.name != "Savings"  # Exclude Savings category
        ).all()
        
        if not categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No categories found. Create categories first."
            )
        
        # Check if we need to reset locks (new month)
        now = datetime.now()
        for cat in categories:
            if cat.is_budget_locked and cat.budget_locked_at:
                # Reset lock if it's a new month
                locked_month = cat.budget_locked_at.month
                locked_year = cat.budget_locked_at.year
                if locked_month != now.month or locked_year != now.year:
                    cat.is_budget_locked = False
                    cat.budget_locked_at = None
        
        db.commit()
        
        # Separate locked and unlocked categories
        locked_categories = [cat for cat in categories if cat.is_budget_locked]
        unlocked_categories = [cat for cat in categories if not cat.is_budget_locked]
        
        if not unlocked_categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All categories have manually set budgets. No categories available for distribution."
            )
        
        # Calculate locked budget total
        locked_budget_total = sum(float(cat.cap_amount) if cat.cap_amount else 0 for cat in locked_categories)
        
        # Calculate distributable balance (total balance - locked budgets)
        distributable_balance = balance - locked_budget_total
        
        if distributable_balance <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No balance available for distribution. Locked budgets total: {locked_budget_total:.2f}, Available balance: {balance:.2f}"
            )
        
        # Get current spending per category
        category_spending = {}
        for cat in categories:
            spent = sum(t.amount for t in all_transactions if t.category_id == cat.id and t.type == "expense")
            category_spending[str(cat.id)] = float(spent)
        
        # Build category list for distribution (only unlocked categories)
        category_list = [{"id": str(cat.id), "name": cat.name, "current_budget": float(cat.cap_amount) if cat.cap_amount else 0} for cat in unlocked_categories]
        
        # Try Gemini first, fallback to rules-based if it fails
        try:
            # Use Gemini to distribute balance among UNLOCKED categories only
            prompt = f"""You are a financial advisor. Distribute ${distributable_balance:.2f} across these UNLOCKED categories:

Categories (unlocked - available for redistribution):
{json.dumps(category_list, indent=2)}

LOCKED Categories (DO NOT modify these):
{json.dumps([{"name": cat.name, "budget": float(cat.cap_amount) if cat.cap_amount else 0} for cat in locked_categories], indent=2)}

Rules:
1. Allocate the FULL ${distributable_balance:.2f} across ONLY the unlocked categories
2. DO NOT include locked categories in the distribution
3. Essential categories (Food, Transport, Bills, Housing, Health) get priority
4. Discretionary categories (Entertainment, Shopping, Personal Care) get reasonable amounts
5. All amounts must sum to ${distributable_balance:.2f}
6. Each category must get at least $10
7. Be realistic based on typical monthly spending patterns

Return ONLY valid JSON (no markdown):
{{
  "distribution": [
    {{
      "category_id": "uuid",
      "category_name": "name",
      "allocated_amount": 0,
      "percentage": 0,
      "reasoning": "Why this amount"
    }}
  ],
  "total_allocated": {distributable_balance}
}}"""

            response = model.generate_content(prompt)
            
            # Parse response
            dist_text = response.text.strip()
            if dist_text.startswith("```"):
                dist_text = dist_text.split("```")[1]
                if dist_text.startswith("json"):
                    dist_text = dist_text[4:]
            distribution = json.loads(dist_text)
            
        except Exception as gemini_error:
            # Fallback to rules-based distribution for UNLOCKED categories only
            print(f"Gemini API failed, using rules-based distribution: {gemini_error}")
            distribution = rules_based_distribution(distributable_balance, unlocked_categories, all_transactions)
        
        # Build preview with current spending (include both locked and unlocked)
        preview_categories = []
        
        # Add locked categories first (marked as locked)
        for cat in locked_categories:
            spent = category_spending.get(str(cat.id), 0)
            allocated = float(cat.cap_amount) if cat.cap_amount else 0
            percentage_used = (spent / allocated * 100) if allocated > 0 else 0
            
            preview_categories.append({
                "id": str(cat.id),
                "name": cat.name,
                "proposed_budget": allocated,
                "current_spent": spent,
                "percentage_used": round(percentage_used, 1),
                "percentage_of_total": (allocated / balance * 100) if balance > 0 else 0,
                "reasoning": "🔒 Manually set budget (locked)",
                "is_locked": True
            })
        
        # Add unlocked categories with AI distribution
        for item in distribution["distribution"]:
            cat_id = item["category_id"]
            spent = category_spending.get(cat_id, 0)
            allocated = item["allocated_amount"]
            percentage_used = (spent / allocated * 100) if allocated > 0 else 0
            
            preview_categories.append({
                "id": cat_id,
                "name": item["category_name"],
                "proposed_budget": allocated,
                "current_spent": spent,
                "percentage_used": round(percentage_used, 1),
                "percentage_of_total": item["percentage"],
                "reasoning": item["reasoning"],
                "is_locked": False
            })
        
        result = {
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "balance": balance,
            "categories": preview_categories
        }
        
        return success_response(result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate distribution preview: {str(e)}"
        )


@router.post("/distribute-funds/apply")
async def apply_distribution(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Apply the AI distribution to database (called after user approves preview)."""
    
    try:
        # Prevent applying distribution if categories haven't changed since last AI run
        now = datetime.now()
        current_m = now.month
        current_y = now.year
        latest_ai = db.query(AIInsight).filter(
            AIInsight.user_id == current_user.id,
            AIInsight.month == current_m,
            AIInsight.year == current_y
        ).order_by(desc(AIInsight.created_at)).first()

        if latest_ai and not categories_modified_since(db, current_user.id, latest_ai.created_at):
            return success_response({
                "message": "No category budget changes since last AI run; apply skipped",
                "cached": True
            })

        # Re-generate distribution (to ensure fresh data)
        # Get ALL transactions
        all_transactions = db.query(Transaction).filter(
            Transaction.user_id == current_user.id
        ).all()
        
        # Calculate total balance
        total_income = sum(t.amount for t in all_transactions if t.type == "income")
        total_expenses = sum(t.amount for t in all_transactions if t.type == "expense")
        balance = float(total_income - total_expenses)
        
        if balance <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No available balance to distribute."
            )
        
        # Get categories (exclude Savings category)
        categories = db.query(Category).filter(
            Category.user_id == current_user.id,
            Category.name != "Savings"
        ).all()
        
        if not categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No categories found."
            )
        
        # Separate locked and unlocked categories
        # Auto-unlock categories from previous months
        current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        locked_categories = []
        unlocked_categories = []
        
        for cat in categories:
            # Check if budget was locked in a previous month
            if cat.is_budget_locked and cat.budget_locked_at:
                lock_month = cat.budget_locked_at.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                if lock_month < current_month:
                    # Unlock categories from previous months
                    cat.is_budget_locked = False
                    cat.budget_locked_at = None
                    unlocked_categories.append(cat)
                else:
                    # Keep locked (locked this month)
                    locked_categories.append(cat)
            else:
                unlocked_categories.append(cat)
        
        # Calculate balance available for distribution (excluding locked budgets)
        locked_total = sum(float(cat.cap_amount) if cat.cap_amount else 0 for cat in locked_categories)
        distributable_balance = balance - locked_total
        
        if distributable_balance <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No available balance to distribute. All funds are allocated to locked categories."
            )
        
        if not unlocked_categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All categories are locked. No categories available for distribution."
            )
        
        category_list = [{"id": str(cat.id), "name": cat.name, "current_budget": float(cat.cap_amount) if cat.cap_amount else 0} for cat in unlocked_categories]
        
        # Try Gemini first, fallback to rules-based if it fails
        try:
            # Build locked categories context
            locked_context = ""
            if locked_categories:
                locked_info = [f"- {cat.name}: ${float(cat.cap_amount) if cat.cap_amount else 0:.2f} (locked)" for cat in locked_categories]
                locked_context = f"\n\nNote: These categories have locked budgets and are NOT included in distribution:\n" + "\n".join(locked_info)
            
            # Use Gemini to distribute balance
            prompt = f"""You are a financial advisor. Distribute ${distributable_balance:.2f} (available balance after locked budgets) across these UNLOCKED categories:

Categories:
{json.dumps(category_list, indent=2)}
{locked_context}

Rules:
1. Allocate based on typical spending patterns and priorities
2. Essential categories (Food, Transport, Bills, Housing, Health) get priority
3. Discretionary categories (Entertainment, Shopping, Personal Care) get reasonable amounts
4. All amounts must sum to ${distributable_balance:.2f}
5. Each category must get at least $10
6. Be realistic based on typical monthly spending patterns

Return ONLY valid JSON (no markdown):
{{
  "distribution": [
    {{
      "category_id": "uuid",
      "category_name": "name",
      "allocated_amount": 0,
      "percentage": 0,
      "reasoning": "Why this amount"
    }}
  ],
  "total_allocated": {distributable_balance}
}}"""

            response = model.generate_content(prompt)
            
            # Parse response
            dist_text = response.text.strip()
            if dist_text.startswith("```"):
                dist_text = dist_text.split("```")[1]
                if dist_text.startswith("json"):
                    dist_text = dist_text[4:]
            distribution = json.loads(dist_text)
            
        except Exception as gemini_error:
            # Fallback to rules-based distribution
            print(f"Gemini API failed, using rules-based distribution: {gemini_error}")
            distribution = rules_based_distribution(distributable_balance, unlocked_categories, all_transactions)
        
        # Update category budgets in database (ONLY for unlocked categories)
        # Also clear locks for AI-distributed categories
        updated_categories = []
        for item in distribution["distribution"]:
            category = db.query(Category).filter(
                Category.id == item["category_id"],
                Category.user_id == current_user.id
            ).first()
            
            if category and not category.is_budget_locked:
                category.cap_amount = float(item["allocated_amount"])
                # Clear lock since AI is setting this budget
                category.is_budget_locked = False
                category.budget_locked_at = None
                updated_categories.append({
                    "id": str(category.id),
                    "name": category.name,
                    "budget": float(category.cap_amount),
                    "reasoning": item["reasoning"]
                })
        
        # Include locked categories in response (unchanged)
        for cat in locked_categories:
            updated_categories.append({
                "id": str(cat.id),
                "name": cat.name,
                "budget": float(cat.cap_amount) if cat.cap_amount else 0,
                "reasoning": "🔒 Manually set budget (locked)"
            })
        
        # Clear all locks after successful distribution
        # This ensures button is disabled after redistribution
        for cat in categories:
            if cat.is_budget_locked:
                cat.is_budget_locked = False
                cat.budget_locked_at = None
        
        db.commit()
        
        result = {
            "message": "Funds distributed successfully",
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "balance": balance,
            "categories": updated_categories
        }
        
        return success_response(result)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to apply distribution: {str(e)}"
        )


@router.get("/live-analysis")
async def live_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get real-time AI analysis of current spending with live insights."""
    
    try:
        now = datetime.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = now - timedelta(days=7)
        
        # Get all relevant transactions
        month_transactions = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.created_at >= month_start
        ).order_by(desc(Transaction.created_at)).all()
        
        today_transactions = [t for t in month_transactions if t.date >= today_start]
        week_transactions = [t for t in month_transactions if t.date >= week_start]
        
        # Calculate metrics
        month_income = sum(t.amount for t in month_transactions if t.type == "income")
        month_expenses = sum(t.amount for t in month_transactions if t.type == "expense")
        today_expenses = sum(t.amount for t in today_transactions if t.type == "expense")
        week_expenses = sum(t.amount for t in week_transactions if t.type == "expense")
        
        # Get categories with real-time spending
        categories = db.query(Category).filter(Category.user_id == current_user.id).all()
        category_status = []
        
        for cat in categories:
            month_spent = sum(t.amount for t in month_transactions if t.category_id == cat.id and t.type == "expense")
            today_spent = sum(t.amount for t in today_transactions if t.category_id == cat.id and t.type == "expense")
            week_spent = sum(t.amount for t in week_transactions if t.category_id == cat.id and t.type == "expense")
            
            if month_spent > 0:
                budget = float(cat.cap_amount) if cat.cap_amount else 0
                usage_pct = (float(month_spent) / budget * 100) if budget > 0 else 0
                
                category_status.append({
                    "name": cat.name,
                    "icon": cat.icon or "tag",
                    "budget": budget,
                    "spent_month": float(month_spent),
                    "spent_week": float(week_spent),
                    "spent_today": float(today_spent),
                    "usage_percentage": round(usage_pct, 1),
                    "remaining": budget - float(month_spent) if budget > 0 else 0
                })
        
        # Get saving goal
        saving_goal = db.query(SavingGoal).filter(
            SavingGoal.user_id == current_user.id
        ).first()
        
        current_saved = month_income - month_expenses
        saving_target = float(saving_goal.target_amount) if saving_goal else float(month_income) * 0.2
        saving_progress = (float(current_saved) / saving_target * 100) if saving_target > 0 else 0
        
        # Calculate spending velocity (daily average)
        days_in_month = now.day
        daily_avg = float(month_expenses) / days_in_month if days_in_month > 0 else 0
        days_remaining = (month_start.replace(month=month_start.month + 1 if month_start.month < 12 else 1, 
                                              year=month_start.year if month_start.month < 12 else month_start.year + 1) - now).days
        projected_month_end = float(month_expenses) + (daily_avg * days_remaining)
        
        # Prepare data for Gemini analysis
        analysis_data = {
            "current_time": now.strftime("%Y-%m-%d %H:%M"),
            "month": now.strftime("%B %Y"),
            "days_elapsed": days_in_month,
            "days_remaining": days_remaining,
            "income": float(month_income),
            "expenses": {
                "month_total": float(month_expenses),
                "week_total": float(week_expenses),
                "today_total": float(today_expenses),
                "daily_average": round(daily_avg, 2),
                "projected_month_end": round(projected_month_end, 2)
            },
            "savings": {
                "current": float(current_saved),
                "target": saving_target,
                "progress_percentage": round(saving_progress, 1)
            },
            "categories": category_status
        }
        
        # Generate live insights with Gemini
        prompt = f"""You are a real-time financial analyst. Analyze this LIVE spending data and provide immediate, actionable insights:

CURRENT STATUS (as of {analysis_data['current_time']}):
Month: {analysis_data['month']}
Days Elapsed: {analysis_data['days_elapsed']} | Days Remaining: {analysis_data['days_remaining']}

INCOME & EXPENSES:
- Total Income: ${analysis_data['income']:.2f}
- Month Expenses: ${analysis_data['expenses']['month_total']:.2f}
- Week Expenses: ${analysis_data['expenses']['week_total']:.2f}
- Today Expenses: ${analysis_data['expenses']['today_total']:.2f}
- Daily Average: ${analysis_data['expenses']['daily_average']:.2f}
- Projected Month-End: ${analysis_data['expenses']['projected_month_end']:.2f}

SAVINGS:
- Current Saved: ${analysis_data['savings']['current']:.2f}
- Target: ${analysis_data['savings']['target']:.2f}
- Progress: {analysis_data['savings']['progress_percentage']}%

CATEGORY STATUS:
{json.dumps(analysis_data['categories'], indent=2)}

Provide LIVE analysis as JSON:
{{
  "status": "on_track" | "warning" | "critical" | "excellent",
  "status_color": "#10B981" | "#F59E0B" | "#EF4444" | "#3B82F6",
  "headline": "One-sentence status summary",
  "insights": [
    {{
      "type": "spending_velocity",
      "title": "Spending Pace",
      "message": "Analysis of current spending rate",
      "severity": "info" | "warning" | "critical",
      "icon": "tachometer",
      "color": "#3B82F6"
    }},
    {{
      "type": "category_alert",
      "title": "Category Alert",
      "message": "Real-time category status",
      "severity": "info" | "warning" | "critical",
      "icon": "exclamation-triangle",
      "color": "#F59E0B"
    }},
    {{
      "type": "savings_progress",
      "title": "Savings Update",
      "message": "Current savings status",
      "severity": "info" | "warning" | "critical",
      "icon": "piggy-bank",
      "color": "#10B981"
    }},
    {{
      "type": "recommendation",
      "title": "Action Needed",
      "message": "Immediate actionable recommendation",
      "severity": "info",
      "icon": "lightbulb-o",
      "color": "#8B5CF6"
    }}
  ],
  "metrics": {{
    "burn_rate": "Daily spending rate analysis",
    "runway": "Days until budget exhausted at current rate",
    "efficiency_score": 0-100
  }},
  "alerts": [
    {{
      "category": "Category name",
      "message": "Alert message",
      "action": "Suggested action"
    }}
  ],
  "quick_actions": [
    "Actionable suggestion 1",
    "Actionable suggestion 2",
    "Actionable suggestion 3"
  ]
}}

Focus on:
1. IMMEDIATE concerns (today/this week)
2. Spending velocity vs budget
3. Categories at risk
4. Actionable recommendations
5. Projected outcomes"""

        response = model.generate_content(prompt)
        
        # Parse response
        try:
            analysis_text = response.text.strip()
            if analysis_text.startswith("```"):
                analysis_text = analysis_text.split("```")[1]
                if analysis_text.startswith("json"):
                    analysis_text = analysis_text[4:]
            live_insights = json.loads(analysis_text)
        except Exception as e:
            # Fallback analysis
            status = "on_track"
            if saving_progress < 50:
                status = "warning"
            elif saving_progress < 25:
                status = "critical"
            elif saving_progress >= 100:
                status = "excellent"
            
            live_insights = {
                "status": status,
                "status_color": "#10B981" if status == "on_track" else "#F59E0B" if status == "warning" else "#EF4444" if status == "critical" else "#3B82F6",
                "headline": f"You've spent ${float(month_expenses):.2f} so far this month",
                "insights": [
                    {
                        "type": "spending_velocity",
                        "title": "Daily Spending",
                        "message": f"Your daily average is ${daily_avg:.2f}. At this rate, you'll spend ${projected_month_end:.2f} by month-end.",
                        "severity": "info",
                        "icon": "tachometer",
                        "color": "#3B82F6"
                    }
                ],
                "metrics": {
                    "burn_rate": f"${daily_avg:.2f}/day",
                    "runway": f"{days_remaining} days remaining",
                    "efficiency_score": min(100, max(0, int(saving_progress)))
                },
                "alerts": [],
                "quick_actions": [
                    "Review today's expenses",
                    "Check category budgets",
                    "Update savings goal"
                ]
            }
        
        # Add raw data for reference
        result = {
            **live_insights,
            "data": {
                "timestamp": now.isoformat(),
                "month_income": float(month_income),
                "month_expenses": float(month_expenses),
                "today_expenses": float(today_expenses),
                "week_expenses": float(week_expenses),
                "current_saved": float(current_saved),
                "saving_target": saving_target,
                "daily_average": round(daily_avg, 2),
                "projected_month_end": round(projected_month_end, 2),
                "days_remaining": days_remaining
            }
        }
        
        return success_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate live analysis: {str(e)}"
        )



@router.post("/categorize-transaction")
async def categorize_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Use AI to automatically categorize a transaction based on its description."""
    
    try:
        # Get the transaction
        transaction = db.query(Transaction).filter(
            Transaction.id == transaction_id,
            Transaction.user_id == current_user.id
        ).first()
        
        if not transaction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transaction not found"
            )
        
        # Get user's categories
        categories = db.query(Category).filter(
            Category.user_id == current_user.id
        ).all()
        
        if not categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No categories found. Create categories first."
            )
        
        # Prepare category list for AI
        category_list = [
            {
                "id": str(cat.id),
                "name": cat.name,
                "type": cat.type,
                "icon": cat.icon
            }
            for cat in categories
        ]
        
        # Build prompt for Gemini
        prompt = f"""Analyze this transaction and suggest the most appropriate category:

Transaction Details:
- Amount: ${float(transaction.amount):.2f}
- Description: {transaction.description or "No description"}
- Type: {transaction.type}
- Date: {transaction.created_at.strftime("%Y-%m-%d")}

Available Categories:
{json.dumps(category_list, indent=2)}

Based on the transaction description and amount, determine:
1. The best matching category
2. Confidence level (0-100)
3. Reasoning for the choice
4. Alternative suggestions (if any)

Return ONLY valid JSON (no markdown):
{{
  "suggested_category_id": "uuid",
  "suggested_category_name": "Category Name",
  "confidence": 85,
  "reasoning": "Why this category was chosen",
  "alternatives": [
    {{
      "category_id": "uuid",
      "category_name": "Alternative Category",
      "confidence": 60,
      "reasoning": "Why this could also work"
    }}
  ]
}}

If the description is unclear or generic, suggest the most common category for that transaction type."""

        response = model.generate_content(prompt)
        
        # Parse AI response
        try:
            categorization_text = response.text.strip()
            if categorization_text.startswith("```"):
                categorization_text = categorization_text.split("```")[1]
                if categorization_text.startswith("json"):
                    categorization_text = categorization_text[4:]
            suggestion = json.loads(categorization_text)
        except Exception as e:
            # Fallback: suggest first category of matching type
            fallback_cat = next((c for c in categories if c.type == transaction.type), categories[0])
            suggestion = {
                "suggested_category_id": str(fallback_cat.id),
                "suggested_category_name": fallback_cat.name,
                "confidence": 50,
                "reasoning": "Default category suggestion",
                "alternatives": []
            }
        
        result = {
            "transaction_id": str(transaction.id),
            "transaction_description": transaction.description,
            "transaction_amount": float(transaction.amount),
            "current_category_id": str(transaction.category_id) if transaction.category_id else None,
            **suggestion
        }
        
        return success_response(result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to categorize transaction: {str(e)}"
        )


@router.post("/categorize-bulk")
async def categorize_bulk_transactions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Use AI to automatically categorize all uncategorized transactions."""
    
    try:
        # Get uncategorized transactions
        uncategorized = db.query(Transaction).filter(
            Transaction.user_id == current_user.id,
            Transaction.category_id == None
        ).limit(50).all()  # Limit to 50 to avoid timeout
        
        if not uncategorized:
            return success_response({
                "message": "No uncategorized transactions found",
                "categorized_count": 0,
                "transactions": []
            })
        
        # Get user's categories
        categories = db.query(Category).filter(
            Category.user_id == current_user.id
        ).all()
        
        if not categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No categories found. Create categories first."
            )
        
        # Prepare category list
        category_list = [
            {
                "id": str(cat.id),
                "name": cat.name,
                "type": cat.type,
                "icon": cat.icon
            }
            for cat in categories
        ]
        
        # Prepare transaction list
        transaction_list = [
            {
                "id": str(t.id),
                "amount": float(t.amount),
                "description": t.description or "No description",
                "type": t.type,
                "date": t.created_at.strftime("%Y-%m-%d")
            }
            for t in uncategorized[:20]  # Process first 20 in one batch
        ]
        
        # Build prompt for bulk categorization
        prompt = f"""Categorize these {len(transaction_list)} transactions into the most appropriate categories:

Transactions:
{json.dumps(transaction_list, indent=2)}

Available Categories:
{json.dumps(category_list, indent=2)}

For each transaction, determine the best category based on:
1. Transaction description
2. Amount patterns
3. Transaction type
4. Common spending patterns

Return ONLY valid JSON array (no markdown):
[
  {{
    "transaction_id": "uuid",
    "suggested_category_id": "uuid",
    "suggested_category_name": "Category Name",
    "confidence": 85,
    "reasoning": "Brief explanation"
  }}
]

Ensure every transaction gets a category suggestion."""

        response = model.generate_content(prompt)
        
        # Parse AI response
        try:
            bulk_text = response.text.strip()
            if bulk_text.startswith("```"):
                bulk_text = bulk_text.split("```")[1]
                if bulk_text.startswith("json"):
                    bulk_text = bulk_text[4:]
            suggestions = json.loads(bulk_text)
        except Exception as e:
            # Fallback: assign default categories
            suggestions = []
            for t in transaction_list:
                fallback_cat = next((c for c in categories if c.type == t["type"]), categories[0])
                suggestions.append({
                    "transaction_id": t["id"],
                    "suggested_category_id": str(fallback_cat.id),
                    "suggested_category_name": fallback_cat.name,
                    "confidence": 50,
                    "reasoning": "Default category"
                })
        
        # Apply categorizations
        categorized_transactions = []
        for suggestion in suggestions:
            transaction = db.query(Transaction).filter(
                Transaction.id == suggestion["transaction_id"],
                Transaction.user_id == current_user.id
            ).first()
            
            if transaction:
                transaction.category_id = suggestion["suggested_category_id"]
                categorized_transactions.append({
                    "transaction_id": str(transaction.id),
                    "description": transaction.description,
                    "amount": float(transaction.amount),
                    "category_name": suggestion["suggested_category_name"],
                    "confidence": suggestion["confidence"],
                    "reasoning": suggestion["reasoning"]
                })
        
        db.commit()
        
        result = {
            "message": f"Successfully categorized {len(categorized_transactions)} transactions",
            "categorized_count": len(categorized_transactions),
            "transactions": categorized_transactions
        }
        
        return success_response(result)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to categorize transactions: {str(e)}"
        )
