#!/bin/bash

# Test script to get sample search parameters
echo "🧪 Sample Search Parameters"
echo "===================================="
echo ""

# Get sample data from logs
echo "📊 Fetching sample transaction..."
SAMPLE_DATA=$(curl -s 'http://localhost:9200/application-logs/_search?size=1&q=identifier:*&sort=timestamp:desc&pretty' | python3 -c "
import sys, json
from datetime import datetime, timedelta
data = json.load(sys.stdin)
if data['hits']['total']['value'] > 0:
    log = data['hits']['hits'][0]['_source']
    # Parse UTC timestamp
    ts_utc = datetime.fromisoformat(log['timestamp'].replace('Z', ''))
    # Convert to IST (UTC + 5:30)
    ts_ist = ts_utc + timedelta(hours=5, minutes=30)
    time_ist = ts_ist.strftime('%Y-%m-%dT%H:%M:%S')
    time_utc = ts_utc.strftime('%Y-%m-%dT%H:%M:%S')
    print(f\"{log.get('identifier', 'N/A')}|{log.get('transaction_id', 'N/A')}|{time_ist}|{time_utc}\")
")

if [ -z "$SAMPLE_DATA" ]; then
    echo "❌ No logs found"
    exit 1
fi

MOBILE=$(echo $SAMPLE_DATA | cut -d'|' -f1)
TXN_ID=$(echo $SAMPLE_DATA | cut -d'|' -f2)
TIME_IST=$(echo $SAMPLE_DATA | cut -d'|' -f3)
TIME_UTC=$(echo $SAMPLE_DATA | cut -d'|' -f4)

echo "✓ Sample transaction found:"
echo "  Mobile: $MOBILE"
echo "  TXN ID: $TXN_ID"
echo "  Time (IST): $TIME_IST"
echo "  Time (UTC): $TIME_UTC"
echo ""

# Show example search parameters
echo "📝 Copy these values for testing:"
echo ""
echo "Search by Mobile:"
echo "  Identifier: ${MOBILE:3}"  # Remove +91 prefix
echo "  Time (IST): $TIME_IST"
echo ""
echo "Search by TXN ID:"
echo "  Identifier: $TXN_ID"
echo "  Time (IST): $TIME_IST"
echo ""
echo "✅ Searches ±10 minutes around the time (auto-converts IST to UTC)"

