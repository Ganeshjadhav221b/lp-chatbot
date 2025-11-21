# COF Transaction Failure Logs - User Guide

## Overview
Added comprehensive logging for COF (Cash on Fulfillment) transaction failures for users not on the 30-day repayment cycle.

## Date
November 21, 2025

## What Was Added

### 1. New Error Types
Added two new user fault error types to the log generator:

- **NOT_ON_30_DAY_CYCLE**: User attempting COF transaction but not enrolled in 30-day cycle
- **COF_ELIGIBILITY_FAILED**: User account type doesn't support COF transactions

### 2. Error Messages
```
NOT_ON_30_DAY_CYCLE: 
"COF transaction failed | User not on 30-day repayment cycle | Current cycle: PAY_BEFORE_USE | COF eligibility: INACTIVE"

COF_ELIGIBILITY_FAILED: 
"COF eligibility check failed | User account type: STANDARD | Required: PREMIUM_30DAY | Upgrade required for COF transactions"
```

### 3. COF Failure Log Generator Method
New method: `generate_cof_failure_logs()` that creates realistic, multi-step user journey logs for COF failures.

## Test Mobile Number
**Mobile: 7060334334** (formatted as +917060334334 in logs)

## Log Journey Structure

Each COF failure generates **6 detailed log entries**:

### 1. Initial COF Transaction Request (INFO)
```json
{
  "operation": "INITIATE_COF_TRANSACTION",
  "level": "INFO",
  "message": "COF transaction request received | Mobile: +917060334334 | Amount: ₹XXXX",
  "api_name": "COF transaction"
}
```

### 2. Fetch User Details (INFO)
```json
{
  "operation": "FETCH_USER_DETAILS",
  "level": "INFO",
  "message": "Fetching user profile | Mobile: +917060334334 | Account type: STANDARD | Repayment cycle: PAY_BEFORE_USE",
  "api_name": "user-service"
}
```

### 3. COF Eligibility Check Warning (WARN)
```json
{
  "operation": "CHECK_COF_ELIGIBILITY",
  "level": "WARN",
  "message": "COF eligibility check | User: +917060334334 | Required: 30_DAY_CYCLE | Eligibility: FAILED",
  "api_name": "COF transaction",
  "metadata": {
    "current_cycle": "PAY_BEFORE_USE",
    "required_cycle": "30_DAY_CYCLE",
    "eligibility_status": "FAILED",
    "cof_enabled": false
  }
}
```

### 4. **COF Validation Exception (ERROR)** ⚠️
```json
{
  "operation": "VALIDATE_COF_TRANSACTION",
  "level": "ERROR",
  "error_type": "NOT_ON_30_DAY_CYCLE",
  "fault_type": "USER_FAULT",
  "status_code": 400,
  "message": "COF transaction failed | User not on 30-day repayment cycle",
  "api_name": "COF transaction",
  "metadata": {
    "stack_trace": "com.lazypay.cof.COFEligibilityException: User not on 30-day cycle\n    at COFService.validateEligibility(COFService.java:XXX)\n    at COFService.processCOFTransaction(COFService.java:XXX)\n    at TransactionController.handleCOF(TransactionController.java:XXX)",
    "exception_class": "com.lazypay.cof.COFEligibilityException",
    "error_code": "COF_ELIGIBILITY_FAILED",
    "user_action_required": "UPGRADE_TO_30_DAY_CYCLE"
  }
}
```

### 5. Transaction Rollback (INFO)
```json
{
  "operation": "ROLLBACK_TRANSACTION",
  "level": "INFO",
  "message": "Transaction rolled back | Transaction ID: TXNXXXXXXXX | Reason: COF_ELIGIBILITY_FAILED",
  "api_name": "transaction-processor"
}
```

### 6. Failure Notification (INFO)
```json
{
  "operation": "SEND_FAILURE_NOTIFICATION",
  "level": "INFO",
  "message": "Failure notification sent | Mobile: +917060334334 | Type: SMS | Message: 'Your COF transaction failed. Upgrade to 30-day cycle to use COF.'",
  "api_name": "notification-service"
}
```

## How to Generate COF Failure Logs

### Method 1: Quick Script (Recommended)
```bash
cd elastic/
./generate_cof_failures.sh
```

This generates **8 COF failure scenarios** spread across the last 12 hours.

### Method 2: Python Script
```bash
cd elastic/
python3 generate_cof_failures.py
```

### Method 3: Main Log Generator (Interactive)
```bash
cd elastic/
python3 log_generator.py
# Select option 4: Generate COF transaction failures
# Or option 5: All scenarios (includes COF failures)
```

### Method 4: Programmatic
```python
from log_generator import LogGenerator

generator = LogGenerator()
generator.generate_cof_failure_logs(
    mobile="+917060334334",
    num_failures=10,  # Number of failure attempts
    time_range_hours=6  # Spread across last 6 hours
)
```

## Searching in Kibana

### By Mobile Number
```
identifier:"+917060334334"
```
or
```
identifier:"7060334334"
```

### By Error Type
```
error_type:"NOT_ON_30_DAY_CYCLE"
```

### By Operation
```
operation:"CHECK_COF_ELIGIBILITY"
```
or
```
operation:"VALIDATE_COF_TRANSACTION"
```

### By API Name
```
api_name:"COF transaction"
```

### By Log Level (Errors Only)
```
level:"ERROR" AND identifier:"+917060334334"
```

### By Fault Type
```
fault_type:"USER_FAULT" AND error_type:"NOT_ON_30_DAY_CYCLE"
```

### Complete Journey (All Logs)
```
trace_id:"<trace_id_from_any_log>"
```

### Time-Based Search
```
identifier:"+917060334334" AND @timestamp:[now-6h TO now]
```

## Example Use Cases

### Use Case 1: Customer Support Query
**User calls**: "My COF transaction is failing"

**Support agent searches**:
```
identifier:"7060334334" AND level:"ERROR"
```

**Finds**: `NOT_ON_30_DAY_CYCLE` error with clear reason

**Resolution**: "You need to upgrade to 30-day repayment cycle"

---

### Use Case 2: LazyPay Agent Query
**User asks**: "Why is my COF transaction failing?"

**Agent workflow**:
1. Searches Confluence → finds "check Kibana logs for COF failures"
2. Searches Elastic logs with user's mobile number
3. Finds `NOT_ON_30_DAY_CYCLE` error
4. Creates PRSU ticket with findings
5. Responds: "Your COF transaction failed because you're not on 30-day cycle. Upgrade required."

---

### Use Case 3: Debugging
**Developer needs**: Understand complete COF failure flow

**Search by trace_id**:
```
trace_id:"<trace_id>"
```

**Gets all 6 logs** in sequence showing:
1. Initial request
2. User fetch
3. Eligibility check (WARN)
4. Validation failure (ERROR with stack trace)
5. Rollback
6. Notification

## Log Metadata

Each log includes rich metadata for debugging:

```json
{
  "environment": "production",
  "version": "2.4.1",
  "region": "ap-south-1",
  "transaction_id": "TXNXXXXXXXX",
  "mobile": "+917060334334",
  "user_id": "USRXXXXXX",
  "current_cycle": "PAY_BEFORE_USE",
  "required_cycle": "30_DAY_CYCLE",
  "eligibility_status": "FAILED",
  "cof_enabled": false,
  "error_code": "COF_ELIGIBILITY_FAILED",
  "user_action_required": "UPGRADE_TO_30_DAY_CYCLE",
  "stack_trace": "...",
  "exception_class": "com.lazypay.cof.COFEligibilityException"
}
```

## Testing the LazyPay Agent

### Test Query 1: Direct Question
```
User: "Why is my COF transaction failing for mobile 7060334334?"

Expected Agent Behavior:
1. Check predefined queries → No match
2. Search Confluence → Finds "check Kibana logs for COF errors"
3. Search Elastic logs → Finds NOT_ON_30_DAY_CYCLE error
4. Create PRSU ticket with findings
5. Respond with error details and resolution steps
```

### Test Query 2: General Question
```
User: "User 7060334334 is getting an error"

Expected Agent Behavior:
1. Search Confluence for troubleshooting steps
2. Confluence mentions checking logs
3. Search Elastic by mobile number
4. Find COF failure with stack trace
5. Create PRSU ticket
6. Explain: "User attempted COF transaction but not on 30-day cycle"
```

## Files Modified

1. **log_generator.py**:
   - Added `NOT_ON_30_DAY_CYCLE` and `COF_ELIGIBILITY_FAILED` to `USER_FAULT_ERRORS`
   - Added error messages to `ERROR_MESSAGES` dictionary
   - Added new method: `generate_cof_failure_logs()`
   - Updated `main()` to include COF failure option (options 4 & 5)

2. **New Files Created**:
   - `generate_cof_failures.py` - Standalone Python script
   - `generate_cof_failures.sh` - Quick bash script
   - `COF_FAILURE_LOGS_GUIDE.md` - This documentation

## Statistics

- **Logs per failure**: 6 entries (1 WARN, 1 ERROR, 4 INFO)
- **Default failures**: 8 scenarios
- **Time spread**: 12 hours by default
- **Total logs generated**: 48 entries (8 failures × 6 logs each)
- **Error rate**: 100% (all are failures by design)
- **Trace IDs**: Each failure has unique trace_id for journey tracking

## Troubleshooting

### Issue: "Connection refused" to Elasticsearch
**Solution**: 
```bash
# Check if Elasticsearch is running
curl http://localhost:9200

# Start Elasticsearch if needed
cd elastic/
docker-compose up -d
```

### Issue: "Index not found"
**Solution**: Index is created automatically on first push. Just run the script.

### Issue: "No logs visible in Kibana"
**Solution**:
1. Check Kibana is running: http://localhost:5601
2. Refresh the index pattern
3. Adjust time range to "Last 24 hours" or "Last 7 days"

## Advanced: Custom COF Failures

Generate custom scenarios:

```python
from log_generator import LogGenerator

generator = LogGenerator()

# Generate 20 failures over last 24 hours
generator.generate_cof_failure_logs(
    mobile="+917060334334",
    num_failures=20,
    time_range_hours=24
)

# Different mobile number
generator.generate_cof_failure_logs(
    mobile="+919876543210",
    num_failures=5,
    time_range_hours=3
)
```

---

## Summary

✅ **Added**: COF transaction failure logs  
✅ **Mobile**: 7060334334  
✅ **Error**: User not on 30-day repayment cycle  
✅ **Logs**: 6-step journey per failure  
✅ **Exception**: Full stack trace included  
✅ **Searchable**: By mobile, error type, operation, trace_id  
✅ **Ready**: For LazyPay Agent testing

**Quick Start**:
```bash
cd elastic/
./generate_cof_failures.sh
```

Then search in Kibana: `identifier:"+917060334334"`

