# Budget Lock Feature Implementation

## Overview
Categories with manually set budgets are "locked" and excluded from AI redistribution until the next month.

## Database Changes

### New Fields Added to `categories` Table:
- `is_budget_locked` (Boolean, default: False) - Indicates if budget was manually set
- `budget_locked_at` (DateTime, nullable) - Timestamp when budget was locked

### Migration:
Run: `python spendtrack_backend/migrations/add_budget_lock_fields.py`

## Business Logic

### When Budget is Locked:
1. User manually updates `cap_amount` via PUT `/categories/{id}`
2. Backend sets:
   - `is_budget_locked = True`
   - `budget_locked_at = current_timestamp`

### When Budget is Unlocked:
1. At the start of each new month
2. Automatic check in distribution endpoints
3. If `budget_locked_at` month/year != current month/year:
   - `is_budget_locked = False`
   - `budget_locked_at = NULL`

### Distribution Behavior:
1. **Locked categories**: Budget preserved, excluded from distribution
2. **Unlocked categories**: Receive AI-distributed budgets
3. **Balance calculation**: `distributable_balance = total_balance - locked_budgets_total`
4. **AI prompt**: Only includes unlocked categories, mentions locked ones for context

## API Changes

### Preview Endpoint (`GET /ai/distribute-funds/preview`):
**Response includes**:
```json
{
  "categories": [
    {
      "id": "uuid",
      "name": "Food & Dining",
      "proposed_budget": 72000,
      "is_locked": false,  // NEW FIELD
      "reasoning": "AI reasoning"
    },
    {
      "id": "uuid2",
      "name": "Transport",
      "proposed_budget": 50000,
      "is_locked": true,  // NEW FIELD
      "reasoning": "🔒 Manually set budget (locked)"
    }
  ]
}
```

### Apply Endpoint (`POST /ai/distribute-funds/apply`):
- Only updates `cap_amount` for **unlocked** categories
- Preserves budgets for **locked** categories
- Does NOT set `is_budget_locked = True` (only manual edits do this)

## Frontend Changes Needed

### 1. Update TypeScript Interface:
```typescript
export interface PreviewCategory {
  id: string;
  name: string;
  proposed_budget: number;
  current_spent: number;
  percentage_used: number;
  percentage_of_total: number;
  reasoning: string;
  is_locked: boolean;  // NEW
}
```

### 2. Display Locked Categories Differently:
- Show 🔒 icon for locked categories
- Display "Manually Set" badge
- Gray out or style differently in preview
- Show in preview but indicate they won't change

### 3. User Messaging:
- "X categories locked (manually set budgets)"
- "Distributing across Y unlocked categories"
- "Locked budgets will reset next month"

## Testing

### Test Cases:
1. **Manual Edit**: Update category budget → verify `is_budget_locked = True`
2. **Distribution with Locks**: Some locked, some unlocked → only unlocked get redistributed
3. **All Locked**: All categories locked → error message
4. **Month Change**: Lock from previous month → verify auto-unlock in new month
5. **Savings Always Excluded**: Verify Savings never included regardless of lock status

## Rollback
If issues occur: `python spendtrack_backend/migrations/add_budget_lock_fields.py downgrade`
