# SpendTrack AI Features - Powered by Google Gemini

## Overview

SpendTrack uses Google's Gemini AI to provide intelligent financial insights, recommendations, and automated budget management. All AI features are context-aware and personalized based on the user's actual spending data.

---

## AI Capabilities

### 1. **Intelligent Chat Assistant** 
**Endpoint:** `POST /ai/chat`

A conversational AI financial advisor that has full access to the user's financial data.

**Features:**
- Context-aware responses based on real spending data
- Multi-turn conversations with memory
- Personalized financial advice
- Answers questions about spending patterns
- Provides actionable recommendations

**Use Cases:**
- "How are my finances this month?"
- "Where am I overspending?"
- "How can I save more?"
- "Am I on track with my saving goal?"

---

### 2. **Daily Spending Digest**
**Endpoint:** `GET /ai/daily-digest`

Automated daily summary of spending with smart insights.

**Features:**
- Daily spending summary
- Month-to-date totals
- Savings goal progress
- Smart alerts based on spending patterns
- Severity levels (info, warning, danger, success)

**Triggers:**
- High spending alerts
- Savings goal achievements
- Budget warnings

---

### 3. **Monthly Financial Insights**
**Endpoint:** `GET /ai/insights?month=X&year=Y`

AI-generated insights for a specific month.

**Features:**
- 3-5 key insights per month
- Overspending detection
- Savings opportunities
- Spending pattern analysis
- Actionable recommendations

**Insight Types:**
- Budget overruns
- Unusual spending patterns
- Savings opportunities
- Category-specific advice

---

### 4. **AI Spending Plan**
**Endpoint:** `GET /ai/plan?month=X&year=Y`

Forward-looking spending plan based on historical data.

**Features:**
- Projected income estimation
- Recommended savings rate
- Category-by-category budget recommendations
- Based on 3-month historical average
- Realistic and achievable targets

**Sections:**
- Income projections
- Savings recommendations
- Category budgets
- Spending guidelines

---

### 5. **Spending Optimization**
**Endpoint:** `GET /ai/optimize?month=X&year=Y`

Detailed analysis of where to cut spending.

**Features:**
- Necessity scoring (0-100) for each category
- Essential vs Discretionary classification
- Potential savings calculations
- Specific actionable advice per category
- Annual savings projections

**Classification:**
- 🔴 **Essential** (80-100): Protect these expenses
- 🟡 **Important** (50-79): Trim carefully by ~20%
- 🟢 **Discretionary** (0-49): Cut by ~50% for maximum savings

---

### 6. **Lifestyle Budget Plan**
**Endpoint:** `GET /ai/lifestyle-plan?month=X&year=Y`

Practical daily budget with lifestyle categories.

**Features:**
- Income-based budget distribution
- Daily allowances per category
- Real-time spending vs budget tracking
- Personalized AI tips
- 50/30/20 rule application

**Categories:**
- Food & Dining
- Transport
- Entertainment
- Shopping
- Bills & Utilities

---

### 7. **Automatic Fund Distribution**
**Endpoint:** `POST /ai/distribute-funds`

AI-powered automatic budget allocation across categories.

**Features:**
- Analyzes current income
- Considers savings goals
- Distributes funds intelligently
- Updates category budgets automatically
- Provides reasoning for each allocation

**Algorithm:**
1. Calculate spendable amount (income - savings)
2. Prioritize essential categories
3. Apply 50/30/20 rule principles
4. Ensure minimum allocation per category
5. Update database with new budgets

---

### 8. **Live AI Analysis** ⭐ NEW
**Endpoint:** `GET /ai/live-analysis`

Real-time financial analysis with immediate insights.

**Features:**
- **Real-time metrics:**
  - Current spending velocity
  - Daily burn rate
  - Projected month-end spending
  - Days remaining in month
  - Budget runway

- **Live insights:**
  - Spending pace analysis
  - Category alerts
  - Savings progress updates
  - Immediate recommendations

- **Status tracking:**
  - `excellent`: Exceeding goals
  - `on_track`: Normal spending
  - `warning`: Approaching limits
  - `critical`: Over budget

- **Actionable alerts:**
  - Categories at risk
  - Budget exhaustion warnings
  - Savings goal status
  - Quick action suggestions

**Metrics Provided:**
- **Burn Rate**: Daily spending average
- **Runway**: Days until budget exhausted
- **Efficiency Score**: 0-100 financial health score
- **Velocity**: Spending rate vs budget

**Insight Types:**
1. **Spending Velocity**: How fast you're spending
2. **Category Alerts**: Real-time budget warnings
3. **Savings Progress**: Current savings status
4. **Recommendations**: Immediate actions to take

---

## AI Technology Stack

### Google Gemini Pro
- **Model**: `gemini-pro`
- **Provider**: Google AI
- **Capabilities**:
  - Natural language understanding
  - Context-aware responses
  - JSON structured outputs
  - Multi-turn conversations
  - Real-time analysis

### Integration Details
- **API**: Google Generative AI SDK
- **Version**: 0.8.6
- **Authentication**: API Key based
- **Rate Limits**: Managed by Google

---

## Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your-gemini-api-key-here

# Optional (legacy)
OPENAI_API_KEY=your-openai-api-key-here
```

### Getting a Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key to your `.env` file

---

## Data Privacy & Security

### What AI Can Access
- User's transaction history
- Category budgets and spending
- Savings goals
- Income records
- Calculated metrics (balances, averages, etc.)

### What AI Cannot Access
- User passwords
- Payment methods
- Personal identification details
- Other users' data

### Data Handling
- All data is sent to Google Gemini for analysis
- No data is stored by Google (per Gemini API terms)
- Responses are generated in real-time
- No training on user data

---

## Response Formats

### Standard AI Response
```json
{
  "data": {
    // AI-generated content
  }
}
```

### Live Analysis Response
```json
{
  "data": {
    "status": "on_track",
    "status_color": "#10B981",
    "headline": "Summary message",
    "insights": [...],
    "metrics": {...},
    "alerts": [...],
    "quick_actions": [...],
    "data": {
      // Raw metrics
    }
  }
}
```

---

## Error Handling

### Fallback Behavior
All AI endpoints include fallback logic:
- If Gemini fails, returns basic calculated insights
- Never fails completely
- Always provides useful information

### Common Errors
- **Invalid API Key**: Check `GEMINI_API_KEY` in `.env`
- **Rate Limit**: Wait and retry
- **No Data**: Returns empty insights with helpful message

---

## Performance

### Response Times
- **Chat**: 2-5 seconds
- **Insights**: 3-7 seconds
- **Live Analysis**: 2-4 seconds
- **Fund Distribution**: 3-6 seconds

### Optimization
- Efficient data queries
- Minimal context sent to AI
- Structured prompts for faster responses
- Fallback for instant results

---

## Best Practices

### For Developers

1. **Always handle errors gracefully**
   ```python
   try:
       response = model.generate_content(prompt)
   except Exception as e:
       # Return fallback insights
   ```

2. **Keep prompts focused**
   - Include only relevant data
   - Use structured formats (JSON)
   - Be specific about desired output

3. **Parse responses carefully**
   - Handle markdown code blocks
   - Validate JSON structure
   - Provide fallbacks

### For Users

1. **Record transactions regularly** for better insights
2. **Set realistic budgets** for accurate recommendations
3. **Update savings goals** to get relevant advice
4. **Check live analysis daily** for real-time guidance

---

## Future Enhancements

### Planned Features
- [ ] Predictive spending forecasts
- [ ] Anomaly detection
- [ ] Smart bill reminders
- [ ] Investment recommendations
- [ ] Debt payoff strategies
- [ ] Multi-currency support
- [ ] Family budget sharing
- [ ] Goal-based savings plans

### AI Improvements
- [ ] Fine-tuned models for finance
- [ ] Faster response times
- [ ] More detailed analysis
- [ ] Historical trend analysis
- [ ] Comparative insights (vs others)

---

## Troubleshooting

### AI Not Working

1. **Check API Key**
   ```bash
   cat .env | grep GEMINI_API_KEY
   ```

2. **Verify Installation**
   ```bash
   pip list | grep google-generativeai
   ```

3. **Test Connection**
   ```python
   import google.generativeai as genai
   genai.configure(api_key="your-key")
   model = genai.GenerativeModel('gemini-pro')
   response = model.generate_content("Hello")
   print(response.text)
   ```

### Slow Responses

- Check internet connection
- Verify API rate limits
- Reduce prompt complexity
- Use fallback mode

### Inaccurate Insights

- Ensure sufficient transaction data
- Verify category budgets are set
- Check date ranges
- Update savings goals

---

## API Examples

### Chat with AI
```bash
curl -X POST http://localhost:8000/api/v1/ai/chat \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "How can I save more?"}
    ]
  }'
```

### Get Live Analysis
```bash
curl -X GET http://localhost:8000/api/v1/ai/live-analysis \
  -H "Authorization: Bearer TOKEN"
```

### Distribute Funds
```bash
curl -X POST http://localhost:8000/api/v1/ai/distribute-funds \
  -H "Authorization: Bearer TOKEN"
```

---

## Support

For issues or questions:
1. Check API_DOCUMENTATION.md
2. Review error logs
3. Verify API key is valid
4. Test with simple requests first

---

**Version**: 1.0.0  
**Last Updated**: 2024-01-15  
**AI Provider**: Google Gemini Pro  
**Status**: Production Ready ✅
