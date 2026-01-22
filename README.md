# RBI NEFT Data Download Automation

This setup automatically downloads and consolidates RBI NEFT-enabled bank branch data every month.

## 📅 Schedule
- **Frequency**: Monthly
- **Day**: 1st of every month
- **Time**: 9:00 AM

## 🎮 Quick Commands

### From Warp Terminal:
```bash
# Check automation status
~/rbi_neft_data/manage_automation.sh status

# Enable automation
~/rbi_neft_data/manage_automation.sh start

# Disable automation
~/rbi_neft_data/manage_automation.sh stop

# Run download manually now
~/rbi_neft_data/manage_automation.sh test

# View logs
~/rbi_neft_data/manage_automation.sh logs
```

### Shorter Aliases (Add to ~/.zshrc):
```bash
alias rbi-status="~/rbi_neft_data/manage_automation.sh status"
alias rbi-start="~/rbi_neft_data/manage_automation.sh start"
alias rbi-stop="~/rbi_neft_data/manage_automation.sh stop"
alias rbi-run="~/rbi_neft_data/manage_automation.sh test"
alias rbi-logs="~/rbi_neft_data/manage_automation.sh logs"
```

## 📂 Output Files
All downloaded data is saved to: `~/rbi_neft_data/`
- `consolidated_neft_data.xlsx` - Excel format (19 MB)
- `consolidated_neft_data.csv` - CSV format (31 MB)
- `bank_001.xlsx` through `bank_233.xlsx` - Individual bank files

## 📊 Data Information
- **Total Banks**: 233
- **Total Branches**: ~177,000
- **Columns**: BANK, IFSC, BRANCH, ADDRESS, CITY, STATE, PHONE, etc.

## 🔧 Technical Details

### Files Created:
1. `~/download_and_consolidate.py` - Python script for downloading
2. `~/rbi_neft_data/run_download.sh` - Wrapper script
3. `~/rbi_neft_data/manage_automation.sh` - Management script
4. `~/Library/LaunchAgents/com.rbi.neft.download.plist` - macOS scheduler config

### Log Files:
- `download_log.txt` - Completion timestamps
- `download_output.log` - Standard output
- `download_error.log` - Error messages

## 🚨 Troubleshooting

### Automation not running?
```bash
# Check if job is loaded
launchctl list | grep com.rbi.neft

# Reload the job
launchctl unload ~/Library/LaunchAgents/com.rbi.neft.download.plist
launchctl load ~/Library/LaunchAgents/com.rbi.neft.download.plist
```

### Check logs:
```bash
~/rbi_neft_data/manage_automation.sh logs
```

### Test manually:
```bash
~/rbi_neft_data/manage_automation.sh test
```

## 🔄 Changing Schedule

Edit the schedule in: `~/Library/LaunchAgents/com.rbi.neft.download.plist`

```xml
<key>StartCalendarInterval</key>
<dict>
    <key>Day</key>
    <integer>1</integer>      <!-- Day of month (1-31) -->
    <key>Hour</key>
    <integer>9</integer>       <!-- Hour (0-23) -->
    <key>Minute</key>
    <integer>0</integer>       <!-- Minute (0-59) -->
</dict>
```

After editing, reload:
```bash
launchctl unload ~/Library/LaunchAgents/com.rbi.neft.download.plist
launchctl load ~/Library/LaunchAgents/com.rbi.neft.download.plist
```

## 📖 Data Source
Reserve Bank of India - NEFT Enabled Bank Branches
https://rbi.org.in/scripts/bs_viewcontent.aspx?Id=2009
