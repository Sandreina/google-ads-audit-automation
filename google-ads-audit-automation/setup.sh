#!/bin/bash

# Setup script for Google Ads Audit Automation

echo "=========================================="
echo "Google Ads Audit Automation - Setup"
echo "=========================================="
echo ""

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check Python version
echo "1. Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "   ✓ $PYTHON_VERSION found"
else
    echo "   ✗ Python 3 not found. Please install Python 3.8 or higher"
    exit 1
fi

# Create virtual environment
echo ""
echo "2. Creating virtual environment..."
if [ -d "venv" ]; then
    echo "   ⊗ Virtual environment already exists"
else
    python3 -m venv venv
    echo "   ✓ Virtual environment created"
fi

# Activate and install dependencies
echo ""
echo "3. Installing dependencies..."
source venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo "   ✓ Dependencies installed"

# Create logs directory
echo ""
echo "4. Creating logs directory..."
mkdir -p logs
echo "   ✓ Logs directory ready"

# Check configuration
echo ""
echo "5. Checking configuration..."
if grep -q "REPLACE_WITH_YOUR_ASANA_API_TOKEN" config/accounts.yaml; then
    echo "   ⚠️  Asana API token not configured"
    echo "      Edit config/accounts.yaml to add your token"
    echo "      Get token from: https://app.asana.com/0/developer-console"
else
    echo "   ✓ Asana API token configured"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Configure Asana API token (if not done):"
echo "   nano config/accounts.yaml"
echo ""
echo "2. Test the automation:"
echo "   ./run-audit.sh"
echo ""
echo "3. Set up weekly cron job:"
echo "   crontab -e"
echo "   Add: 0 9 * * 1 $SCRIPT_DIR/run-audit.sh >> $SCRIPT_DIR/logs/cron.log 2>&1"
echo ""
echo "See README.md for detailed instructions"
echo ""
