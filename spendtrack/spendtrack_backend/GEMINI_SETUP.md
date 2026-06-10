# Gemini AI Setup Guide

This guide will help you set up Google Gemini AI for the SpendTrack backend.

## Why Gemini?

Gemini powers all AI features in SpendTrack:
- 💬 AI financial advisor chat
- 📊 Spending insights and analysis
- 📈 Budget recommendations
- 🏷️ **Automatic transaction categorization**
- 💰 Savings optimization

## Step 1: Get Your Gemini API Key

1. **Visit Google AI Studio**  
   Go to: https://makersuite.google.com/app/apikey

2. **Sign in with your Google account**  
   Use any Google account (personal or work)

3. **Create an API key**  
   - Click the "Create API Key" button
   - Select "Create API key in new project" (or use existing project)
   - Copy the generated API key immediately (you won't be able to see it again)

4. **Important Notes**
   - The API key starts with `AIza...`
   - Keep it secure - don't share it publicly
   - Free tier includes generous quota for testing
   - No credit card required for basic usage

## Step 2: Add Key to Backend

1. **Open the `.env` file**  
   Location: `spendtrack_backend/.env`

2. **Find the Gemini API Key line**  
   ```env
   GEMINI_API_KEY=your-gemini-api-key-here
   ```

3. **Replace with your actual key**  
   ```env
   GEMINI_API_KEY=AIzaSyAbc123YourActualKeyHere456def
   ```

4. **Save the file**

## Step 3: Test the Configuration

Run the test script to verify everything works:

```bash
cd spendtrack_backend
python test_gemini.py
# Or if using venv:
./venv/bin/python test_gemini.py
```

**Expected output:**
```
============================================================
GEMINI API KEY TEST
============================================================
✓ API Key found: AIzaSyAbc1...def
Testing Gemini API connection...
Sending test prompt to Gemini...

✅ SUCCESS! Gemini API is working!

Gemini Response: Hello! Gemini is working correctly.

============================================================
Your Gemini integration is ready to use!
============================================================
```

**Note:** You may see a `FutureWarning` about the deprecated `google.generativeai` package. This is normal and doesn't affect functionality. The API is fully operational.

## Step 4: Restart the Backend

After adding the API key, restart your backend server:

```bash
# Stop the current server (Ctrl+C)
# Then restart:
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Troubleshooting

### Error: "API key not valid"

**Problem:** The API key is incorrect or not activated yet.

**Solutions:**
1. Double-check you copied the entire key (starts with `AIza...`)
2. Wait 1-2 minutes - new keys need time to activate
3. Try creating a new API key
4. Check if your Google account has API access enabled

### Error: "GEMINI_API_KEY is not configured"

**Problem:** The `.env` file wasn't updated correctly.

**Solutions:**
1. Make sure you edited `spendtrack_backend/.env` (not `.env.example`)
2. Remove quotes around the key if you added any
3. Restart the backend server after updating

### Error: "Failed to connect to Gemini API"

**Problem:** Network or service issue.

**Solutions:**
1. Check your internet connection
2. Try the test script: `python test_gemini.py`
3. Visit https://ai.google.dev to check Gemini service status
4. Try again in a few minutes

## Features That Will Work

Once Gemini is configured, these features become available:

✅ **AI Chat** - Financial advice chatbot  
✅ **AI Insights** - Monthly spending analysis  
✅ **AI Spending Plan** - Budget recommendations  
✅ **Auto-Categorization** - Automatic transaction categorization (NEW!)  
✅ **Optimization** - Spending optimization suggestions  
✅ **Daily Digest** - Daily spending summaries  

## API Limits

**Free Tier:**
- 60 requests per minute
- 1,500 requests per day
- More than enough for personal use

**Paid Tier:**
- Higher limits available
- Pay-as-you-go pricing
- See: https://ai.google.dev/pricing

## Security Notes

⚠️ **Keep your API key secure:**
- Never commit `.env` files to git (already in `.gitignore`)
- Don't share your key publicly
- Rotate keys regularly if exposed
- Use environment variables in production

## Need Help?

- **Gemini Documentation:** https://ai.google.dev/docs
- **API Key Management:** https://makersuite.google.com/app/apikey
- **Pricing:** https://ai.google.dev/pricing
- **Support:** https://ai.google.dev/support

## Quick Reference

```bash
# Test Gemini connection
python test_gemini.py

# Start backend with Gemini
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Check if backend is running
curl http://localhost:8000/api/v1/docs
```

---

**Ready to use AI features?** Make sure the test passes, then open your mobile app and try the "Auto-Categorize" button on the dashboard! 🚀
