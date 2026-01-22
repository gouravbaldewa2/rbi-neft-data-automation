#!/bin/bash
# RBI NEFT Data Download Automation Script

# Set working directory
cd /Users/gouravbaldewa/rbi_neft_data

# Activate virtual environment
source venv/bin/activate

# Run the Python script
python3 /Users/gouravbaldewa/rbi_neft_data/download_and_consolidate.py

# Log completion
echo "$(date): RBI NEFT data download completed" >> /Users/gouravbaldewa/rbi_neft_data/download_log.txt
