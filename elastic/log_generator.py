#!/usr/bin/env python3
"""
Elasticsearch Log Generator
Generates dummy transactional logs with traces and pushes them to Elasticsearch.
"""

import random
import time
import uuid
from datetime import datetime, timedelta

from elasticsearch import Elasticsearch

# Elasticsearch connection
ES_HOST = "http://localhost:9200"
INDEX_NAME = "application-logs"

# Sample data for generating realistic logs
API_NAMES = [
    "payment-gateway-api",
    "user-service",
    "transaction-processor",
    "fraud-detection-service",
    "rate-limiter-service",
    "user-profile-db",
    "third-party-bank-api",
    "COF transaction"
]

# Production-like log operations
OPERATIONS = {
    "initial": [
        "INITIATE_PAYMENT",
        "CREATE_TRANSACTION",
        "START_PAYMENT_FLOW"
    ],
    "internal": [
        "FETCH_USER_DETAILS",
        "VALIDATE_ACCOUNT",
        "CHECK_BALANCE",
        "VERIFY_LIMITS",
        "FRAUD_SCORE_CHECK",
        "RATE_LIMIT_CHECK",
        "DATABASE_QUERY",
        "THIRD_PARTY_CALL",
        "UPDATE_TRANSACTION_STATUS",
        "SEND_NOTIFICATION"
    ]
}

# USER_FAULT: Client-side issues
USER_FAULT_ERRORS = [
    "INSUFFICIENT_BALANCE",
    "RATE_LIMIT_EXCEEDED",
    "INVALID_CARD",
    "INVALID_INPUT",
    "DUPLICATE_REQUEST",
    "KYC_NOT_VERIFIED",
    "ACCOUNT_BLOCKED",
    "INVALID_PIN",
    "DAILY_LIMIT_EXCEEDED",
    "MERCHANT_NOT_ACTIVE",
    "NOT_ON_30_DAY_CYCLE",
    "COF_ELIGIBILITY_FAILED"
]

# SYSTEM_FAULT: Server-side issues
SYSTEM_FAULT_ERRORS = [
    "DATABASE_TIMEOUT",
    "SERVICE_UNAVAILABLE",
    "NULL_POINTER_EXCEPTION",
    "CONNECTION_POOL_EXHAUSTED",
    "THIRD_PARTY_TIMEOUT",
    "INTERNAL_SERVER_ERROR",
    "REDIS_CONNECTION_FAILED",
    "MESSAGE_QUEUE_FULL",
    "CIRCUIT_BREAKER_OPEN",
    "OUT_OF_MEMORY"
]

ERROR_TYPES = USER_FAULT_ERRORS + SYSTEM_FAULT_ERRORS

ERROR_MESSAGES = {
    # USER FAULTS
    "INSUFFICIENT_BALANCE": "Insufficient balance | Available: ₹250 | Required: ₹5000",
    "RATE_LIMIT_EXCEEDED": "Rate limit exceeded | Allowed: 10 req/min | Current: 15 req/min",
    "INVALID_CARD": "Card validation failed | Card expired | Expiry: 08/2024",
    "INVALID_INPUT": "Request validation failed | Field 'amount' must be positive | Received: -100",
    "DUPLICATE_REQUEST": "Duplicate transaction detected | Original TXN completed 2 seconds ago",
    "KYC_NOT_VERIFIED": "KYC verification pending | Status: PENDING | Days since registration: 5",
    "ACCOUNT_BLOCKED": "Account temporarily blocked | Reason: Multiple failed PIN attempts",
    "INVALID_PIN": "Invalid PIN entered | Attempts remaining: 2 | Account locks after 3 failed attempts",
    "DAILY_LIMIT_EXCEEDED": "Daily transaction limit exceeded | Limit: ₹50,000 | Used today: ₹52,000",
    "MERCHANT_NOT_ACTIVE": "Merchant not active | Merchant status: SUSPENDED | Contact support",
    "NOT_ON_30_DAY_CYCLE": "COF transaction failed | User not on 30-day repayment cycle | Current cycle: PAY_BEFORE_USE | COF eligibility: INACTIVE",
    "COF_ELIGIBILITY_FAILED": "COF eligibility check failed | User account type: STANDARD | Required: PREMIUM_30DAY | Upgrade required for COF transactions",
    
    # SYSTEM FAULTS
    "DATABASE_TIMEOUT": "Database query timeout | Query execution exceeded 5000ms | Actual: 6200ms",
    "SERVICE_UNAVAILABLE": "Payment gateway unavailable | HTTP 503 | Retry attempt 3/3 failed",
    "NULL_POINTER_EXCEPTION": "NullPointerException in UserService.fetchDetails() | Line: 247 | user.account was null",
    "CONNECTION_POOL_EXHAUSTED": "Database connection pool exhausted | Max connections: 100 | Active: 100 | Waiting: 25",
    "THIRD_PARTY_TIMEOUT": "Third party API timeout | Service: FraudCheckAPI | Timeout: 10000ms exceeded",
    "INTERNAL_SERVER_ERROR": "Internal server error 500 | Service: AccountValidation | Exception: IllegalStateException",
    "REDIS_CONNECTION_FAILED": "Redis connection failed | Host: redis-cluster:6379 | Error: Connection refused",
    "MESSAGE_QUEUE_FULL": "Kafka queue full | Topic: payment-events | Size: 10000/10000 | Message dropped",
    "CIRCUIT_BREAKER_OPEN": "Circuit breaker OPEN | Service: BankAPI | Consecutive failures: 15 | Retry in: 60s",
    "OUT_OF_MEMORY": "OutOfMemoryError | Heap: 2048MB | Used: 2045MB | GC overhead limit exceeded"
}

# Map error to fault type
ERROR_FAULT_TYPE = {error: "USER_FAULT" for error in USER_FAULT_ERRORS}
ERROR_FAULT_TYPE.update({error: "SYSTEM_FAULT" for error in SYSTEM_FAULT_ERRORS})

# Verbose production-like messages
VERBOSE_MESSAGES = {
    "INITIATE_PAYMENT": [
        "Payment request received for mobile {mobile} | Amount: {amount} | Currency: INR | Channel: MOBILE_APP",
        "New payment transaction initiated | Mobile: {mobile} | Transaction ID: {txn_id} | Amount: ₹{amount}",
        "Payment flow started | Customer mobile: {mobile} | Requested amount: ₹{amount} | Payment method: UPI"
    ],
    "CREATE_TRANSACTION": [
        "Transaction creation request | Mobile: {mobile} | Amount: ₹{amount} | Transaction ID: {txn_id} | Initiating channel: MOBILE_APP",
        "New transaction record | Customer: {mobile} | Txn ID: {txn_id} | Amount: ₹{amount} | Payment mode: UPI",
        "Creating transaction | Mobile number: {mobile} | Transaction amount: ₹{amount} | Reference: {txn_id}"
    ],
    "START_PAYMENT_FLOW": [
        "Payment processing initiated | Customer mobile: {mobile} | Amount: ₹{amount} | Txn ref: {txn_id} | Status: PENDING",
        "Starting payment workflow | Mobile: {mobile} | Transaction: {txn_id} | Amount: ₹{amount} | Processor: PAYMENT_GATEWAY_V2",
        "Payment flow begin | User: {mobile} | Transaction ID: {txn_id} | Amount: ₹{amount} | Channel: MOBILE | Timestamp: {{timestamp}}"
    ],
    "FETCH_USER_DETAILS": [
        "Fetching user profile from database | Query: SELECT * FROM users WHERE mobile='{mobile}'",
        "User service invoked | Action: GET_USER_BY_MOBILE | Mobile: {mobile} | Cache: MISS",
        "Retrieving customer details | Mobile: {mobile} | Database: user_profile_db | Connection pool: 45/100"
    ],
    "VALIDATE_ACCOUNT": [
        "Account validation started | User ID: {user_id} | Account status: ACTIVE | KYC status: VERIFIED",
        "Validating account eligibility | User ID: {user_id} | Account type: SAVINGS | Min balance: ₹500",
        "Account verification complete | User ID: {user_id} | Credit score: 750 | Risk category: LOW"
    ],
    "CHECK_BALANCE": [
        "Balance check initiated | Account: {account} | Current balance: ₹{balance} | Required: ₹{amount}",
        "Querying account balance | SQL: SELECT balance FROM accounts WHERE id='{account}' | Execution time: 45ms",
        "Balance verification | Available: ₹{balance} | Transaction amount: ₹{amount} | After transaction: ₹{remaining}"
    ],
    "FRAUD_SCORE_CHECK": [
        "Fraud detection service called | ML model: fraud_v2.3 | Input features: 25 | Prediction latency: 120ms",
        "Fraud risk assessment | Score: {fraud_score} | Threshold: 0.75 | Decision: {decision} | Reason: {reason}",
        "Anti-fraud check | Device fingerprint: {device_id} | IP reputation: GOOD | Velocity check: PASSED"
    ],
    "RATE_LIMIT_CHECK": [
        "Rate limiter invoked | Key: user:{user_id} | Current: {current}/100 per minute | Window: 60s",
        "Checking rate limits | Mobile: {mobile} | Daily limit: {daily_limit} | Used today: {used_today}",
        "Rate limit validation | User tier: PREMIUM | Limit: 200/hour | Current: {current} | Status: WITHIN_LIMITS"
    ],
    "THIRD_PARTY_CALL": [
        "Calling external bank API | Endpoint: https://bank-api.example.com/v1/verify | Timeout: 5s | Retry: 1/3",
        "Third-party service request | Provider: NPCI | API: UPI_TRANSACTION | Request ID: {req_id}",
        "External API invocation | Service: PAYMENT_GATEWAY | Method: POST | URL: /api/v2/process | TLS: 1.3"
    ],
    "DATABASE_QUERY": [
        "Executing database query | Table: transactions | Operation: INSERT | Rows affected: 1 | Time: 23ms",
        "DB connection acquired | Pool: transaction_pool | Connection ID: conn_7845 | Idle time: 2.3s",
        "Running SQL query | Database: payments_db | Query time: 156ms | Lock wait: 12ms | Rows scanned: 1,234"
    ],
    "UPDATE_TRANSACTION_STATUS": [
        "Transaction status updated | From: PENDING → To: SUCCESS | Transaction ID: {txn_id} | Updated by: SYSTEM",
        "Updating transaction state | Status: COMPLETED | Settlement status: PENDING | Expected settlement: T+1",
        "Transaction record updated | ID: {txn_id} | New status: FAILED | Failure reason: {error} | Rollback initiated"
    ],
    "SEND_NOTIFICATION": [
        "Notification queued | Type: SMS | Mobile: {mobile} | Template: PAYMENT_SUCCESS | Provider: TWILIO",
        "Pushing notification | Channel: PUSH | Device tokens: 2 | Message: Payment of ₹{amount} successful",
        "Email notification sent | To: user@example.com | Subject: Transaction Confirmation | Status: DELIVERED"
    ]
}


class LogGenerator:
    """Generates and pushes logs to Elasticsearch."""
    
    def __init__(self, es_host=ES_HOST, index_name=INDEX_NAME):
        """Initialize Elasticsearch connection."""
        self.es = Elasticsearch([es_host])
        self.index_name = index_name
        self._ensure_index_exists()
    
    def _ensure_index_exists(self):
        """Create index if it doesn't exist."""
        try:
            exists = self.es.indices.exists(index=self.index_name)
            if not exists:
                # Define mapping for better search capabilities
                mapping = {
                    "mappings": {
                        "properties": {
                            "timestamp": {"type": "date"},
                            "api_name": {"type": "keyword"},
                            "operation": {"type": "keyword"},
                            "trace_id": {"type": "keyword"},
                            "span_id": {"type": "keyword"},
                            "parent_span_id": {"type": "keyword"},
                            "identifier": {"type": "keyword"},
                            "transaction_id": {"type": "keyword"},
                            "user_id": {"type": "keyword"},
                            "level": {"type": "keyword"},
                            "message": {"type": "text"},
                            "duration_ms": {"type": "integer"},
                            "status_code": {"type": "integer"},
                            "error_type": {"type": "keyword"},
                            "fault_type": {"type": "keyword"},
                            "request_id": {"type": "keyword"},
                            "ip_address": {"type": "ip"},
                            "metadata": {"type": "object"}
                        }
                    }
                }
                self.es.indices.create(index=self.index_name, body=mapping)
                print(f"✓ Created index: {self.index_name}")
            else:
                print(f"✓ Index already exists: {self.index_name}")
        except Exception as e:
            print(f"⚠ Warning creating index: {e}")
            print("  Continuing anyway - Elasticsearch will create index automatically")
    
    def generate_trace_id(self):
        """Generate a unique trace ID."""
        return str(uuid.uuid4())
    
    def generate_span_id(self):
        """Generate a unique span ID."""
        return str(uuid.uuid4())[:16]
    
    def generate_ip_address(self):
        """Generate a random IP address."""
        return f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
    
    def generate_mobile_number(self):
        """Generate a realistic Indian mobile number."""
        return f"+91{random.randint(7000000000, 9999999999)}"
    
    def generate_transaction_id(self):
        """Generate a transaction ID."""
        return f"TXN{random.randint(10000000, 99999999)}"
    
    def generate_user_id(self):
        """Generate a user ID."""
        return f"USR{random.randint(100000, 999999)}"
    
    def generate_account_number(self):
        """Generate an account number."""
        return f"ACC{random.randint(1000000000, 9999999999)}"
    
    def generate_initial_log(self, trace_id, mobile, timestamp):
        """Generate the initial request log with mobile identifier."""
        span_id = self.generate_span_id()
        operation = random.choice(OPERATIONS["initial"])
        txn_id = self.generate_transaction_id()
        amount = random.randint(100, 50000)
        
        message_template = random.choice(VERBOSE_MESSAGES[operation])
        message = message_template.format(mobile=mobile, amount=amount, txn_id=txn_id)
        
        log = {
            "timestamp": timestamp.isoformat(),
            "api_name": "payment-gateway-api",
            "operation": operation,
            "trace_id": trace_id,
            "span_id": span_id,
            "identifier": mobile,  # Mobile as primary identifier
            "transaction_id": txn_id,  # TXN ID also searchable
            "user_id": self.generate_user_id(),
            "level": "INFO",
            "message": message,
            "duration_ms": random.randint(50, 200),
            "status_code": 200,
            "request_id": str(uuid.uuid4()),
            "ip_address": self.generate_ip_address(),
            "metadata": {
                "environment": "production",
                "version": "2.4.1",
                "region": "ap-south-1",
                "transaction_id": txn_id,
                "amount": amount,
                "currency": "INR",
                "channel": random.choice(["MOBILE_APP", "WEB", "API"])
            }
        }
        
        return log, span_id, {
            "mobile": mobile,
            "txn_id": txn_id,
            "amount": amount,
            "user_id": log["user_id"],
            "account": self.generate_account_number()
        }
    
    def generate_internal_log(self, trace_id, parent_span_id, operation, context, timestamp, is_error=False):
        """Generate internal operation log (no mobile identifier)."""
        span_id = self.generate_span_id()
        
        # Select appropriate API for the operation
        api_map = {
            "FETCH_USER_DETAILS": "user-service",
            "VALIDATE_ACCOUNT": "user-service",
            "CHECK_BALANCE": "user-profile-db",
            "FRAUD_SCORE_CHECK": "fraud-detection-service",
            "RATE_LIMIT_CHECK": "rate-limiter-service",
            "THIRD_PARTY_CALL": "third-party-bank-api",
            "DATABASE_QUERY": "transaction-processor",
            "UPDATE_TRANSACTION_STATUS": "transaction-processor",
            "SEND_NOTIFICATION": "notification-service"
        }
        
        api_name = api_map.get(operation, "transaction-processor")
        
        if is_error:
            error_type = random.choice(ERROR_TYPES)
            message = ERROR_MESSAGES[error_type]
            fault_type = ERROR_FAULT_TYPE[error_type]
            level = "ERROR"
            # User faults: 4xx, System faults: 5xx
            if fault_type == "USER_FAULT":
                status_code = random.choice([400, 400, 429, 422])
            else:
                status_code = random.choice([500, 500, 503, 504])
            duration_ms = random.randint(3000, 30000)
            metadata_extra = {
                "error_type": error_type,
                "fault_type": fault_type,
                "stack_trace": f"at {api_name}.process() line {random.randint(100, 500)}"
            }
        else:
            # Generate verbose message with context
            message_template = random.choice(VERBOSE_MESSAGES.get(operation, [
                f"{operation} completed successfully"
            ]))
            
            # Prepare context for message formatting
            format_context = {
                "mobile": context.get("mobile", "REDACTED"),
                "user_id": context.get("user_id", "UNKNOWN"),
                "account": context.get("account", "UNKNOWN"),
                "amount": context.get("amount", 0),
                "balance": context.get("amount", 0) + random.randint(1000, 50000),
                "remaining": random.randint(1000, 50000),
                "fraud_score": round(random.uniform(0.1, 0.9), 2),
                "decision": "APPROVED" if random.random() > 0.1 else "FLAGGED",
                "reason": random.choice(["low_risk_profile", "verified_device", "normal_velocity"]),
                "device_id": f"dev_{random.randint(1000, 9999)}",
                "current": random.randint(1, 50),
                "daily_limit": 100,
                "used_today": random.randint(0, 50),
                "req_id": f"REQ{random.randint(100000, 999999)}",
                "txn_id": context.get("txn_id", "UNKNOWN"),
                "error": random.choice(ERROR_TYPES)
            }
            
            try:
                message = message_template.format(**format_context)
            except KeyError:
                message = message_template
            
            level = "INFO"
            status_code = random.choice([200, 201, 204])
            duration_ms = random.randint(20, 2000)
            metadata_extra = {}
        
        log = {
            "timestamp": timestamp.isoformat(),
            "api_name": api_name,
            "operation": operation,
            "trace_id": trace_id,
            "span_id": span_id,
            "parent_span_id": parent_span_id,
            "user_id": context.get("user_id", "UNKNOWN"),
            "level": level,
            "message": message,
            "duration_ms": duration_ms,
            "status_code": status_code,
            "request_id": str(uuid.uuid4()),
            "ip_address": self.generate_ip_address(),
            "metadata": {
                "environment": "production",
                "version": "2.4.1",
                "region": "ap-south-1",
                "transaction_id": context.get("txn_id", ""),
                **metadata_extra
            }
        }
        
        if is_error:
            log["error_type"] = error_type
            log["fault_type"] = fault_type
        
        return log, span_id
    
    def generate_transaction_trace(self, mobile=None, error_probability=0.15, timestamp=None):
        """
        Generate a complete, realistic transaction trace representing a user's payment journey.
        IMPORTANT: Each trace has AT MOST ONE error. All other logs are INFO level.
        
        Args:
            mobile: Mobile number (generated if not provided)
            error_probability: Probability of generating an error (0.0-1.0)
            timestamp: Base timestamp for the trace
        
        Returns:
            List of log entries for the trace
        """
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        if mobile is None:
            mobile = self.generate_mobile_number()
        
        trace_id = self.generate_trace_id()
        logs = []
        
        # Step 1: Initial request with mobile identifier
        initial_log, parent_span_id, context = self.generate_initial_log(trace_id, mobile, timestamp)
        logs.append(initial_log)
        current_time = timestamp + timedelta(milliseconds=random.randint(50, 150))
        
        # Step 2: Define realistic transaction flow
        transaction_flow = [
            "FETCH_USER_DETAILS",      # Get user from database
            "VALIDATE_ACCOUNT",         # Validate account status
            "CHECK_BALANCE",            # Check sufficient balance
            "RATE_LIMIT_CHECK",         # Check rate limits
            "FRAUD_SCORE_CHECK",        # Fraud detection
            "DATABASE_QUERY",           # Insert transaction record
            "THIRD_PARTY_CALL",         # Call bank API
            "UPDATE_TRANSACTION_STATUS", # Update status
            "SEND_NOTIFICATION"         # Send SMS/email
        ]
        
        # Randomly pick 5-8 operations for variety
        num_operations = random.randint(5, 8)
        selected_operations = random.sample(transaction_flow, min(num_operations, len(transaction_flow)))
        
        # Ensure we always start with user fetch
        if "FETCH_USER_DETAILS" in selected_operations:
            selected_operations.remove("FETCH_USER_DETAILS")
        selected_operations.insert(0, "FETCH_USER_DETAILS")
        
        # DECIDE ONCE: Will this trace have an error?
        will_have_error = random.random() < error_probability
        error_operation_index = None
        
        if will_have_error and len(selected_operations) > 1:
            # Pick ONE random operation to fail (not the first one)
            error_operation_index = random.randint(1, len(selected_operations) - 1)
        
        # Generate logs for each operation
        for i, operation in enumerate(selected_operations):
            # Only this ONE operation will be an error
            is_error = (error_operation_index is not None and i == error_operation_index)
            
            current_time = current_time + timedelta(milliseconds=random.randint(20, 300))
            
            log, span_id = self.generate_internal_log(
                trace_id=trace_id,
                parent_span_id=parent_span_id,
                operation=operation,
                context=context,
                timestamp=current_time,
                is_error=is_error
            )
            
            logs.append(log)
            
            # If error occurs, stop the flow (realistic scenario)
            # No additional error log - just one error per trace
            if is_error:
                break
            
            parent_span_id = span_id
        
        return logs
    
    def push_logs(self, logs):
        """Push logs to Elasticsearch using bulk API for better performance."""
        if not logs:
            return
        
        try:
            from elasticsearch import helpers
            
            # Prepare bulk actions
            actions = [
                {
                    "_index": self.index_name,
                    "_source": log
                }
                for log in logs
            ]
            
            # Bulk insert
            helpers.bulk(self.es, actions, refresh='wait_for')
            
        except Exception as e:
            print(f"✗ Error pushing logs: {e}")
            # Fallback to single inserts
            for log in logs:
                try:
                    self.es.index(index=self.index_name, body=log, refresh='wait_for')
                except Exception as inner_e:
                    print(f"✗ Error pushing single log: {inner_e}")
    
    def generate_continuous_logs(self, duration_seconds=60, logs_per_second=2):
        """
        Generate logs continuously for a specified duration.
        
        Args:
            duration_seconds: How long to generate logs
            logs_per_second: Rate of log generation
        """
        print(f"\n🚀 Starting continuous log generation...")
        print(f"   Duration: {duration_seconds} seconds")
        print(f"   Rate: {logs_per_second} transactions/second")
        print(f"   Target: {ES_HOST}")
        print(f"   Index: {self.index_name}\n")
        
        start_time = time.time()
        total_logs = 0
        total_transactions = 0
        
        while time.time() - start_time < duration_seconds:
            # Generate logs for multiple transactions
            for _ in range(logs_per_second):
                # Generate a transaction trace
                logs = self.generate_transaction_trace()
                self.push_logs(logs)
                
                total_logs += len(logs)
                total_transactions += 1
            
            # Progress indicator
            elapsed = int(time.time() - start_time)
            if elapsed % 10 == 0 and elapsed > 0:
                print(f"⏱  {elapsed}s elapsed - Generated {total_transactions} transactions ({total_logs} log entries)")
            
            time.sleep(1)
        
        print(f"\n✓ Log generation complete!")
        print(f"  Total transactions: {total_transactions}")
        print(f"  Total log entries: {total_logs}")
        print(f"  Time taken: {duration_seconds} seconds")
    
    def generate_batch_logs(self, num_transactions=100, time_range_hours=24, error_probability=0.3, seed=42):
        """
        Generate a batch of historical logs across a time range.
        
        Args:
            num_transactions: Number of transactions to generate
            time_range_hours: Time range to spread logs across (in hours)
            error_probability: Probability of generating errors (0.0-1.0)
            seed: Random seed for deterministic generation (None for random)
        """
        # Set seed for deterministic generation
        if seed is not None:
            random.seed(seed)
            print(f"\n📦 Generating batch logs (DETERMINISTIC - seed={seed})...")
        else:
            print(f"\n📦 Generating batch logs (RANDOM)...")
            
        print(f"   Transactions: {num_transactions}")
        print(f"   Time range: Last {time_range_hours} hours")
        print(f"   Error rate: {int(error_probability * 100)}%")
        print(f"   Target: {ES_HOST}")
        print(f"   Index: {self.index_name}\n")
        
        total_logs = 0
        error_count = 0
        now = datetime.utcnow()
        
        for i in range(num_transactions):
            # Generate random timestamp within the time range
            random_offset = timedelta(hours=random.uniform(0, time_range_hours))
            timestamp = now - random_offset
            
            # Generate transaction trace
            logs = self.generate_transaction_trace(timestamp=timestamp, error_probability=error_probability)
            self.push_logs(logs)
            
            # Count errors
            has_error = any(log.get('level') == 'ERROR' for log in logs)
            if has_error:
                error_count += 1
            
            total_logs += len(logs)
            
            if (i + 1) % 10 == 0:
                print(f"  Generated {i + 1}/{num_transactions} transactions...")
        
        print(f"\n✓ Batch generation complete!")
        print(f"  Total transactions: {num_transactions}")
        print(f"  Transactions with errors: {error_count}")
        print(f"  Total log entries: {total_logs}")
    
    def generate_cof_failure_logs(self, mobile="+917060334334", num_failures=5, time_range_hours=6):
        """
        Generate specific COF transaction failure logs for a mobile number.
        Simulates user attempting COF transactions but failing due to not being on 30-day cycle.
        
        Args:
            mobile: Mobile number for COF failures
            num_failures: Number of COF failure scenarios to generate
            time_range_hours: Time range to spread failures across
        """
        print(f"\n🔴 Generating COF Transaction Failure Logs")
        print(f"   Mobile: {mobile}")
        print(f"   Failures: {num_failures}")
        print(f"   Time range: Last {time_range_hours} hours")
        print(f"   Error: User not on 30-day repayment cycle\n")
        
        now = datetime.utcnow()
        total_logs = 0
        
        # Specific data for mobile 7060334334
        user_uuid = "5837984"
        predefined_txn_ids = ["TXN976171", "TXN976162", "TXN976163", "TXN976164"]
        
        for i in range(num_failures):
            # Generate timestamp
            random_offset = timedelta(hours=random.uniform(0, time_range_hours))
            timestamp = now - random_offset
            
            trace_id = self.generate_trace_id()
            
            # Use predefined transaction IDs if available, otherwise generate new ones
            if i < len(predefined_txn_ids):
                txn_id = predefined_txn_ids[i]
            else:
                txn_id = self.generate_transaction_id()
            
            # Use specific UUID for mobile 7060334334
            if mobile == "+917060334334" or mobile == "7060334334":
                user_id = user_uuid
            else:
                user_id = f"USR{random.randint(100000, 999999)}"
            
            amount = random.randint(500, 5000)
            
            logs = []
            current_time = timestamp
            
            # Log 1: Initial COF transaction request
            span_id_1 = self.generate_span_id()
            log1 = {
                "timestamp": current_time.isoformat(),
                "api_name": "COF transaction",
                "operation": "INITIATE_COF_TRANSACTION",
                "trace_id": trace_id,
                "span_id": span_id_1,
                "identifier": mobile,
                "transaction_id": txn_id,
                "user_id": user_id,
                "level": "INFO",
                "message": f"COF transaction request received | Mobile: {mobile} | Amount: ₹{amount} | Transaction ID: {txn_id} | COF Type: CASH_ON_FULFILLMENT",
                "duration_ms": random.randint(50, 150),
                "status_code": 200,
                "request_id": str(uuid.uuid4()),
                "ip_address": self.generate_ip_address(),
                "metadata": {
                    "environment": "production",
                    "version": "2.4.1",
                    "region": "ap-south-1",
                    "transaction_id": txn_id,
                    "amount": amount,
                    "currency": "INR",
                    "transaction_type": "COF",
                    "channel": "MOBILE_APP"
                }
            }
            logs.append(log1)
            
            # Log 2: Fetch user details
            current_time = current_time + timedelta(milliseconds=random.randint(30, 80))
            span_id_2 = self.generate_span_id()
            log2 = {
                "timestamp": current_time.isoformat(),
                "api_name": "user-service",
                "operation": "FETCH_USER_DETAILS",
                "trace_id": trace_id,
                "span_id": span_id_2,
                "parent_span_id": span_id_1,
                "user_id": user_id,
                "level": "INFO",
                "message": f"Fetching user profile | Mobile: {mobile} | User ID: {user_id} | Account type: STANDARD | Repayment cycle: PAY_BEFORE_USE",
                "duration_ms": random.randint(40, 100),
                "status_code": 200,
                "request_id": str(uuid.uuid4()),
                "ip_address": self.generate_ip_address(),
                "metadata": {
                    "environment": "production",
                    "version": "2.4.1",
                    "region": "ap-south-1",
                    "transaction_id": txn_id,
                    "mobile": mobile,
                    "user_id": user_id,
                    "account_type": "STANDARD",
                    "repayment_cycle": "PAY_BEFORE_USE"
                }
            }
            logs.append(log2)
            
            # Log 3: Check COF eligibility - Exception/Warning
            current_time = current_time + timedelta(milliseconds=random.randint(20, 50))
            span_id_3 = self.generate_span_id()
            log3 = {
                "timestamp": current_time.isoformat(),
                "api_name": "COF transaction",
                "operation": "CHECK_COF_ELIGIBILITY",
                "trace_id": trace_id,
                "span_id": span_id_3,
                "parent_span_id": span_id_2,
                "user_id": user_id,
                "level": "WARN",
                "message": f"COF eligibility check | User: {mobile} | Repayment cycle: PAY_BEFORE_USE | Required: 30_DAY_CYCLE | Eligibility: FAILED | Reason: User not enrolled in 30-day repayment cycle",
                "duration_ms": random.randint(15, 40),
                "status_code": 200,
                "request_id": str(uuid.uuid4()),
                "ip_address": self.generate_ip_address(),
                "metadata": {
                    "environment": "production",
                    "version": "2.4.1",
                    "region": "ap-south-1",
                    "transaction_id": txn_id,
                    "mobile": mobile,
                    "user_id": user_id,
                    "current_cycle": "PAY_BEFORE_USE",
                    "required_cycle": "30_DAY_CYCLE",
                    "eligibility_status": "FAILED",
                    "cof_enabled": False
                }
            }
            logs.append(log3)
            
            # Log 4: Exception log with stack trace
            current_time = current_time + timedelta(milliseconds=random.randint(5, 15))
            span_id_4 = self.generate_span_id()
            log4 = {
                "timestamp": current_time.isoformat(),
                "api_name": "COF transaction",
                "operation": "VALIDATE_COF_TRANSACTION",
                "trace_id": trace_id,
                "span_id": span_id_4,
                "parent_span_id": span_id_3,
                "user_id": user_id,
                "level": "ERROR",
                "message": "COF transaction failed | User not on 30-day repayment cycle | Current cycle: PAY_BEFORE_USE | COF eligibility: INACTIVE",
                "duration_ms": random.randint(3000, 8000),
                "status_code": 400,
                "error_type": "NOT_ON_30_DAY_CYCLE",
                "fault_type": "USER_FAULT",
                "request_id": str(uuid.uuid4()),
                "ip_address": self.generate_ip_address(),
                "metadata": {
                    "environment": "production",
                    "version": "2.4.1",
                    "region": "ap-south-1",
                    "transaction_id": txn_id,
                    "mobile": mobile,
                    "user_id": user_id,
                    "error_type": "NOT_ON_30_DAY_CYCLE",
                    "fault_type": "USER_FAULT",
                    "stack_trace": f"com.lazypay.cof.COFEligibilityException: User not on 30-day cycle\n    at COFService.validateEligibility(COFService.java:{random.randint(150, 250)})\n    at COFService.processCOFTransaction(COFService.java:{random.randint(300, 400)})\n    at TransactionController.handleCOF(TransactionController.java:{random.randint(100, 200)})",
                    "error_code": "COF_ELIGIBILITY_FAILED",
                    "user_action_required": "UPGRADE_TO_30_DAY_CYCLE",
                    "exception_class": "com.lazypay.cof.COFEligibilityException"
                }
            }
            logs.append(log4)
            
            # Log 5: Transaction rollback
            current_time = current_time + timedelta(milliseconds=random.randint(20, 50))
            span_id_5 = self.generate_span_id()
            log5 = {
                "timestamp": current_time.isoformat(),
                "api_name": "transaction-processor",
                "operation": "ROLLBACK_TRANSACTION",
                "trace_id": trace_id,
                "span_id": span_id_5,
                "parent_span_id": span_id_4,
                "user_id": user_id,
                "level": "INFO",
                "message": f"Transaction rolled back | Transaction ID: {txn_id} | Reason: COF_ELIGIBILITY_FAILED | Status: ROLLED_BACK | Duration: {random.randint(100, 300)}ms",
                "duration_ms": random.randint(100, 300),
                "status_code": 200,
                "request_id": str(uuid.uuid4()),
                "ip_address": self.generate_ip_address(),
                "metadata": {
                    "environment": "production",
                    "version": "2.4.1",
                    "region": "ap-south-1",
                    "transaction_id": txn_id,
                    "rollback_reason": "COF_ELIGIBILITY_FAILED",
                    "original_amount": amount,
                    "rollback_status": "SUCCESS"
                }
            }
            logs.append(log5)
            
            # Log 6: Notification sent to user
            current_time = current_time + timedelta(milliseconds=random.randint(30, 100))
            span_id_6 = self.generate_span_id()
            log6 = {
                "timestamp": current_time.isoformat(),
                "api_name": "notification-service",
                "operation": "SEND_FAILURE_NOTIFICATION",
                "trace_id": trace_id,
                "span_id": span_id_6,
                "parent_span_id": span_id_5,
                "user_id": user_id,
                "level": "INFO",
                "message": f"Failure notification sent | Mobile: {mobile} | Type: SMS | Template: COF_FAILURE | Message: 'Your COF transaction failed. Upgrade to 30-day cycle to use COF.'",
                "duration_ms": random.randint(200, 500),
                "status_code": 200,
                "request_id": str(uuid.uuid4()),
                "ip_address": self.generate_ip_address(),
                "metadata": {
                    "environment": "production",
                    "version": "2.4.1",
                    "region": "ap-south-1",
                    "transaction_id": txn_id,
                    "notification_type": "SMS",
                    "template": "COF_FAILURE",
                    "delivery_status": "SENT"
                }
            }
            logs.append(log6)
            
            # Push all logs for this failure journey
            self.push_logs(logs)
            total_logs += len(logs)
            
            print(f"  ✓ Generated COF failure #{i+1} | Trace: {trace_id[:8]}... | Logs: {len(logs)}")
        
        print(f"\n✓ COF failure log generation complete!")
        print(f"  Total COF failure traces: {num_failures}")
        print(f"  Total log entries: {total_logs}")
        print(f"  Mobile: {mobile}")
        print(f"  Error: User not on 30-day repayment cycle")


def main():
    """Main function to run the log generator."""
    print("=" * 60)
    print("Elasticsearch Log Generator")
    print("=" * 60)
    
    try:
        generator = LogGenerator()
        
        # Menu for user selection
        print("\nSelect mode:")
        print("1. Generate batch logs (historical data)")
        print("2. Generate continuous logs (real-time simulation)")
        print("3. Both (batch + continuous)")
        print("4. Generate COF transaction failures (mobile: 7060334334)")
        print("5. All scenarios (batch + continuous + COF failures)")
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == "1":
            num_transactions = int(input("Number of transactions (default 100): ") or "100")
            time_range = int(input("Time range in hours (default 24): ") or "24")
            generator.generate_batch_logs(num_transactions, time_range)
        
        elif choice == "2":
            duration = int(input("Duration in seconds (default 60): ") or "60")
            rate = int(input("Transactions per second (default 2): ") or "2")
            generator.generate_continuous_logs(duration, rate)
        
        elif choice == "3":
            # First generate batch logs
            print("\n--- Phase 1: Historical Data ---")
            generator.generate_batch_logs(num_transactions=50, time_range_hours=24)
            
            # Then continuous logs
            print("\n--- Phase 2: Real-time Simulation ---")
            generator.generate_continuous_logs(duration_seconds=30, logs_per_second=2)
        
        elif choice == "4":
            # Generate COF failure logs
            mobile = input("Mobile number (default +917060334334): ").strip() or "+917060334334"
            num_failures = int(input("Number of COF failures (default 5): ") or "5")
            time_range = int(input("Time range in hours (default 6): ") or "6")
            generator.generate_cof_failure_logs(mobile=mobile, num_failures=num_failures, time_range_hours=time_range)
        
        elif choice == "5":
            # All scenarios
            print("\n--- Phase 1: Historical Data ---")
            generator.generate_batch_logs(num_transactions=50, time_range_hours=24)
            
            print("\n--- Phase 2: COF Transaction Failures ---")
            generator.generate_cof_failure_logs(mobile="+917060334334", num_failures=8, time_range_hours=12)
            
            print("\n--- Phase 3: Real-time Simulation ---")
            generator.generate_continuous_logs(duration_seconds=30, logs_per_second=2)
        
        else:
            print("Invalid choice. Running default: batch mode with 100 transactions")
            generator.generate_batch_logs()
        
        print("\n✓ All done! Check Kibana at http://localhost:5601")
        
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user. Exiting...")
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()

