# COF Failure Logs - Specific Values Update

## Date
November 21, 2025

## Updates Made

### Specific User Data for Mobile 7060334334

Updated the `generate_cof_failure_logs()` method to use real user data instead of random values:

| Field | Value |
|-------|-------|
| **Mobile Number** | 7060334334 (+917060334334) |
| **User UUID** | 5837984 |
| **Transaction IDs** | TXN976171, TXN976162, TXN976163, TXN976164 |
| **Error** | com.lazypay.cof.COFEligibilityException: User not on 30-day cycle |

---

## Changes to Code

### 1. Updated `log_generator.py`

Added specific values for mobile 7060334334:

```python
# Specific data for mobile 7060334334
user_uuid = "5837984"
predefined_txn_ids = ["TXN976171", "TXN976162", "TXN976163", "TXN976164"]

# Use predefined transaction IDs if available
if i < len(predefined_txn_ids):
    txn_id = predefined_txn_ids[i]
else:
    txn_id = self.generate_transaction_id()

# Use specific UUID for mobile 7060334334
if mobile == "+917060334334" or mobile == "7060334334":
    user_id = user_uuid
else:
    user_id = f"USR{random.randint(100000, 999999)}"
```

### 2. Updated `generate_cof_failures.py`

- Changed default `num_failures` from 8 to 4 (to match 4 transaction IDs)
- Added specific UUID and transaction ID information to output
- Updated search queries to include UUID and transaction ID searches

---

## Generated Logs

### Summary
- **Total Failures**: 4 (one for each transaction ID)
- **Total Log Entries**: 24 (6 logs per failure)
- **Time Spread**: Last 12 hours
- **Status**: ✅ Successfully generated and pushed to Elasticsearch

### Each Failure Includes:

1. **INITIATE_COF_TRANSACTION** [INFO]
   - Transaction ID: TXN976171 (or 162, 163, 164)
   - User ID: 5837984
   - Mobile: +917060334334

2. **FETCH_USER_DETAILS** [INFO]
   - User ID: 5837984
   - Account type: STANDARD
   - Repayment cycle: PAY_BEFORE_USE

3. **CHECK_COF_ELIGIBILITY** [WARN]
   - Current cycle: PAY_BEFORE_USE
   - Required cycle: 30_DAY_CYCLE
   - Eligibility: FAILED

4. **VALIDATE_COF_TRANSACTION** [ERROR]
   - Error type: NOT_ON_30_DAY_CYCLE
   - Fault type: USER_FAULT
   - Stack trace: com.lazypay.cof.COFEligibilityException
   - User ID: 5837984
   - Transaction ID: TXN976171 (etc.)

5. **ROLLBACK_TRANSACTION** [INFO]
   - Rollback reason: COF_ELIGIBILITY_FAILED
   - Status: ROLLED_BACK

6. **SEND_FAILURE_NOTIFICATION** [INFO]
   - SMS notification sent
   - Template: COF_FAILURE

---

## Search Queries in Kibana

### By User UUID
```
user_id:"5837984"
```

### By Mobile Number
```
identifier:"+917060334334"
```

### By Specific Transaction ID
```
transaction_id:"TXN976171"
```
or
```
transaction_id:"TXN976162"
```
or
```
transaction_id:"TXN976163"
```
or
```
transaction_id:"TXN976164"
```

### By Error Type
```
error_type:"NOT_ON_30_DAY_CYCLE"
```

### Complete User Journey
```
user_id:"5837984" AND api_name:"COF transaction"
```

### All Errors for This User
```
user_id:"5837984" AND level:"ERROR"
```

### All COF Failures
```
user_id:"5837984" AND error_type:"NOT_ON_30_DAY_CYCLE"
```

---

## Sample Log Entry (ERROR)

```json
{
  "timestamp": "2025-11-21T18:45:23.456Z",
  "api_name": "COF transaction",
  "operation": "VALIDATE_COF_TRANSACTION",
  "trace_id": "9d8b8b38-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "span_id": "xxxxxxxxxxxx",
  "identifier": "+917060334334",
  "transaction_id": "TXN976171",
  "user_id": "5837984",
  "level": "ERROR",
  "error_type": "NOT_ON_30_DAY_CYCLE",
  "fault_type": "USER_FAULT",
  "status_code": 400,
  "message": "COF transaction failed | User not on 30-day repayment cycle | Current cycle: PAY_BEFORE_USE | COF eligibility: INACTIVE",
  "metadata": {
    "environment": "production",
    "version": "2.4.1",
    "region": "ap-south-1",
    "transaction_id": "TXN976171",
    "mobile": "+917060334334",
    "user_id": "5837984",
    "error_type": "NOT_ON_30_DAY_CYCLE",
    "fault_type": "USER_FAULT",
    "stack_trace": "com.lazypay.cof.COFEligibilityException: User not on 30-day cycle\n    at COFService.validateEligibility(COFService.java:187)\n    at COFService.processCOFTransaction(COFService.java:345)\n    at TransactionController.handleCOF(TransactionController.java:142)",
    "error_code": "COF_ELIGIBILITY_FAILED",
    "user_action_required": "UPGRADE_TO_30_DAY_CYCLE",
    "exception_class": "com.lazypay.cof.COFEligibilityException"
  }
}
```

---

## Testing with LazyPay Agent

### Test Query 1: By Mobile Number
```
User: "Check errors for mobile 7060334334"

Expected: Agent finds 4 COF failures with specific transaction IDs
```

### Test Query 2: By UUID
```
User: "Show me issues for user UUID 5837984"

Expected: Agent finds COF eligibility failures
```

### Test Query 3: By Transaction ID
```
User: "Why did transaction TXN976171 fail?"

Expected: Agent finds COF eligibility error with full stack trace
```

### Test Query 4: General
```
User: "User 7060334334 is getting COF errors"

Expected: 
- Search Confluence → "Check Kibana logs"
- Search Elastic → Find NOT_ON_30_DAY_CYCLE errors
- Create PRSU ticket with findings
- Explain user needs to upgrade to 30-day cycle
```

---

## Files Modified

1. **elastic/log_generator.py**
   - Lines 603-643: Updated `generate_cof_failure_logs()` method
   - Added specific UUID and transaction ID logic

2. **elastic/generate_cof_failures.py**
   - Updated to use 4 failures (matching 4 transaction IDs)
   - Added specific values to output messages
   - Updated search queries documentation

---

## Verification

✅ **Logs Generated**: 24 entries (4 failures × 6 logs each)  
✅ **User UUID**: 5837984 (consistent across all logs)  
✅ **Transaction IDs**: TXN976171, TXN976162, TXN976163, TXN976164  
✅ **Mobile**: +917060334334  
✅ **Error**: com.lazypay.cof.COFEligibilityException  
✅ **Searchable**: In Kibana by UUID, mobile, transaction ID  

---

## Quick Commands

### Regenerate Logs
```bash
cd elastic/
./generate_cof_failures.sh
```

### Search in Kibana
Visit: http://localhost:5601

Search for:
```
user_id:"5837984"
```

### Test with LazyPay Agent
```bash
./run_lazypay_agent.sh
# Ask: "Why is COF failing for mobile 7060334334?"
# Ask: "Show me errors for user UUID 5837984"
# Ask: "What happened to transaction TXN976171?"
```

---

## Summary

✅ Updated log generator with specific user data  
✅ Regenerated 4 COF failures with correct UUIDs and transaction IDs  
✅ All logs use UUID: 5837984  
✅ All logs use predefined transaction IDs  
✅ Ready for LazyPay Agent testing with real data  

**Status**: Complete and verified

