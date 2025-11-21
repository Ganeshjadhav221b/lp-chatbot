#!/bin/bash
# Quick script to generate COF transaction failure logs

cd "$(dirname "$0")"

echo "=================================================="
echo "🔴 Generating COF Transaction Failure Logs"
echo "=================================================="
echo ""
echo "Mobile: 7060334334"
echo "Error: User not on 30-day repayment cycle"
echo ""

# Run the Python script
python3 generate_cof_failures.py

echo ""
echo "✅ Done! Check Kibana at http://localhost:5601"

