#!/bin/bash

echo "=========================================="
echo "🚀 Starting LazyPay Web App"
echo "=========================================="
echo ""

# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Check if Python is available
if command -v python3 &> /dev/null; then
    echo "✅ Using Python HTTP Server"
    echo ""
    echo "📱 App will be available at:"
    echo "   http://localhost:8000"
    echo ""
    echo "💡 Tip: Open in mobile view (DevTools > Toggle Device Toolbar)"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo ""
    echo "=========================================="
    echo ""
    
    cd "$DIR"
    python3 -m http.server 8000
    
elif command -v php &> /dev/null; then
    echo "✅ Using PHP HTTP Server"
    echo ""
    echo "📱 App will be available at:"
    echo "   http://localhost:8000"
    echo ""
    echo "💡 Tip: Open in mobile view (DevTools > Toggle Device Toolbar)"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo ""
    echo "=========================================="
    echo ""
    
    cd "$DIR"
    php -S localhost:8000
    
else
    echo "⚠️  No suitable HTTP server found"
    echo ""
    echo "Opening directly in browser..."
    echo ""
    
    # Try to open in default browser
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open "$DIR/index.html"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open "$DIR/index.html"
    else
        echo "Please open index.html manually in your browser"
    fi
fi

