#!/bin/bash

# Gacha Record - macOS Setup Script
# Run this once to set up the project

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "🚀 Setting up Gacha Record..."

# Make launcher executable
chmod +x launcher.sh

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.12 or later."
    echo "Download from: https://www.python.org/downloads/"
    exit 1
fi

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Run: ./launcher.sh"
echo "2. Open browser to: http://127.0.0.1:5173"
echo ""
