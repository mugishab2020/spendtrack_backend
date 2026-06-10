# SpendTrack API Documentation Access

## 📚 Interactive API Documentation

The backend provides **three ways** to explore and test the API:

### 1. Swagger UI (Recommended) 🎯
**URL:** http://192.168.1.69:8000/api/v1/docs

**Features:**
- ✅ Interactive API testing
- ✅ Try out endpoints directly from browser
- ✅ See request/response examples
- ✅ View all parameters and schemas
- ✅ Test authentication with JWT tokens

**How to use:**
1. Open http://192.168.1.69:8000/api/v1/docs in your browser
2. Click on any endpoint to expand it
3. Click "Try it out" button
4. Fill in parameters
5. Click "Execute" to test the endpoint
6. See the response below

**For authenticated endpoints:**
1. First, call `/auth/login` or `/auth/register` to get a token
2. Copy the `access_token` from the response
3. Click the "Authorize" button at the top
4. Enter: `Bearer YOUR_ACCESS_TOKEN`
5. Click "Authorize"
6. Now you can test protected endpoints!

---

### 2. ReDoc (Alternative Documentation) 📖
**URL:** http://192.168.1.69:8000/api/v1/redoc

**Features:**
- ✅ Clean, readable documentation
- ✅ Better for reading and understanding
- ✅ Three-column layout
- ✅ Code samples in multiple languages
- ✅ Searchable

**Best for:**
- Reading API documentation
- Understanding request/response formats
- Sharing with team members
- Generating client code

---

### 3. OpenAPI JSON Schema 🔧
**URL:** http://192.168.1.69:8000/api/v1/openapi.json

**Features:**
- ✅ Machine-readable API specification
- ✅ OpenAPI 3.0 format
- ✅ Can be imported into tools like Postman, Insomnia
- ✅ Used for code generation

**Best for:**
- Importing into API testing tools
- Generating client SDKs
- API validation
- CI/CD integration

---

## 🚀 Quick Start Examples

### Example 1: Register a New User
```bash
curl -X POST "http://192.168.1.69:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "phone_number": "+250788123456",
    "password": "SecurePass123",
    "confirm_password": "SecurePass123"
  }'
```

### Example 2: Login
```bash
curl -X POST "http://192.168.1.69:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123"
  }'
```

### Example 3: Get Transactions (Authenticated)
```bash
curl -X GET "http://192.168.1.69:8000/api/v1/transactions?month=5&year=2026&limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Example 4: Create Transaction
```bash
curl -X POST "http://192.168.1.69:8000/api/v1/transactions" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category_id": "CATEGORY_UUID",
    "amount": 5000,
    "description": "Groceries",
    "month": 5,
    "year": 2026
  }'
```

---

## 📊 Available Endpoints

### Authentication (3 endpoints)
- POST `/api/v1/auth/register` - Register new user
- POST `/api/v1/auth/login` - Login user
- POST `/api/v1/auth/logout` - Logout user

### Users (1 endpoint)
- GET `/api/v1/users/me` - Get current user profile

### Transactions (5 endpoints)
- GET `/api/v1/transactions` - List transactions (with filters)
- GET `/api/v1/transactions/{id}` - Get single transaction
- POST `/api/v1/transactions` - Create transaction
- PUT `/api/v1/transactions/{id}` - Update transaction
- DELETE `/api/v1/transactions/{id}` - Delete transaction

### Categories (4 endpoints)
- GET `/api/v1/categories` - List categories
- POST `/api/v1/categories` - Create category
- PUT `/api/v1/categories/{id}` - Update category
- DELETE `/api/v1/categories/{id}` - Delete category

### Savings Goals (4 endpoints)
- GET `/api/v1/savings-goals` - List savings goals
- POST `/api/v1/savings-goals` - Create savings goal
- PUT `/api/v1/savings-goals/{id}` - Update savings goal
- DELETE `/api/v1/savings-goals/{id}` - Delete savings goal

### Wallet (2 endpoints)
- GET `/api/v1/wallet/balance` - Get wallet balance
- POST `/api/v1/wallet/income` - Add income

### AI (8 endpoints)
- POST `/api/v1/ai/chat` - Chat with AI advisor
- GET `/api/v1/ai/daily-digest` - Get daily digest
- GET `/api/v1/ai/insights` - Get monthly insights
- GET `/api/v1/ai/plan` - Get spending plan
- GET `/api/v1/ai/optimize` - Get optimization suggestions
- GET `/api/v1/ai/lifestyle-plan` - Get lifestyle plan
- POST `/api/v1/ai/distribute-funds` - Auto-distribute funds
- GET `/api/v1/ai/live-analysis` - Get live analysis

---

## 🔐 Authentication

All endpoints except `/auth/register`, `/auth/login`, and `/auth/social-login` require authentication.

**How to authenticate:**
1. Get an access token by calling `/auth/login` or `/auth/register`
2. Include the token in the `Authorization` header:
   ```
   Authorization: Bearer YOUR_ACCESS_TOKEN
   ```

**Token expiry:**
- Access tokens expire after 60 minutes
- Refresh tokens expire after 30 days
- Use `/auth/refresh` to get a new access token

---

## 📝 Response Format

All successful responses are wrapped in a `data` object:

```json
{
  "data": {
    // Your actual response data here
  }
}
```

**Example:**
```json
{
  "data": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "Food",
    "icon": "utensils",
    "type": "expense",
    "cap_amount": 50000
  }
}
```

---

## 🛠️ Testing Tools

### Recommended Tools:
1. **Swagger UI** (built-in) - http://192.168.1.69:8000/api/v1/docs
2. **Postman** - Import OpenAPI spec from http://192.168.1.69:8000/api/v1/openapi.json
3. **Insomnia** - Import OpenAPI spec
4. **curl** - Command line testing
5. **HTTPie** - User-friendly command line tool

---

## 🌐 Base URLs

- **Development:** http://192.168.1.69:8000/api/v1
- **Documentation:** http://192.168.1.69:8000/api/v1/docs
- **Health Check:** http://192.168.1.69:8000/health

---

## 💡 Tips

1. **Use Swagger UI for quick testing** - It's the fastest way to test endpoints
2. **Check the schemas** - Click on "Schemas" at the bottom of Swagger UI to see all data models
3. **Use the "Authorize" button** - Makes testing authenticated endpoints much easier
4. **Export to Postman** - Download the OpenAPI spec and import into Postman for advanced testing
5. **Check response examples** - Each endpoint shows example responses in the docs

---

## 🐛 Troubleshooting

### Can't access docs?
- Make sure the server is running: `ps aux | grep uvicorn`
- Check the URL: http://192.168.1.69:8000/api/v1/docs
- Try the health check: http://192.168.1.69:8000/health

### Authentication not working?
- Make sure you're using `Bearer` prefix: `Authorization: Bearer YOUR_TOKEN`
- Check if token is expired (60 minutes)
- Use `/auth/refresh` to get a new token

### Getting 422 errors?
- Check the request body format in Swagger UI
- Make sure all required fields are provided
- Verify data types match the schema

---

## 📞 Support

For issues or questions:
1. Check the Swagger UI documentation
2. Review the TROUBLESHOOTING.md file
3. Check the BACKEND_STATUS.md for current status
4. Review the ENDPOINT_COMPATIBILITY_REPORT.md for mobile app integration

---

**Happy Testing! 🚀**
