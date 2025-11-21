# Predefined SQL Queries - Schema Fix Summary

## Issue
The predefined SQL queries were using incorrect column names that didn't match the actual database schema, causing errors like:
```
ERROR:mysql-mcp-server:Error executing query: 1054 (42S22): Unknown column 'transaction_id' in 'field list'
```

## Actual Schema (transactions table)
- `id` (not `transaction_id`)
- `type` (not `transaction_type`)
- `dateCreated` (not `transaction_date`)
- `userAccountId` (links to `users.userId`, not `users.uuid`)
- `merchantTxnId` (not `merchant_name`)
- `amount`, `status`, `paymentMode` (correct)

## Files Updated
1. `/chatbot/app.py` - Lines 340-466 (PREDEFINED_QUERIES dictionary)
2. `/lazypay_agent.py` - Lines 95-184 (PREDEFINED_QUERIES dictionary)

## Queries Fixed

### 1. last_transactions
**Before:**
```sql
SELECT transaction_id, transaction_type, amount, status, transaction_date, merchant_name
FROM transactions
WHERE user_uuid = '{user_uuid}'
```

**After:**
```sql
SELECT t.id, t.type, t.amount, t.status, t.dateCreated, t.merchantTxnId
FROM transactions t
INNER JOIN users u ON t.userAccountId = u.userId
WHERE u.uuid = '{user_uuid}'
ORDER BY t.dateCreated DESC
LIMIT {limit}
```

### 2. last_late_fee
**Before:**
```sql
SELECT late_fee_id, amount, applied_date, ...
FROM late_fees
WHERE user_uuid = '{user_uuid}'
```

**After:**
```sql
SELECT t.id, t.amount, t.dateCreated, t.status
FROM transactions t
INNER JOIN users u ON t.userAccountId = u.userId
WHERE u.uuid = '{user_uuid}' AND t.type = 'LATE_FEE'
ORDER BY t.dateCreated DESC
LIMIT 1
```

### 3. account_status
**Before:**
```sql
SELECT user_uuid, account_status, credit_limit, available_limit, kyc_status, ...
FROM users
WHERE user_uuid = '{user_uuid}'
```

**After:**
```sql
SELECT uuid, status, creditLimit, lpOutstanding
FROM users
WHERE uuid = '{user_uuid}'
```

### 4. credit_limit
**Before:**
```sql
SELECT user_uuid, credit_limit, available_limit, used_limit
FROM users
WHERE user_uuid = '{user_uuid}'
```

**After:**
```sql
SELECT uuid, creditLimit, lpOutstanding, (creditLimit - lpOutstanding) as availableCredit
FROM users
WHERE uuid = '{user_uuid}'
```

### 5. payment_history
**Before:**
```sql
SELECT payment_id, amount, payment_date, payment_method, ...
FROM payments
WHERE user_uuid = '{user_uuid}'
```

**After:**
```sql
SELECT t.id, t.type, t.amount, t.status, t.dateCreated, t.paymentMode
FROM transactions t
INNER JOIN users u ON t.userAccountId = u.userId
WHERE u.uuid = '{user_uuid}' AND t.type IN ('PAYMENT', 'REPAYMENT', 'EMI')
ORDER BY t.dateCreated DESC
LIMIT {limit}
```

## Key Changes
1. ✅ Fixed all column names to match actual schema
2. ✅ Added proper JOIN between `transactions` and `users` tables
3. ✅ Used correct linking: `transactions.userAccountId` → `users.userId` → `users.uuid`
4. ✅ Removed references to non-existent tables (late_fees, payments)
5. ✅ Fixed SQL syntax errors (trailing commas, etc.)

## Testing
Restart the chatbot service to apply changes:
```bash
./chatbot/start.sh
```

Then test with queries like:
- "Show my last 5 transactions"
- "What is my outstanding?"
- "My account status"
- "What is my credit limit?"

