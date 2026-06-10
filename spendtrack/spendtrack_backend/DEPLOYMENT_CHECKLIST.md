# SpendTrack Backend Deployment Checklist

## Pre-Deployment Checklist

### 1. Environment Setup ✓
- [ ] Python 3.9+ installed
- [ ] PostgreSQL 12+ installed and running
- [ ] Virtual environment created (`./setup.sh`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)

### 2. Configuration ✓
- [ ] `.env` file created from `.env.example`
- [ ] `DATABASE_URL` configured correctly
- [ ] `SECRET_KEY` generated (use `openssl rand -hex 32`)
- [ ] `OPENAI_API_KEY` added (for AI features)
- [ ] `CORS_ORIGINS` configured for your mobile app

### 3. Database ✓
- [ ] PostgreSQL database exists
- [ ] Database connection works
- [ ] Tables exist (users, transactions, categories, etc.)
- [ ] Can query database successfully

### 4. Server Startup ✓
- [ ] Virtual environment activated
- [ ] Server starts without errors (`./run.sh`)
- [ ] Server accessible at http://localhost:8000
- [ ] Health check works: http://localhost:8000/health
- [ ] API docs accessible: http://localhost:8000/api/v1/docs

### 5. API Testing ✓
- [ ] Run test script: `python test_endpoints.py`
- [ ] User registration works
- [ ] User login works
- [ ] Protected endpoints require authentication
- [ ] All CRUD operations work

## Endpoint Verification

### Authentication Endpoints
- [ ] POST /auth/register - Creates new user
- [ ] POST /auth/login - Returns access token
- [ ] POST /auth/social-login - Works with Google/Apple
- [ ] POST /auth/refresh - Refreshes token
- [ ] POST /auth/logout - Revokes token

### User Endpoints
- [ ] GET /users/me - Returns current user
- [ ] PUT /users/me - Updates user profile

### Transaction Endpoints
- [ ] GET /transactions - Lists transactions
- [ ] POST /transactions - Creates transaction
- [ ] GET /transactions/{id} - Gets specific transaction
- [ ] PUT /transactions/{id} - Updates transaction
- [ ] DELETE /transactions/{id} - Deletes transaction
- [ ] Filtering by type works
- [ ] Filtering by category works
- [ ] Date range filtering works
- [ ] Pagination works

### Category Endpoints
- [ ] GET /categories - Lists categories
- [ ] POST /categories - Creates category
- [ ] PUT /categories/{id} - Updates category
- [ ] DELETE /categories/{id} - Deletes category

### Savings Goals Endpoints
- [ ] GET /savings-goals - Lists goals
- [ ] POST /savings-goals - Creates goal
- [ ] PUT /savings-goals/{id} - Updates goal
- [ ] DELETE /savings-goals/{id} - Deletes goal

### Wallet Endpoints
- [ ] GET /wallet/balance - Returns balance summary
- [ ] POST /wallet/income - Records income

### AI Endpoints
- [ ] POST /ai/chat - Returns AI response
- [ ] GET /ai/daily-digest - Returns daily digest

## Mobile App Integration

### Connection Test
- [ ] Mobile app can reach backend
- [ ] CORS allows mobile app origin
- [ ] Authentication flow works end-to-end
- [ ] All API calls return expected format

### Response Format
- [ ] All responses wrapped in `{"data": {...}}`
- [ ] Transactions include `expense_id` field
- [ ] Error responses include `detail` field
- [ ] Status codes are correct

## Security Checklist

### Authentication
- [ ] Passwords are hashed (bcrypt)
- [ ] JWT tokens are signed correctly
- [ ] Token expiration works
- [ ] Refresh tokens are one-time use
- [ ] Logout revokes refresh tokens

### Authorization
- [ ] Protected endpoints require valid token
- [ ] Users can only access their own data
- [ ] Invalid tokens are rejected
- [ ] Expired tokens are rejected

### CORS
- [ ] Only allowed origins can access API
- [ ] Credentials are handled correctly
- [ ] Preflight requests work

## Performance Checklist

### Database
- [ ] Database queries are optimized
- [ ] Indexes exist on foreign keys
- [ ] Connection pooling is configured
- [ ] No N+1 query problems

### API
- [ ] Response times are acceptable (<500ms)
- [ ] Pagination limits prevent large responses
- [ ] No memory leaks
- [ ] Server handles concurrent requests

## Production Readiness

### Required for Production
- [ ] Use production WSGI server (Gunicorn)
- [ ] Set up SSL/TLS certificates
- [ ] Configure proper logging
- [ ] Set up error monitoring (Sentry)
- [ ] Implement rate limiting
- [ ] Set up database backups
- [ ] Configure firewall rules
- [ ] Use environment-specific configs
- [ ] Set DEBUG=False
- [ ] Use strong SECRET_KEY

### Recommended for Production
- [ ] Set up CI/CD pipeline
- [ ] Add health check monitoring
- [ ] Configure log rotation
- [ ] Set up database migrations (Alembic)
- [ ] Add request/response logging
- [ ] Implement API versioning
- [ ] Add request validation
- [ ] Set up load balancing
- [ ] Configure auto-scaling
- [ ] Add performance monitoring

## Troubleshooting

### Server Won't Start
1. Check virtual environment is activated
2. Verify all dependencies installed
3. Check .env file exists and is valid
4. Verify database connection string
5. Check port 8000 is not in use

### Database Connection Fails
1. Verify PostgreSQL is running
2. Check DATABASE_URL format
3. Verify database exists
4. Check user permissions
5. Test connection with psql

### Authentication Fails
1. Verify SECRET_KEY is set
2. Check token expiration settings
3. Verify password hashing works
4. Check user exists in database
5. Verify token format in Authorization header

### CORS Errors
1. Check CORS_ORIGINS includes mobile app URL
2. Verify format is comma-separated string
3. Check mobile app sends correct Origin header
4. Verify credentials are included

### AI Features Don't Work
1. Verify OPENAI_API_KEY is set
2. Check API key is valid
3. Verify OpenAI API is accessible
4. Check rate limits not exceeded
5. Review error messages in logs

## Testing Commands

### Quick Test
```bash
# Health check
curl http://localhost:8000/health

# Run test script
python test_endpoints.py
```

### Manual Testing
```bash
# Register user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!","full_name":"Test User"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!"}'

# Get user (replace TOKEN)
curl -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer TOKEN"
```

## Deployment Steps

### Development
1. Run `./setup.sh`
2. Update `.env` file
3. Run `./run.sh`
4. Test with `python test_endpoints.py`

### Production
1. Set up production server
2. Install dependencies
3. Configure environment variables
4. Set up database
5. Configure WSGI server (Gunicorn)
6. Set up reverse proxy (Nginx)
7. Configure SSL/TLS
8. Set up monitoring
9. Deploy application
10. Run smoke tests

## Support

If you encounter issues:
1. Check this checklist
2. Review API_DOCUMENTATION.md
3. Check SETUP_GUIDE.md
4. Review server logs
5. Run test_endpoints.py
6. Check database connectivity

## Version

**Checklist Version**: 1.0.0
**Last Updated**: 2024-01-15
