#!/bin/bash

# Google Ads Weekly Audit Runner
# This script runs the weekly audit automation

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the audit
echo "Starting Google Ads Weekly Audit..."
echo "Time: $(date)"
echo "---"

python3 src/main.py

EXIT_CODE=$?

echo "---"
echo "Audit completed with exit code: $EXIT_CODE"
echo "End time: $(date)"

exit $EXIT_CODE
