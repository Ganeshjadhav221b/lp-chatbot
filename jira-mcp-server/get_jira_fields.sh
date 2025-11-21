#!/bin/bash
#
# Script to fetch Jira custom field configuration
# This helps you find the correct values for jira_config.json
#

set -e

echo "=========================================="
echo "Jira Custom Fields Discovery"
echo "=========================================="
echo ""

# Load from mcp.json
if [ -f "mcp.json" ]; then
    JIRA_SERVER=$(python3 -c "import json; print(json.load(open('mcp.json'))['env']['JIRA_SERVER'])" 2>/dev/null)
    JIRA_EMAIL=$(python3 -c "import json; print(json.load(open('mcp.json'))['env']['JIRA_EMAIL'])" 2>/dev/null)
    JIRA_API_TOKEN=$(python3 -c "import json; print(json.load(open('mcp.json'))['env']['JIRA_API_TOKEN'])" 2>/dev/null)
    PROJECT_KEY=$(python3 -c "import json; print(json.load(open('jira_config.json' if __import__('os').path.exists('jira_config.json') else 'mcp.json'))['env' if __import__('os').path.exists('mcp.json') else 'project_key'])" 2>/dev/null || echo "PRSU")
else
    echo "❌ mcp.json not found!"
    exit 1
fi

echo "Server: $JIRA_SERVER"
echo "Email: $JIRA_EMAIL"
echo "Project: $PROJECT_KEY"
echo ""

# Fetch create metadata
echo "Fetching field metadata from Jira..."
echo ""

RESPONSE=$(curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" \
  "$JIRA_SERVER/rest/api/2/issue/createmeta?projectKeys=$PROJECT_KEY&expand=projects.issuetypes.fields")

# Save full response
echo "$RESPONSE" | python3 -m json.tool > jira_fields_full.json
echo "✅ Full metadata saved to: jira_fields_full.json"
echo ""

# Extract relevant fields
echo "=========================================="
echo "Custom Fields Information"
echo "=========================================="
echo ""

python3 << 'EOF'
import json
import sys

try:
    with open('jira_fields_full.json', 'r') as f:
        data = json.load(f)
    
    # Navigate to fields
    projects = data.get('projects', [])
    if not projects:
        print("❌ No projects found or access denied")
        sys.exit(1)
    
    project = projects[0]
    issuetypes = project.get('issuetypes', [])
    
    # Find Bug issue type
    bug_type = None
    for it in issuetypes:
        if it.get('name') == 'Bug':
            bug_type = it
            break
    
    if not bug_type:
        print("⚠️  Bug issue type not found, using first issue type")
        bug_type = issuetypes[0] if issuetypes else {}
    
    fields = bug_type.get('fields', {})
    
    # Target custom fields
    target_fields = {
        'customfield_10294': 'Component / POD',
        'customfield_10327': 'Product Category',
        'customfield_10318': 'Source'
    }
    
    print("REQUIRED CUSTOM FIELDS:")
    print("="*60)
    print("")
    
    for field_id, field_label in target_fields.items():
        if field_id in fields:
            field_data = fields[field_id]
            print(f"Field: {field_label}")
            print(f"ID: {field_id}")
            print(f"Required: {field_data.get('required', False)}")
            
            # Check for allowed values
            if 'allowedValues' in field_data:
                print("Allowed Values:")
                for val in field_data['allowedValues'][:10]:  # Show first 10
                    if isinstance(val, dict):
                        print(f"  - {val.get('name', val.get('value', str(val)))}")
                    else:
                        print(f"  - {val}")
            else:
                print("Type: Free text or check Jira UI for values")
            
            print("")
        else:
            print(f"⚠️  Field {field_id} ({field_label}) not found in metadata")
            print(f"   This might be a conditional field or requires different permissions")
            print("")
    
    # Priority field
    if 'priority' in fields:
        print("="*60)
        print("PRIORITY FIELD:")
        print("="*60)
        print("")
        priority_field = fields['priority']
        if 'allowedValues' in priority_field:
            print("Available Priorities:")
            for prio in priority_field['allowedValues']:
                print(f"  - Name: {prio.get('name')}, ID: {prio.get('id')}")
        print("")
    
    print("="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("")
    print("1. Review the allowed values above")
    print("2. Edit jira_config.json with the correct values")
    print("3. Update custom_fields section with valid values from above")
    print("4. Update priority IDs if they differ")
    print("")
    print("Example jira_config.json snippet:")
    print("")
    print('''{
    "custom_fields": {
        "component_pod": {
            "field_id": "customfield_10294",
            "value": "YOUR_VALUE_FROM_ABOVE"
        },
        "product_category": {
            "field_id": "customfield_10327",
            "value": "YOUR_VALUE_FROM_ABOVE"
        },
        "source": {
            "field_id": "customfield_10318",
            "value": "YOUR_VALUE_FROM_ABOVE"
        }
    }
}''')
    print("")

except FileNotFoundError:
    print("❌ jira_fields_full.json not found")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error parsing fields: {e}")
    sys.exit(1)
EOF

echo ""
echo "Full field data available in: jira_fields_full.json"
echo "You can inspect it for more details."
echo ""

