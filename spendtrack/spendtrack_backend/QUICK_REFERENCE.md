# SpendTrack Backend - Quick Reference

## 🚀 Quick Commands

```bash
# Setup (first time only)
./setup.sh

# Start server
./run.sh

# Test API
python test_endpoints.py

# Activate venv manually
source venv/bin/activate
```

## 🔗 URLs

- **API Base**: http://localhost:8000/api/v1
- **Health**: http://localhost:8000/health
- **Docs**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc

## 🔑 Environment Variables

```bash
DATABASE_URL=postgresql://user:pass@localhost:5432/spendtrack
SECRET_KEY=your-secret-key-here
OPENAI_API_KEY=sk-...
CORS_ORIGINS=http://localhost:19006,http://192.168.1.198:19006
```

## 📡 API Endpoints

### Auth
```
POST   /auth/register       # Register user
POST   /auth/login          # Login
POST   /auth/social-login   # Google/Apple login
POST   /auth/refresh        # Refresh token
POST   /auth/logout         # Logout
```

### Users
```
GET    /users/me            # Get profile
PUT    /users/me            # Update profile
```

### Transactions
```
GET    /transactions        # List (with filters)
POST   /transactions        # Create
GET    /transactions/{id}   # Get one
PUT    /transactions/{id}   # Update
DELETE /transactions/{id}   # Delete
```

### Categories
```
GET    /categories          # List
POST   /categories          # Create
PUT    /categories/{id}     # Update
DELETE /categories/{id}     # Delete
```

### Savings Goals
```
GET    /savings-goals       # List
POST   /savings-goals       # Create
PUT    /savings-goals/{id}  # Update
DELETE /savings-goals/{id}  # Delete
```

### Wallet
```
GET    /wallet/balance      # Get balance
POST   /wallet/income       # Add income
```

### AI
```
POST   /ai/chat             # Chat with AI
GET    /ai/daily-digest     # Get daily insights
```

## 🔐 Authentication

```bash
# 1. Register/Login to get token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"pass123"}'

# 2. Use token in requests
curl -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 📦 Response Format

**Success:**
```json
{
  "data": {
    // Your data here
  }
}
```

**Error:**
```json
{
  "detail": "Error message"
}
```

## 🔍 Transaction Filters

```bash
# By type
GET /transactions?type=expense

# By category
GET /transactions?category_id=uuid

# By date range
GET /transactions?start_date=2024-01-01&end_date=2024-01-31

# Pagination
GET /transactions?skip=0&limit=20
```

## 🗄️ Database Models

- **User** - User accounts
- **Transaction** - All transactions
- **Expense** - Expense details
- **Income** - Income details
- **Category** - Spending categories
- **SavingGoal** - Savings targets
- **AIInsight** - AI insights
- **Alert** - Notifications
- **RefreshToken** - JWT tokens

## 🛠️ Troubleshooting

### Server won't start
```bash
# Check venv is activated
source venv/bin/activate

# Check dependencies
pip install -r requirements.txt

# Check .env file exists
ls -la .env
```

### Database connection fails
```bash
# Test PostgreSQL
psql -U edson -h 127.0.0.1 -p 5432 -d spendtrack

# Check DATABASE_URL in .env
cat .env | grep DATABASE_URL
```

### CORS errors
```bash
# Check CORS_ORIGINS in .env
cat .env | grep CORS_ORIGINS

# Should be comma-separated, no spaces
CORS_ORIGINS=http://localhost:19006,http://192.168.1.198:19006
```

## 📝 Common Tasks

### Create a new user
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "new@example.com",
    "password": "SecurePass123!",
    "full_name": "New User"
  }'
```

### Create a transaction
```bash
curl -X POST http://localhost:8000/api/v1/transactions \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category_id": "uuid",
    "amount": 50.00,
    "description": "Lunch",
    "date": "2024-01-15T12:00:00",
    "type": "expense"
  }'
```

### Get wallet balance
```bash
curl -X GET http://localhost:8000/api/v1/wallet/balance \
  -H "Authorization: Bearer TOKEN"
```

## 📚 Documentation Files

- **README.md** - Main docs
- **API_DOCUMENTATION.md** - Full API reference
- **SETUP_GUIDE.md** - Setup instructions
- **QUICK_START.md** - Quick start
- **DEPLOYMENT_CHECKLIST.md** - Deployment guide
- **COMPLETION_REPORT.md** - Project summary
- **QUICK_REFERENCE.md** - This file

## 🎯 File Structure

```
spendtrack_backend/
├── app/
│   ├── core/          # Config, DB, Security
│   ├── models/        # Database models
│   ├── routers/       # API endpoints
│   ├── schemas/       # Pydantic schemas
│   └── main.py        # FastAPI app
├── .env               # Environment config
├── requirements.txt   # Dependencies
├── setup.sh          # Setup script
├── run.sh            # Run script
└── test_endpoints.py # Test script
```

## 💡 Tips

- Use Swagger UI for interactive testing
- Check server logs for errors
- Run test_endpoints.py after changes
- Keep .env file secure (never commit)
- Use virtual environment always

## 🔢 Status Codes

- **200** - Success
- **201** - Created
- **400** - Bad Request
- **401** - Unauthorized
- **404** - Not Found
- **422** - Validation Error
- **500** - Server Error

## 🎨 Example Requests

### Register
```json
POST /auth/register
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "full_name": "John Doe"
}
```

### Create Category
```json
POST /categories
{
  "name": "Food",
  "icon": "🍔",
  "budget": 500.00
}
```

### Create Savings Goal
```json
POST /savings-goals
{
  "target_amount": 1000.00
}
```

### Chat with AI
```json
POST /ai/chat
{
  "messages": [
    {
      "role": "user",
      "content": "How can I save money?"
    }
  ]
}
```

---

**Need more details?** Check the full documentation files!
