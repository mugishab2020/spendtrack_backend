# SpendTrack Backend Troubleshooting Guide

## Mobile App Cannot Connect to Backend

### Quick Checklist

1. **✅ Backend is running**
   ```bash
   curl http://localhost:8000/health
   # Should return: {"status":"healthy"}
   ```

2. **✅ Backend is accessible from network**
   ```bash
   curl http://192.168.1.69:8000/health
   # Should return: {"status":"healthy"}
   ```

3. **✅ CORS is configured**
   - Check `.env` file has `CORS_ORIGINS` set
   - Or `main.py` has `allow_origins=["*"]` for development

4. **✅ Mobile app has correct API URL**
   - Check `spend_track/.env`
   - `EXPO_PUBLIC_API_BASE_URL` should match backend IP

5. **✅ Firewall allows connections**
   ```bash
   sudo ufw status
   # Port 8000 should be allowed
   ```

---

## Common Issues

### Issue 1: CORS Errors

**Symptoms:**
- Mobile app shows "Network error"
- Browser console shows CORS policy errors
- API returns 401 or 403

**Solution:**
```python
# In spendtrack_backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Restart server after changes:**
```bash
# Server auto-reloads if using --reload flag
# Or manually restart:
pkill -f uvicorn
./run.sh
```

---

### Issue 2: Wrong IP Address

**Symptoms:**
- Connection timeout
- "Cannot reach backend"

**Check your IP:**
```bash
hostname -I | awk '{print $1}'
```

**Update mobile app `.env`:**
```bash
# spend_track/.env
EXPO_PUBLIC_API_BASE_URL=http://YOUR_IP:8000/api/v1
```

**Update backend CORS:**
```bash
# spendtrack_backend/.env
CORS_ORIGINS=*
```

---

### Issue 3: Authentication Failures

**Symptoms:**
- 401 Unauthorized errors
- "Invalid credentials" messages

**Test login:**
```bash
curl -X POST http://192.168.1.69:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"YOUR_EMAIL","password":"YOUR_PASSWORD"}'
```

**Check users exist:**
```bash
PGPASSWORD='edson' psql -U edson -h 127.0.0.1 -p 5432 -d spendtrack \
  -c "SELECT email FROM users;"
```

**Register new user:**
```bash
curl -X POST http://192.168.1.69:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email":"test@example.com",
    "password":"Test123!",
    "full_name":"Test User"
  }'
```

---

### Issue 4: Port Already in Use

**Symptoms:**
- "Address already in use" error
- Server won't start

**Find process using port 8000:**
```bash
lsof -i :8000
```

**Kill the process:**
```bash
kill -9 PID
```

**Or use different port:**
```bash
# In .env
PORT=8001
```

---

### Issue 5: Database Connection Failed

**Symptoms:**
- "Connection refused" errors
- "Database error" messages

**Check PostgreSQL is running:**
```bash
sudo systemctl status postgresql
```

**Test database connection:**
```bash
PGPASSWORD='edson' psql -U edson -h 127.0.0.1 -p 5432 -d spendtrack -c "SELECT 1;"
```

**Check DATABASE_URL in `.env`:**
```bash
DATABASE_URL=postgresql://edson:edson@localhost:5432/spendtrack
```

---

### Issue 6: Missing Dependencies

**Symptoms:**
- "ModuleNotFoundError"
- Import errors

**Reinstall dependencies:**
```bash
cd spendtrack_backend
source venv/bin/activate
pip install -r requirements.txt
```

---

### Issue 7: Gemini API Not Working

**Symptoms:**
- AI endpoints return errors
- "AI service error" messages

**Check API key:**
```bash
cat .env | grep GEMINI_API_KEY
```

**Test Gemini connection:**
```python
import google.generativeai as genai
genai.configure(api_key="YOUR_KEY")
model = genai.GenerativeModel('gemini-pro')
response = model.generate_content("Hello")
print(response.text)
```

**Get API key:**
- Visit: https://makersuite.google.com/app/apikey
- Create new key
- Add to `.env`: `GEMINI_API_KEY=your-key-here`

---

## Testing Endpoints

### Test Health
```bash
curl http://192.168.1.69:8000/health
```

### Test Registration
```bash
curl -X POST http://192.168.1.69:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email":"newuser@example.com",
    "password":"SecurePass123!",
    "full_name":"New User"
  }'
```

### Test Login
```bash
curl -X POST http://192.168.1.69:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email":"newuser@example.com",
    "password":"SecurePass123!"
  }'
```

### Test Protected Endpoint
```bash
# Save token from login response
TOKEN="your-access-token-here"

curl -X GET http://192.168.1.69:8000/api/v1/users/me \
  -H "Authorization: Bearer $TOKEN"
```

### Test AI Endpoints
```bash
# Live Analysis
curl -X GET http://192.168.1.69:8000/api/v1/ai/live-analysis \
  -H "Authorization: Bearer $TOKEN"

# Chat
curl -X POST http://192.168.1.69:8000/api/v1/ai/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "How are my finances?"}
    ]
  }'
```

---

## Network Debugging

### Check if backend is accessible
```bash
# From same machine
curl http://localhost:8000/health

# From network
curl http://192.168.1.69:8000/health

# With verbose output
curl -v http://192.168.1.69:8000/health
```

### Check firewall
```bash
# Ubuntu/Debian
sudo ufw status
sudo ufw allow 8000

# Check if port is open
netstat -tuln | grep 8000
```

### Test from mobile device
```bash
# On mobile device (if you have terminal access)
curl http://192.168.1.69:8000/health

# Or use a mobile app like "HTTP Request Test"
```

---

## Mobile App Debugging

### Check API configuration
```bash
cat spend_track/.env | grep API_BASE_URL
```

### Clear app cache
```bash
cd spend_track
rm -rf .expo
rm -rf node_modules/.cache
npm start -- --clear
```

### Check app logs
- Open React Native debugger
- Check console for API errors
- Look for CORS or network errors

### Test API from browser
```
http://192.168.1.69:8000/api/v1/docs
```

---

## Server Logs

### View real-time logs
```bash
# If using ./run.sh
# Logs appear in terminal

# Or check uvicorn logs
tail -f /path/to/logs
```

### Enable debug mode
```python
# In main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## Quick Fixes

### Reset everything
```bash
# Stop server
pkill -f uvicorn

# Clear Python cache
cd spendtrack_backend
find . -type d -name __pycache__ -exec rm -rf {} +

# Restart
./run.sh
```

### Reset mobile app
```bash
cd spend_track
rm -rf .expo
npm start -- --clear
```

### Reset database (CAUTION: Deletes all data)
```bash
PGPASSWORD='edson' psql -U edson -h 127.0.0.1 -p 5432 -d spendtrack \
  -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
python init_db.py
```

---

## Getting Help

### Check logs
1. Backend logs (terminal where server is running)
2. Mobile app logs (Expo console)
3. Database logs (`/var/log/postgresql/`)

### Collect information
```bash
# System info
uname -a
python --version
psql --version

# Network info
hostname -I
netstat -tuln | grep 8000

# Backend status
curl http://localhost:8000/health
ps aux | grep uvicorn

# Database status
PGPASSWORD='edson' psql -U edson -h 127.0.0.1 -p 5432 -d spendtrack -c "SELECT 1;"
```

### Common commands
```bash
# Restart backend
pkill -f uvicorn && ./run.sh

# Restart PostgreSQL
sudo systemctl restart postgresql

# Check backend is running
ps aux | grep uvicorn

# Check port is listening
netstat -tuln | grep 8000
```

---

## Production Checklist

Before deploying to production:

- [ ] Change `allow_origins=["*"]` to specific domains
- [ ] Set strong `SECRET_KEY`
- [ ] Use environment-specific `.env` files
- [ ] Enable HTTPS/SSL
- [ ] Set up proper logging
- [ ] Configure rate limiting
- [ ] Set up monitoring
- [ ] Configure firewall rules
- [ ] Use production WSGI server (Gunicorn)
- [ ] Set up database backups

---

## Contact

For persistent issues:
1. Check API_DOCUMENTATION.md
2. Review SETUP_GUIDE.md
3. Check GitHub issues
4. Contact support

---

**Last Updated**: 2024-01-15
