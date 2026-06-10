# Budget Lock Feature - Quick Start Guide

## 🚀 Getting Started (3 Steps)

### Step 1: Restart Backend Server
```bash
cd spendtrack_backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 2: Test in Your App
1. Open the Categories screen
2. Edit any category's budget (manually set a value)
3. Tap "Distribute Budget"
4. Verify:
   - ✅ Preview shows the edited category as locked (🔒)
   - ✅ After approval, the edited category keeps its budget
   - ✅ Other categories get AI-distributed budgets

### Step 3: Verify Next Month
- Locked budgets automatically unlock at the start of next month
- Distribution will include all categories again

## 🎯 What to Expect

### When You Manually Edit a Category Budget:
- Category becomes LOCKED immediately
- Shows 🔒 indicator in distribution preview
- Budget is preserved during distribution
- Lock expires at the end of the month

### When You Run Distribution:
- **Locked categories**: Budget unchanged, excluded from AI
- **Unlocked categories**: Get AI-distributed budgets
- **Savings category**: Always excluded (special protected)
- **Balance**: Distributes only the balance remaining after locked budgets

## 📱 User Experience Flow

```
1. User adds income transaction (100,000 RWF)
   ↓
2. User manually sets Food budget to 30,000 RWF (LOCKS it)
   ↓
3. User taps "Distribute Budget"
   ↓
4. Preview shows:
   - Food: 30,000 RWF 🔒 (locked)
   - Transport: 25,000 RWF (AI suggested)
   - Shopping: 20,000 RWF (AI suggested)
   - Entertainment: 15,000 RWF (AI suggested)
   - Savings: Excluded (protected)
   ↓
5. User approves
   ↓
6. Food keeps 30,000 RWF, others get AI budgets
   ↓
7. Next month: All locks reset automatically
```

## 🧪 Testing

### Option A: Use Test Script
```bash
python test_budget_lock.py
# Enter your auth token when prompted
```

### Option B: Manual Testing
1. Use your app to:
   - Add an income transaction
   - Manually edit a category budget
   - Run distribution
   - Check if budget was preserved

2. Check backend logs for confirmation:
   ```
   Locked categories: 1
   Unlocked categories: 7
   Distributable balance: 70000.0
   ```

## ❓ FAQ

**Q: What if all my categories are locked?**
A: Distribution will fail with an error message. Unlock at least one category.

**Q: Can I unlock a category manually?**
A: Yes, just wait until next month, or edit it again (resets the lock timestamp).

**Q: Does this work with the Savings category?**
A: Savings is always excluded, regardless of lock status.

**Q: What happens if I run out of balance?**
A: If locked budgets exceed available balance, distribution fails.

## 🔧 Rollback (If Needed)

If you need to remove the feature:
```bash
cd spendtrack_backend
source venv/bin/activate
python migrations/add_budget_lock_fields.py downgrade
```

This removes the database columns. Note: You'll also need to revert code changes.

## ✅ Success Indicators

You'll know it's working when:
- ✅ Manually edited categories show 🔒 in preview
- ✅ Locked budgets are preserved after distribution
- ✅ Preview shows correct locked/unlocked count
- ✅ No database errors in backend logs
- ✅ Distributable balance excludes locked budgets

---

**Status**: 🟢 Ready to Test
**Migration**: ✅ Complete
**Backend**: ✅ Updated
**Frontend**: ✅ Compatible
