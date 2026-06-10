# Quick Start - SpendTrack Backend

## 🚀 Get Started in 3 Steps

### 1️⃣ Setup
```bash
cd spendtrack_backend
./setup.sh
```

### 2️⃣ Configure
Edit `.env` file:
- Update `DATABASE_URL` with your PostgreSQL credentials
- Generate `SECRET_KEY`: `openssl rand -hex 32`
- Add your `OPENAI_API_KEY`

### 3️⃣ Run
```bash
source venv/bin/activate
./run.sh
```

Visit: http://localhost:8000/api/v1/docs

---

## 📝 Common Commands

```bash
# Activate virtual environment
source venv/bin/activate

# Start server
./run.sh

# Install new package
pip install package-name

# Run tests
pytest

# Format code
black app/
```

---

## 🔗 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/social-login` - Google/Apple login
- `POST /api/v1/auth/refresh` - Refresh token
- `POST /api/v1/auth/logout` - Logout

### User Profile
- `GET /api/v1/users/me` - Get current user
- `PUT /api/v1/users/me` - Update profile

---

## 🗄️ Database Tables

Your existing database has:
- `users` - User accounts
- `transactions` - All transactions (income/expense)
- `expenses` - Expense records
- `incomes` - Income records
- `categories` - Spending categories
- `savings_goals` - Savings targets
- `ai_insights` - AI-generated insights
- `alerts` - User notifications

---

## ✅ What's Working

- ✅ User registration & login
- ✅ Social authentication (Google/Apple)
- ✅ JWT token management
- ✅ User profile management
- ✅ Database models match existing schema

## 🚧 To Be Implemented

- Transactions CRUD endpoints
- Categories CRUD endpoints
- Expenses CRUD endpoints
- Incomes CRUD endpoints
- Savings goals CRUD endpoints
- Wallet balance endpoint
- AI chat endpoint
- Alerts management
- AI insights generation

---

## 🐛 Troubleshooting

**Virtual environment not activating?**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Database connection error?**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U edson -d spendtrack -c "SELECT 1;"
```

**Port 8000 already in use?**
```bash
# Change port in .env
PORT=8001
```

---

## 📚 Documentation

- Full setup guide: `SETUP_GUIDE.md`
- API docs: http://localhost:8000/api/v1/docs
- Main README: `README.md`
