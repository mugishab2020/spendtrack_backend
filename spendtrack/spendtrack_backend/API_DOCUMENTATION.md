# SpendTrack API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
Most endpoints require JWT authentication. Include the access token in the Authorization header:
```
Authorization: Bearer <access_token>
```

---

## Authentication Endpoints

### POST /auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "data": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "token_type": "bearer",
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "full_name": "John Doe"
    }
  }
}
```

### POST /auth/login
Login with email and password.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response:** Same as register

### POST /auth/social-login
Login with Google or Apple.

**Request Body:**
```json
{
  "provider": "google",
  "social_id": "google_user_id_123",
  "email": "user@example.com",
  "full_name": "John Doe"
}
```

**Response:** Same as register

### POST /auth/refresh
Refresh access token using refresh token.

**Request Body:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response:**
```json
{
  "data": {
    "access_token": "new_access_token",
    "token_type": "bearer"
  }
}
```

### POST /auth/logout
Logout and invalidate refresh token.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "message": "Logged out successfully"
  }
}
```

---

## User Endpoints

### GET /users/me
Get current user profile.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "id": "uuid",
    "email": "user@example.com",
    "full_name": "John Doe",
    "phone": "+1234567890",
    "address": "123 Main St",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00"
  }
}
```

### PUT /users/me
Update current user profile.

**Headers:** Requires Authorization

**Request Body:**
```json
{
  "full_name": "Jane Doe",
  "phone": "+1234567890",
  "address": "456 Oak Ave"
}
```

**Response:** Same as GET /users/me

---

## Transaction Endpoints

### GET /transactions
Get all transactions with optional filters.

**Headers:** Requires Authorization

**Query Parameters:**
- `type` (optional): "income" or "expense"
- `category_id` (optional): UUID of category
- `start_date` (optional): ISO date string
- `end_date` (optional): ISO date string
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Pagination limit (default: 100)

**Response:**
```json
{
  "data": [
    {
      "id": "uuid",
      "expense_id": "uuid",
      "user_id": "uuid",
      "category_id": "uuid",
      "amount": 50.00,
      "description": "Grocery shopping",
      "date": "2024-01-15T10:30:00",
      "type": "expense",
      "source": "manual",
      "status": "completed",
      "created_at": "2024-01-15T10:30:00"
    }
  ]
}
```

### GET /transactions/{id}
Get a specific transaction.

**Headers:** Requires Authorization

**Response:** Same as single transaction object

### POST /transactions
Create a new transaction.

**Headers:** Requires Authorization

**Request Body:**
```json
{
  "category_id": "uuid",
  "amount": 50.00,
  "description": "Grocery shopping",
  "date": "2024-01-15T10:30:00",
  "type": "expense"
}
```

**Response:** Same as single transaction object

### PUT /transactions/{id}
Update a transaction.

**Headers:** Requires Authorization

**Request Body:** Same as POST (all fields optional)

**Response:** Same as single transaction object

### DELETE /transactions/{id}
Delete a transaction.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "message": "Transaction deleted successfully"
  }
}
```

---

## Category Endpoints

### GET /categories
Get all categories.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": [
    {
      "id": "uuid",
      "user_id": "uuid",
      "name": "Food",
      "icon": "🍔",
      "budget": 500.00,
      "created_at": "2024-01-01T00:00:00"
    }
  ]
}
```

### POST /categories
Create a new category.

**Headers:** Requires Authorization

**Request Body:**
```json
{
  "name": "Food",
  "icon": "🍔",
  "budget": 500.00
}
```

**Response:** Same as single category object

### PUT /categories/{id}
Update a category.

**Headers:** Requires Authorization

**Request Body:** Same as POST (all fields optional)

**Response:** Same as single category object

### DELETE /categories/{id}
Delete a category.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "message": "Category deleted successfully"
  }
}
```

---

## Savings Goals Endpoints

### GET /savings-goals
Get all savings goals.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": [
    {
      "id": "uuid",
      "user_id": "uuid",
      "target_amount": 1000.00,
      "current_amount": 250.00,
      "target_percentage": 25.0,
      "created_at": "2024-01-01T00:00:00"
    }
  ]
}
```

### POST /savings-goals
Create a new savings goal.

**Headers:** Requires Authorization

**Request Body:**
```json
{
  "target_amount": 1000.00
}
```

**Response:** Same as single savings goal object

### PUT /savings-goals/{id}
Update a savings goal.

**Headers:** Requires Authorization

**Request Body:**
```json
{
  "target_amount": 1500.00
}
```

**Response:** Same as single savings goal object

### DELETE /savings-goals/{id}
Delete a savings goal.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "message": "Saving goal deleted successfully"
  }
}
```

---

## Wallet Endpoints

### GET /wallet/balance
Get wallet balance summary.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "balance": 1500.00,
    "total_income": 5000.00,
    "total_expenses": 3500.00,
    "month": 1,
    "year": 2024
  }
}
```

### POST /wallet/income
Record income transaction.

**Headers:** Requires Authorization

**Request Body:**
```json
{
  "amount": 1000.00,
  "source": "Salary",
  "description": "Monthly salary",
  "date": "2024-01-01T00:00:00"
}
```

**Response:** Same as transaction object

---

## AI Endpoints

### POST /ai/chat
Chat with AI financial advisor powered by Google Gemini.

**Headers:** Requires Authorization

**Request Body:**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "How can I save more money?"
    }
  ]
}
```

**Response:**
```json
{
  "data": {
    "reply": "Based on your spending patterns, here are some tips..."
  }
}
```

### GET /ai/daily-digest
Get daily spending digest with insights.

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "title": "📊 Daily Spending Update",
    "body": "Today you spent $50.00. This month's total: $1,200.00.",
    "level": "info"
  }
}
```

**Levels:**
- `info`: Normal spending
- `warning`: Approaching limits
- `danger`: Exceeded limits
- `success`: Goals achieved

### GET /ai/insights
Get AI-powered financial insights for a specific month.

**Headers:** Requires Authorization

**Query Parameters:**
- `month` (required): Month number (1-12)
- `year` (required): Year (e.g., 2024)

**Response:**
```json
{
  "data": {
    "insights": [
      {
        "title": "Overspending Alert",
        "body": "You spent 120% of your Food budget this month...",
        "icon": "warning",
        "color": "#F59E0B"
      }
    ],
    "month": "January 2024"
  }
}
```

### GET /ai/plan
Generate AI spending plan for upcoming month.

**Headers:** Requires Authorization

**Query Parameters:**
- `month` (required): Month number (1-12)
- `year` (required): Year (e.g., 2024)

**Response:**
```json
{
  "data": {
    "plan": [
      {
        "section": "Income",
        "title": "Expected Income",
        "body": "Based on your history, expect $3,000 this month",
        "icon": "money",
        "color": "#10B981"
      }
    ],
    "projected_income": 3000.00,
    "avg_savings_rate": 25.5
  }
}
```

### GET /ai/optimize
Get spending optimization recommendations.

**Headers:** Requires Authorization

**Query Parameters:**
- `month` (required): Month number (1-12)
- `year` (required): Year (e.g., 2024)

**Response:**
```json
{
  "data": {
    "summary": {
      "potential_monthly_saving": 250.00,
      "potential_annual_saving": 3000.00
    },
    "currency": "USD",
    "categories": [
      {
        "name": "Food",
        "icon": "cutlery",
        "avg_monthly_spend": 500.00,
        "income_share": 16.7,
        "necessity_score": 85,
        "necessity_label": "Essential",
        "badge": "🔴",
        "color": "#EF4444",
        "advice": "Essential spending, but consider meal planning",
        "potential_saving": 50.00
      }
    ]
  }
}
```

### GET /ai/lifestyle-plan
Generate lifestyle budget plan with daily allowances.

**Headers:** Requires Authorization

**Query Parameters:**
- `month` (required): Month number (1-12)
- `year` (required): Year (e.g., 2024)

**Response:**
```json
{
  "data": {
    "income": 3000.00,
    "saving_goal": 600.00,
    "spendable": 2400.00,
    "currency": "USD",
    "ai_tips": "You're doing great! Focus on maintaining your 20% savings rate.",
    "tiers": [
      {
        "category": "Food & Dining",
        "budget": 600.00,
        "actual": 450.00,
        "status": "Under budget by $150",
        "tip": "Great job! You have $5/day extra for treats"
      }
    ]
  }
}
```

### POST /ai/distribute-funds
Automatically distribute income across categories using AI.

**Headers:** Requires Authorization

**Request Body:** None (uses current month's income)

**Response:**
```json
{
  "data": {
    "message": "Funds distributed successfully",
    "total_income": 3000.00,
    "saving_amount": 600.00,
    "spendable": 2400.00,
    "categories": [
      {
        "id": "uuid",
        "name": "Food",
        "budget": 600.00,
        "reasoning": "Essential category, allocated 25% based on typical needs"
      }
    ]
  }
}
```

### GET /ai/live-analysis
Get real-time AI analysis with live insights (no query parameters needed).

**Headers:** Requires Authorization

**Response:**
```json
{
  "data": {
    "status": "on_track",
    "status_color": "#10B981",
    "headline": "You're on track with your spending this month",
    "insights": [
      {
        "type": "spending_velocity",
        "title": "Spending Pace",
        "message": "Your daily average is $45.50. At this rate, you'll spend $1,365 by month-end.",
        "severity": "info",
        "icon": "tachometer",
        "color": "#3B82F6"
      },
      {
        "type": "category_alert",
        "title": "Food Budget Alert",
        "message": "You've used 85% of your Food budget with 10 days remaining",
        "severity": "warning",
        "icon": "exclamation-triangle",
        "color": "#F59E0B"
      },
      {
        "type": "savings_progress",
        "title": "Savings on Track",
        "message": "You've saved $450 of your $600 goal (75%)",
        "severity": "info",
        "icon": "piggy-bank",
        "color": "#10B981"
      },
      {
        "type": "recommendation",
        "title": "Reduce Dining Out",
        "message": "Consider cooking at home more to stay within your Food budget",
        "severity": "info",
        "icon": "lightbulb-o",
        "color": "#8B5CF6"
      }
    ],
    "metrics": {
      "burn_rate": "$45.50/day",
      "runway": "10 days remaining",
      "efficiency_score": 75
    },
    "alerts": [
      {
        "category": "Food",
        "message": "85% of budget used",
        "action": "Reduce spending by $50 to stay on track"
      }
    ],
    "quick_actions": [
      "Review today's expenses",
      "Check Food category transactions",
      "Adjust remaining budget"
    ],
    "data": {
      "timestamp": "2024-01-20T14:30:00",
      "month_income": 3000.00,
      "month_expenses": 910.00,
      "today_expenses": 45.50,
      "week_expenses": 318.50,
      "current_saved": 2090.00,
      "saving_target": 600.00,
      "daily_average": 45.50,
      "projected_month_end": 1365.00,
      "days_remaining": 10
    }
  }
}
```

**Status Values:**
- `excellent`: Exceeding savings goals
- `on_track`: Normal spending, on target
- `warning`: Approaching budget limits
- `critical`: Over budget or at risk

**Insight Types:**
- `spending_velocity`: Analysis of spending rate
- `category_alert`: Category-specific warnings
- `savings_progress`: Savings goal updates
- `recommendation`: Actionable suggestions

**Severity Levels:**
- `info`: Informational
- `warning`: Needs attention
- `critical`: Urgent action required

---

## Error Responses

All endpoints may return error responses in this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation error)
- `401`: Unauthorized (missing or invalid token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found
- `422`: Unprocessable Entity (validation error)
- `500`: Internal Server Error

---

## Testing

### Using curl

**Register:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!","full_name":"Test User"}'
```

**Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!"}'
```

**Get transactions:**
```bash
curl -X GET http://localhost:8000/api/v1/transactions \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Using the test script

```bash
cd spendtrack_backend
python test_endpoints.py
```

---

## Interactive API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc
