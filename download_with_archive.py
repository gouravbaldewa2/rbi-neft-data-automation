#!/usr/bin/env python3
"""
Enhanced download script with historical archiving and change tracking
"""

import pandas as pd
import os
from datetime import datetime
from pathlib import Path
import shutil

def archive_previous_data():
    """Archive the current data before downloading new data"""
    archive_dir = Path.home() / "rbi_neft_data" / "archives"
    archive_dir.mkdir(exist_ok=True)
    
    current_csv = Path.home() / "rbi_neft_data" / "consolidated_neft_data.csv"
    
    if current_csv.exists():
        # Get file modification date
        mod_time = datetime.fromtimestamp(current_csv.stat().st_mtime)
        archive_name = f"consolidated_neft_data_{mod_time.strftime('%Y-%m-%d')}.csv"
        archive_path = archive_dir / archive_name
        
        # Copy to archive
        shutil.copy2(current_csv, archive_path)
        print(f"✓ Archived previous data to: {archive_path}")
        return archive_path
    else:
        print("No previous data to archive")
        return None

def compare_with_previous(current_csv, previous_csv):
    """Compare current data with previous version"""
    if not previous_csv or not previous_csv.exists():
        print("No previous data for comparison")
        return
    
    print("\n=== Change Analysis ===")
    
    # Read both files
    df_current = pd.read_csv(current_csv, low_memory=False)
    df_previous = pd.read_csv(previous_csv, low_memory=False)
    
    # Find IFSC column
    ifsc_col = None
    for col in df_current.columns:
        if 'IFSC' in col.upper():
            ifsc_col = col
            break
    
    if not ifsc_col:
        print("Error: IFSC column not found")
        return
    
    # Get IFSC sets
    current_ifsc = set(df_current[ifsc_col].dropna())
    previous_ifsc = set(df_previous[ifsc_col].dropna())
    
    # Calculate changes
    added_ifsc = current_ifsc - previous_ifsc
    removed_ifsc = previous_ifsc - current_ifsc
    
    print(f"\nIFSC Changes:")
    print(f"  Added: {len(added_ifsc)}")
    print(f"  Removed: {len(removed_ifsc)}")
    print(f"  Net Change: {len(added_ifsc) - len(removed_ifsc)}")
    
    # Analyze by bank
    if len(added_ifsc) > 0:
        added_branches = df_current[df_current[ifsc_col].isin(added_ifsc)]
        bank_col = 'Bank_Name' if 'Bank_Name' in added_branches.columns else None
        
        if bank_col:
            print(f"\nNew Branches by Bank:")
            bank_counts = added_branches[bank_col].value_counts()
            for bank, count in bank_counts.items():
                print(f"  {bank}: +{count} branches")
    
    if len(removed_ifsc) > 0:
        removed_branches = df_previous[df_previous[ifsc_col].isin(removed_ifsc)]
        bank_col = 'Bank_Name' if 'Bank_Name' in removed_branches.columns else None
        
        if bank_col:
            print(f"\nRemoved Branches by Bank:")
            bank_counts = removed_branches[bank_col].value_counts()
            for bank, count in bank_counts.items():
                print(f"  {bank}: -{count} branches")
    
    # Save change report
    report_dir = Path.home() / "rbi_neft_data" / "change_reports"
    report_dir.mkdir(exist_ok=True)
    
    report_file = report_dir / f"changes_{datetime.now().strftime('%Y-%m-%d')}.txt"
    with open(report_file, 'w') as f:
        f.write(f"RBI NEFT Data Change Report\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Previous Data: {previous_csv.name}\n")
        f.write(f"Current Data: {current_csv.name}\n\n")
        f.write(f"IFSC Changes:\n")
        f.write(f"  Added: {len(added_ifsc)}\n")
        f.write(f"  Removed: {len(removed_ifsc)}\n")
        f.write(f"  Net Change: {len(added_ifsc) - len(removed_ifsc)}\n\n")
        
        if len(added_ifsc) > 0:
            f.write("Added IFSC Codes:\n")
            for ifsc in sorted(added_ifsc):
                f.write(f"  {ifsc}\n")
        
        if len(removed_ifsc) > 0:
            f.write("\nRemoved IFSC Codes:\n")
            for ifsc in sorted(removed_ifsc):
                f.write(f"  {ifsc}\n")
    
    print(f"\n✓ Change report saved to: {report_file}")

def main():
    """Main function"""
    print("Starting enhanced download with archiving...")
    
    # Archive previous data
    previous_archive = archive_previous_data()
    
    # Run the regular download
    import subprocess
    script_path = Path.home() / "rbi_neft_data" / "run_download.sh"
    result = subprocess.run([str(script_path)], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✓ Download completed successfully")
        
        # Compare with previous
        current_csv = Path.home() / "rbi_neft_data" / "consolidated_neft_data.csv"
        if previous_archive:
            compare_with_previous(current_csv, previous_archive)
    else:
        print("✗ Download failed")
        print(result.stderr)

if __name__ == "__main__":
    main()
