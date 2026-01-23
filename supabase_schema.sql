-- RBI NEFT Bank Branches Database Schema

-- Create main table for bank branches
CREATE TABLE IF NOT EXISTS neft_branches (
    id BIGSERIAL PRIMARY KEY,
    bank_name TEXT NOT NULL,
    ifsc_code TEXT UNIQUE NOT NULL,
    branch_name TEXT,
    address TEXT,
    city TEXT,
    district TEXT,
    state TEXT,
    std_code TEXT,
    phone TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for fast lookups
CREATE INDEX IF NOT EXISTS idx_ifsc_code ON neft_branches(ifsc_code);
CREATE INDEX IF NOT EXISTS idx_bank_name ON neft_branches(bank_name);
CREATE INDEX IF NOT EXISTS idx_city ON neft_branches(city);
CREATE INDEX IF NOT EXISTS idx_state ON neft_branches(state);
CREATE INDEX IF NOT EXISTS idx_bank_city ON neft_branches(bank_name, city);

-- Create full-text search index for branch search
CREATE INDEX IF NOT EXISTS idx_branch_name_search ON neft_branches USING gin(to_tsvector('english', branch_name));

-- Create API keys table
CREATE TABLE IF NOT EXISTS api_keys (
    id BIGSERIAL PRIMARY KEY,
    key_hash TEXT UNIQUE NOT NULL,
    key_name TEXT NOT NULL,
    created_by TEXT,
    is_active BOOLEAN DEFAULT true,
    rate_limit_per_minute INTEGER DEFAULT 100,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_used_at TIMESTAMP WITH TIME ZONE
);

-- Create API usage tracking table
CREATE TABLE IF NOT EXISTS api_usage (
    id BIGSERIAL PRIMARY KEY,
    api_key_id BIGINT REFERENCES api_keys(id),
    endpoint TEXT NOT NULL,
    ip_address TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    response_time_ms INTEGER,
    status_code INTEGER
);

-- Create metadata table for tracking updates
CREATE TABLE IF NOT EXISTS data_metadata (
    id SERIAL PRIMARY KEY,
    total_banks INTEGER,
    total_branches INTEGER,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    data_source TEXT DEFAULT 'RBI - https://rbi.org.in/scripts/bs_viewcontent.aspx?Id=2009'
);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_neft_branches_updated_at 
    BEFORE UPDATE ON neft_branches 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Create view for public API responses (excluding sensitive data)
CREATE OR REPLACE VIEW neft_branches_public AS
SELECT 
    ifsc_code,
    bank_name,
    branch_name,
    address,
    city,
    district,
    state,
    std_code,
    phone
FROM neft_branches;

-- Grant permissions (adjust based on your Supabase setup)
-- ALTER TABLE neft_branches ENABLE ROW LEVEL SECURITY;
-- CREATE POLICY "Allow public read access" ON neft_branches FOR SELECT USING (true);
