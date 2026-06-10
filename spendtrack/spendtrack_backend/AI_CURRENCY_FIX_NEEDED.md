# AI Currency Fix - Remaining Updates

## Status
✅ **PARTIALLY FIXED** - Currency formatting function added and applied to:
- Chat endpoint (line ~183-198)
- Daily digest endpoint (line ~247-310)

## Remaining Endpoints to Fix

The following endpoints still use hardcoded USD (`$`) and need to be updated to use `current_user.currency`:

### 1. `/ai/insights` endpoint
**Lines:** ~330-400
**Pattern to replace:**
```python
# OLD:
Income: ${float(total_income):.2f}
Expenses: ${float(total_expenses):.2f}
Balance: ${float(total_income - total_expenses):.2f}

# NEW:
currency = current_user.currency or "RWF"
Income: {format_currency(float(total_income), currency)}
Expenses: {format_currency(float(total_expenses), currency)}
Balance: {format_currency(float(total_income - total_expenses), currency)}
```

Also fix fallback insights (line ~390):
```python
# OLD:
"body": f"You spent ${float(total_expenses):.2f} this month..."

# NEW:
"body": f"You spent {format_currency(float(total_expenses), currency)} this month..."
```

### 2. `/ai/plan` endpoint
**Lines:** ~440-520
**Pattern to replace:**
```python
# OLD:
Average Monthly Income: ${avg_income:.2f}
Average Monthly Expenses: ${avg_expenses:.2f}

# NEW:
currency = current_user.currency or "RWF"
Average Monthly Income: {format_currency(avg_income, currency)}
Average Monthly Expenses: {format_currency(avg_expenses, currency)}
```

Also update the fallback plan:
```python
# OLD:
"body": f"Based on your average income of ${avg_income:.2f}, aim to save..."

# NEW:
"body": f"Based on your average income of {format_currency(avg_income, currency)}, aim to save..."
```

### 3. `/ai/optimize` endpoint
**Lines:** ~560-640
**Pattern to replace:**
```python
# OLD:
Total Monthly Income: ${float(total_income) / 3:.2f}
"currency": "USD"

# NEW:
currency = current_user.currency or "RWF"
Total Monthly Income: {format_currency(float(total_income) / 3, currency)}
"currency": currency
```

### 4. `/ai/lifestyle-plan` endpoint
**Lines:** ~680-750
**Pattern to replace:**
```python
# OLD:
Monthly Income: ${float(total_income):.2f}
Saving Goal: ${saving_target:.2f}
Spendable Amount: ${spendable:.2f}
"currency": "USD"
"status": "Under budget by $X" or "Over budget by $X"

# NEW:
currency = current_user.currency or "RWF"
Monthly Income: {format_currency(float(total_income), currency)}
Saving Goal: {format_currency(saving_target, currency)}
Spendable Amount: {format_currency(spendable, currency)}
"currency": currency
"status": f"Under budget by {format_currency(X, currency)}"
```

### 5. `/ai/distribute-funds/preview` endpoint
**Lines:** ~756-940
**Pattern to replace:**
```python
# OLD:
prompt = f"""...Distribute ${distributable_balance:.2f} across these UNLOCKED categories:
...Each category must get at least $10

# NEW:
currency = current_user.currency or "RWF"
min_amount = 10 if currency == "USD" else 1000 if currency == "RWF" else 10
prompt = f"""...Distribute {format_currency(distributable_balance, currency)} across these UNLOCKED categories:
...Each category must get at least {format_currency(min_amount, currency)}
```

### 6. `/ai/distribute-funds/apply` endpoint
**Lines:** ~941-1100
**Same pattern as preview endpoint**

### 7. `/ai/chat-completion` endpoint (if exists)
**Lines:** ~1200-1300
**Pattern to replace:**
```python
# OLD:
- Total Income: ${analysis_data['income']:.2f}
- Month Expenses: ${analysis_data['expenses']['month_total']:.2f}

# NEW:
currency = current_user.currency or "RWF"
- Total Income: {format_currency(analysis_data['income'], currency)}
- Month Expenses: {format_currency(analysis_data['expenses']['month_total'], currency)}
```

## How to Apply Fixes

For each endpoint listed above:

1. **Add currency variable at the start:**
   ```python
   currency = current_user.currency or "RWF"
   ```

2. **Replace all `$...:.2f` with `format_currency(..., currency)`**

3. **Replace all `"currency": "USD"` with `"currency": currency`**

4. **Update AI prompts to include currency context:**
   ```python
   prompt = f"""IMPORTANT: All amounts should be in {currency}.
   ...rest of prompt..."""
   ```

5. **Adjust minimum amounts for currency:**
   ```python
   # For RWF (no cents), use larger minimums
   min_category_budget = 1000 if currency == "RWF" else 10
   ```

## Testing After Fix

1. **Test with RWF user:**
   ```bash
   # Ensure user has currency="RWF"
   curl -X GET "http://localhost:8000/api/ai/insights" \
     -H "Authorization: Bearer <token>"
   
   # Should return amounts like "RWF 50,000" not "$500.00"
   ```

2. **Test budget distribution:**
   ```bash
   curl -X GET "http://localhost:8000/api/ai/distribute-funds/preview" \
     -H "Authorization: Bearer <token>"
   
   # Should suggest amounts like "RWF 20,000" for Food category
   ```

3. **Test AI chat:**
   ```bash
   curl -X POST "http://localhost:8000/api/ai/chat" \
     -H "Authorization: Bearer <token>" \
     -d '{"message": "How much should I save?"}'
   
   # Response should mention RWF amounts, not USD
   ```

## Expected Behavior After Fix

### Before (Incorrect):
```json
{
  "insights": [{
    "title": "Monthly Overview",
    "body": "You spent $500.00 this month...",
    "amount": 500
  }],
  "currency": "USD"
}
```

### After (Correct):
```json
{
  "insights": [{
    "title": "Monthly Overview",
    "body": "You spent RWF 500,000 this month...",
    "amount": 500000
  }],
  "currency": "RWF"
}
```

## Priority

🔴 **HIGH PRIORITY** - This affects all AI financial advice and budget recommendations

## Files Modified

- `spendtrack_backend/app/routers/ai.py` - Add `format_currency()` function and update all endpoints

## Related Issues

- AI suggesting budgets in wrong currency
- Users confused by USD amounts when using RWF
- Budget distributions not matching user's currency

---

**Created:** June 8, 2026  
**Status:** In Progress - 2 of 7 endpoints fixed  
**Next Step:** Update remaining 5 endpoints to use `format_currency()`
