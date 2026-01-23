#!/usr/bin/env python3
"""
Upload RBI NEFT data to Supabase database
"""

import pandas as pd
import os
from supabase import create_client, Client
from datetime import datetime
import hashlib

# Supabase credentials (set as environment variables)
SUPABASE_URL = os.environ.get('SUPABASE_URL')
SUPABASE_KEY = os.environ.get('SUPABASE_SERVICE_KEY')

def get_supabase_client() -> Client:
    """Create and return Supabase client"""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
    return create_client(SUPABASE_URL, SUPABASE_KEY)

def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names to match database schema"""
    # Map various column names to standard names
    column_mapping = {
        'BANK': 'bank_name',
        'BANK NAME': 'bank_name',
        'BANK_NAME': 'bank_name',
        'Bank_Name': 'bank_name',
        'IFSC': 'ifsc_code',
        'IFSC_CODE': 'ifsc_code',
        'IFSC CODE': 'ifsc_code',
        'BRANCH': 'branch_name',
        'BRANCH_NAME': 'branch_name',
        'BRANCH NAME': 'branch_name',
        'OFFICE': 'branch_name',
        'ADDRESS': 'address',
        'CITY': 'city',
        'CITY1': 'city',
        'CITY_1': 'city',
        'CITY2': 'city',
        'CITY_2': 'city',
        'DISTRICT': 'district',
        'STATE': 'state',
        'STD CODE': 'std_code',
        'STD_CODE': 'std_code',
        'PHONE': 'phone',
        'PHONE_NO': 'phone'
    }
    
    # Rename columns
    df = df.rename(columns=column_mapping)
    
    # Select only columns that exist in our schema
    available_columns = ['bank_name', 'ifsc_code', 'branch_name', 'address', 
                        'city', 'district', 'state', 'std_code', 'phone']
    df = df[[col for col in available_columns if col in df.columns]]
    
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and prepare data for upload"""
    # Replace NaN with None (NULL in database)
    df = df.where(pd.notnull(df), None)
    
    # Remove duplicates based on IFSC code
    df = df.drop_duplicates(subset=['ifsc_code'], keep='first')
    
    # Remove rows without IFSC code
    df = df[df['ifsc_code'].notna()]
    
    # Strip whitespace from string columns
    string_columns = df.select_dtypes(include=['object']).columns
    for col in string_columns:
        df[col] = df[col].str.strip() if df[col].dtype == 'object' else df[col]
    
    return df

def upload_data(supabase: Client, csv_file: str, batch_size: int = 1000):
    """Upload data from CSV to Supabase in batches"""
    print(f"Reading CSV file: {csv_file}")
    df = pd.read_csv(csv_file)
    
    print(f"Original data shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    
    # Normalize and clean data
    df = normalize_column_names(df)
    df = clean_data(df)
    
    print(f"Cleaned data shape: {df.shape}")
    print(f"Normalized columns: {df.columns.tolist()}")
    
    # Convert DataFrame to list of dicts
    records = df.to_dict('records')
    
    # Clear existing data
    print("Clearing existing data...")
    try:
        supabase.table('neft_branches').delete().neq('id', 0).execute()
    except Exception as e:
        print(f"Warning: Could not clear existing data: {e}")
    
    # Upload in batches
    total_records = len(records)
    print(f"Uploading {total_records} records in batches of {batch_size}...")
    
    successful_uploads = 0
    failed_uploads = 0
    
    for i in range(0, total_records, batch_size):
        batch = records[i:i + batch_size]
        try:
            response = supabase.table('neft_branches').insert(batch).execute()
            successful_uploads += len(batch)
            print(f"Progress: {min(i + batch_size, total_records)}/{total_records} ({(min(i + batch_size, total_records)/total_records)*100:.1f}%)")
        except Exception as e:
            print(f"Error uploading batch {i//batch_size + 1}: {e}")
            failed_uploads += len(batch)
    
    print(f"\n✓ Upload complete!")
    print(f"  Successful: {successful_uploads}")
    print(f"  Failed: {failed_uploads}")
    
    # Update metadata
    try:
        unique_banks = df['bank_name'].nunique()
        metadata = {
            'total_banks': int(unique_banks),
            'total_branches': int(len(df)),
            'last_updated': datetime.now().isoformat()
        }
        supabase.table('data_metadata').insert(metadata).execute()
        print(f"\n✓ Metadata updated: {unique_banks} banks, {len(df)} branches")
    except Exception as e:
        print(f"Warning: Could not update metadata: {e}")

def generate_api_key(key_name: str, supabase: Client):
    """Generate a new API key and store its hash"""
    import secrets
    
    # Generate a secure random key
    api_key = f"rbi_neft_{secrets.token_urlsafe(32)}"
    
    # Hash the key for storage
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    
    # Store in database
    try:
        data = {
            'key_hash': key_hash,
            'key_name': key_name,
            'is_active': True,
            'rate_limit_per_minute': 100
        }
        supabase.table('api_keys').insert(data).execute()
        print(f"\n✓ API Key created: {key_name}")
        print(f"  Key: {api_key}")
        print(f"  ⚠️  Save this key securely - it won't be shown again!")
    except Exception as e:
        print(f"Error creating API key: {e}")

def main():
    """Main execution function"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python upload_to_supabase.py <command> [args]")
        print("\nCommands:")
        print("  upload <csv_file>    - Upload data from CSV file")
        print("  genkey <key_name>    - Generate a new API key")
        sys.exit(1)
    
    command = sys.argv[1]
    supabase = get_supabase_client()
    
    if command == 'upload':
        if len(sys.argv) < 3:
            print("Error: CSV file path required")
            sys.exit(1)
        csv_file = sys.argv[2]
        upload_data(supabase, csv_file)
    
    elif command == 'genkey':
        if len(sys.argv) < 3:
            print("Error: Key name required")
            sys.exit(1)
        key_name = sys.argv[2]
        generate_api_key(key_name, supabase)
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
