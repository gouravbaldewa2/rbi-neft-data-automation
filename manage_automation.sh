#!/bin/bash
# RBI NEFT Download Automation Manager

PLIST_PATH="$HOME/Library/LaunchAgents/com.rbi.neft.download.plist"
LABEL="com.rbi.neft.download"

case "$1" in
    start)
        echo "Loading automation job..."
        launchctl load "$PLIST_PATH"
        echo "✓ Automation enabled - will run on 1st of every month at 9:00 AM"
        ;;
    stop)
        echo "Unloading automation job..."
        launchctl unload "$PLIST_PATH"
        echo "✓ Automation disabled"
        ;;
    status)
        if launchctl list | grep -q "$LABEL"; then
            echo "✓ Automation is ENABLED"
            echo "  Schedule: 1st of every month at 9:00 AM"
            echo ""
            echo "Next scheduled runs (approximate):"
            python3 -c "
from datetime import datetime, timedelta
import calendar

now = datetime.now()
for i in range(3):
    year = now.year
    month = now.month + i
    if month > 12:
        month = month - 12
        year += 1
    next_run = datetime(year, month, 1, 9, 0)
    if next_run > now:
        print(f'  - {next_run.strftime(\"%B %d, %Y at %I:%M %p\")}')
"
        else
            echo "✗ Automation is DISABLED"
        fi
        ;;
    test)
        echo "Running download manually..."
        bash "$HOME/rbi_neft_data/run_download.sh"
        ;;
    logs)
        echo "=== Recent Download Log ==="
        tail -20 "$HOME/rbi_neft_data/download_log.txt" 2>/dev/null || echo "No logs yet"
        echo ""
        echo "=== Recent Errors ==="
        tail -20 "$HOME/rbi_neft_data/download_error.log" 2>/dev/null || echo "No errors"
        ;;
    *)
        echo "RBI NEFT Download Automation Manager"
        echo ""
        echo "Usage: $0 {start|stop|status|test|logs}"
        echo ""
        echo "Commands:"
        echo "  start   - Enable monthly automation"
        echo "  stop    - Disable automation"
        echo "  status  - Check if automation is running"
        echo "  test    - Run download manually now"
        echo "  logs    - View recent logs"
        exit 1
        ;;
esac
