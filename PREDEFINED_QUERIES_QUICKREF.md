# Predefined Queries - Quick Reference

## 🚀 Fast Path Queries (1 second response time)

These queries execute instantly without Confluence search or SQL generation:

---

## 💰 Outstanding Balance

**What you can ask:**
- "What is my outstanding?"
- "What's my outstanding?"
- "Show me my outstanding"
- "Show my outstanding"
- "Outstanding amount"
- "Outstanding balance"
- "How much do I owe?"
- "How much I owe?"
- "My current outstanding"
- "My current balance"
- "My current dues"

**What you get:**
- Total outstanding amount
- LazyPay outstanding
- Credit line outstanding
- Cash on Fulfillment (COF) outstanding
- EMI outstanding

---

## 📊 Last N Transactions

**What you can ask:**
- "Show my last 5 transactions"
- "Show me my last 10 transactions"
- "Get my last 3 transactions"
- "Get me my last 20 transactions"
- "Recent 5 transactions"
- "Last 10 transactions"
- "5 recent transactions"

**What you get:**
- Transaction ID
- Transaction type
- Amount
- Status
- Transaction date
- Merchant name

**Note:** If you don't specify a number, defaults to last 10 transactions

---

## ⚠️ Last Late Fee

**What you can ask:**
- "Last late fee"
- "Recent late fee"
- "Latest late fee"
- "When was last late fee?"
- "When was the last late fee?"
- "Last time late fee was charged"
- "Last time late fee was applied"

**What you get:**
- Late fee ID
- Amount
- Applied date
- Outstanding amount at that time
- Status

---

## 👤 Account Status

**What you can ask:**
- "What is my account status?"
- "What's my account status?"
- "Show my account status"
- "Account status"
- "Status of my account"
- "My account info"
- "My account information"

**What you get:**
- Account status (active, suspended, etc.)
- Credit limit
- Available limit
- KYC status
- Account created date
- Last active date

---

## 💳 Credit Limit

**What you can ask:**
- "What is my credit limit?"
- "What's my credit limit?"
- "What is my limit?"
- "Show my credit limit"
- "Show my limit"
- "Available credit limit"
- "Available limit"
- "How much credit do I have?"
- "How much credit I have?"
- "My credit limit"
- "My limit"

**What you get:**
- Total credit limit
- Available limit
- Used limit

---

## 💸 Payment History

**What you can ask:**
- "Show my payment history"
- "Show me my payment history"
- "Get my payment history"
- "Get me my payment history"
- "Last 5 payments"
- "Last 10 payments"
- "Recent 5 payments"
- "Recent 10 payments"
- "Payment history"

**What you get:**
- Payment ID
- Amount
- Payment date
- Payment method
- Status
- Transaction reference

**Note:** If you don't specify a number, defaults to last 10 payments

---

## 🐌 Complex Queries (Standard Workflow - 9-16 seconds)

These queries require Confluence search and will take longer:

❌ **Not predefined (uses standard workflow):**
- "Why was my transaction declined?"
- "How does LazyPay work?"
- "Explain the late fee policy"
- "Transaction failed with error code XYZ"
- "Can I increase my credit limit?"
- "How to link my bank account?"
- "What are the eligibility criteria?"

These queries will:
1. Search Confluence for guidance
2. May generate custom SQL queries
3. May search logs in Kibana
4. May create Jira tickets for tracking

---

## ⚡ Performance Comparison

| Query Type | Response Time | Example |
|-----------|---------------|---------|
| **Predefined** | ~1 second | "What is my outstanding?" |
| **Standard** | 9-16 seconds | "Why was my transaction declined?" |

**Tip:** For fastest results, use the exact phrases listed above!

---

## 📝 Tips for Fast Responses

1. **Use simple, direct questions** for account data
2. **Specify numbers** when asking for transactions/payments (e.g., "last 5")
3. **Predefined queries work best** for:
   - Current status/balance checks
   - Historical transaction lookups
   - Account information queries
4. **Complex troubleshooting** will always take longer (requires analysis)

---

## 🔒 Security Note

All queries are automatically filtered to your account (user_uuid). You can only access your own data.

---

**Last Updated:** November 21, 2025  
**Total Predefined Queries:** 6  
**Coverage:** ~60-70% of common user queries

