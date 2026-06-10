# SpendTrack Backend Setup Guide

## Prerequisites

- Python 3.9 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)

## Step-by-Step Setup

### 1. Quick Setup (Recommended)

Run the automated setup script:

```bash
cd spendtrack_backend
./setup.sh
```

This script will:
- ✅ Create a Python virtual environment
- ✅ Install all required dependencies
- ✅ Create a `.env` configuration file

### 2. Configure Environment Variables

Edit the `.env` file and update these values:

```bash
# Database - Update with your PostgreSQL credentials
DATABASE_URL=postgresql://your_user:your_password@localhost:5432/spendtrack

# Security - Generate a secure key
SECRET_KEY=your-secret-key-here  # Run: openssl rand -hex 32

# OpenAI - Add your API key
OPENAI_API_KEY=your-openai-api-key-here

# CORS - Update with your mobile app URL
CORS_ORIGINS=http://localhost:19006,exp://YOUR_IP:8081
```

### 3. Database Setup

**If you have an existing SpendTrack database:**
- ✅ Skip this step - the models are already configured to work with your existing schema

**For new installations:**

```bash
# Create the database
createdb spendtrack

# Activate virtual environment
source venv/bin/activate

# Initialize tables
python init_db.py
```

### 4. Start the Server

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Start the server
./run.sh
```

The server will start at: http://localhost:8000

### 5. Test the API

Open your browser and visit:
- **API Documentation**: http://localhost:8000/api/v1/docs
- **Alternative Docs**: http://localhost:8000/api/v1/redoc

Try these endpoints:
1. Register a new user: `POST /api/v1/auth/register`
2. Login: `POST /api/v1/auth/login`
3. Get user profile: `GET /api/v1/users/me` (requires authentication)

## Troubleshooting

### Virtual Environment Issues

If `./setup.sh` fails, try manual setup:

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Database Connection Issues

1. Check PostgreSQL is running:
```bash
sudo systemctl status postgresql
```

2. Verify database exists:
```bash
psql -U your_user -l | grep spendtrack
```

3. Test connection:
```bash
psql -U your_user -d spendtrack -c "SELECT 1;"
```

### Port Already in Use

If port 8000 is already in use:

```bash
# Change port in .env file
PORT=8001

# Or specify when running
uvicorn app.main:app --port 8001 --reload
```

### Module Not Found Errors

Make sure virtual environment is activated:

```bash
source venv/bin/activate
pip list  # Should show all installed packages
```

## Development Workflow

### Activating Virtual Environment

Always activate before working:
```bash
cd spendtrack_backend
source venv/bin/activate
```

### Installing New Dependencies

```bash
pip install package-name
pip freeze > requirements.txt  # Update requirements
```

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
flake8 app/
```

## Next Steps

Once the server is running:

1. ✅ Test authentication endpoints
2. ✅ Connect your mobile app
3. ✅ Implement remaining endpoints (transactions, categories, etc.)
4. ✅ Add tests
5. ✅ Deploy to production

## Support

For issues or questions:
- Check the main README.md
- Review API documentation at /api/v1/docs
- Check server logs for error messages
