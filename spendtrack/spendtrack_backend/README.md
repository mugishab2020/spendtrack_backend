# SpendTrack Backend API

FastAPI backend for the SpendTrack mobile application.

## Features

- JWT-based authentication with refresh tokens
- User registration and login (email/password and social)
- Transaction management with filtering and pagination
- Category management with budget caps
- Savings goals tracking
- Wallet balance calculations
- **AI-powered features using Google Gemini:**
  - Intelligent chat assistant with financial context
  - Daily spending digest with insights
  - Monthly financial insights and analysis
  - AI-generated spending plans
  - Spending optimization recommendations
  - Lifestyle budget planning with daily allowances
  - Automatic fund distribution across categories

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL 12+
- pip or poetry

### Quick Setup

Run the setup script (recommended):
```bash
cd spendtrack_backend
./setup.sh
```

This will:
- Create a virtual environment
- Install all dependencies
- Create a `.env` file from the template

### Manual Installation

If you prefer to set up manually:

1. Navigate to the backend directory:
```bash
cd spendtrack_backend
```

2. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file:
```bash
cp .env.example .env
```

5. Update the `.env` file with your configuration:
   - Set `DATABASE_URL` to your PostgreSQL connection string
   - Generate a secure `SECRET_KEY` (use `openssl rand -hex 32`)
   - Add your `OPENAI_API_KEY`
   - Configure `CORS_ORIGINS` for your mobile app

### Database Setup

**Note:** If you already have an existing SpendTrack database, skip this section. The models are configured to work with your existing schema.

For new installations:

1. Create the PostgreSQL database:
```bash
createdb spendtrack
```

2. Initialize the database tables:
```bash
python init_db.py
```

### Running the Server

**Make sure your virtual environment is activated first:**
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Development mode with auto-reload:
```bash
./run.sh
```

Or manually:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login with email/password
- `POST /api/v1/auth/social-login` - Login with Google/Apple
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/logout` - Logout and revoke refresh token

### Users
- `GET /api/v1/users/me` - Get current user profile
- `PUT /api/v1/users/me` - Update user profile

### Transactions
- `GET /api/v1/transactions` - List transactions (with filters)
- `POST /api/v1/transactions` - Create transaction
- `GET /api/v1/transactions/{id}` - Get transaction by ID
- `PUT /api/v1/transactions/{id}` - Update transaction
- `DELETE /api/v1/transactions/{id}` - Delete transaction

### Categories
- `GET /api/v1/categories` - List categories
- `POST /api/v1/categories` - Create category
- `PUT /api/v1/categories/{id}` - Update category
- `DELETE /api/v1/categories/{id}` - Delete category

### Savings Goals
- `GET /api/v1/savings-goals` - List savings goals
- `POST /api/v1/savings-goals` - Create savings goal
- `PUT /api/v1/savings-goals/{id}` - Update savings goal
- `DELETE /api/v1/savings-goals/{id}` - Delete savings goal

### Wallet
- `GET /api/v1/wallet/balance` - Get wallet balance summary
- `POST /api/v1/wallet/income` - Add income transaction

### AI
- `POST /api/v1/ai/chat` - Chat with AI financial advisor (Gemini-powered)
- `GET /api/v1/ai/daily-digest` - Get daily spending digest with insights
- `GET /api/v1/ai/insights` - Get AI-powered financial insights for a month
- `GET /api/v1/ai/plan` - Generate AI spending plan for upcoming month
- `GET /api/v1/ai/optimize` - Get spending optimization recommendations
- `GET /api/v1/ai/lifestyle-plan` - Generate lifestyle budget with daily allowances
- `POST /api/v1/ai/distribute-funds` - Automatically distribute income across categories
- `GET /api/v1/ai/live-analysis` - Get real-time AI analysis with live insights

## Response Format

All successful responses follow this format:
```json
{
  "data": {
    // Response data here
  }
}
```

Error responses:
```json
{
  "detail": "Error message"
}
```

## Testing

### Quick API Test

Test all endpoints with the provided script:
```bash
python test_endpoints.py
```

This will test:
- Health check
- User registration/login
- All authenticated endpoints

### Full Test Suite

Run tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app tests/
```

### Manual Testing

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for detailed endpoint documentation and curl examples.

## Development

Format code:
```bash
black app/
```

Lint code:
```bash
flake8 app/
```

Type checking:
```bash
mypy app/
```

## License

MIT
