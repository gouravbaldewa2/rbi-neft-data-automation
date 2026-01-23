"""
Authentication and rate limiting utilities for the API
"""

from http.server import BaseHTTPRequestHandler
import os
import hashlib
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from supabase import create_client, Client

# Supabase client
SUPABASE_URL = os.environ.get('SUPABASE_URL')
SUPABASE_KEY = os.environ.get('SUPABASE_ANON_KEY')

def get_supabase_client() -> Client:
    """Get Supabase client"""
    return create_client(SUPABASE_URL, SUPABASE_KEY)

def set_cors_headers(handler: BaseHTTPRequestHandler):
    """Set CORS headers for cross-origin requests"""
    handler.send_header('Access-Control-Allow-Origin', '*')
    handler.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
    handler.send_header('Access-Control-Allow-Headers', 'Content-Type, X-API-Key')
    handler.send_header('Access-Control-Max-Age', '86400')

def json_response(handler: BaseHTTPRequestHandler, status_code: int, data: Dict[Any, Any]):
    """Send JSON response with proper headers"""
    handler.send_response(status_code)
    handler.send_header('Content-Type', 'application/json')
    set_cors_headers(handler)
    handler.end_headers()
    handler.wfile.write(json.dumps(data).encode())

def error_response(handler: BaseHTTPRequestHandler, status_code: int, message: str):
    """Send error response"""
    json_response(handler, status_code, {
        'error': True,
        'message': message,
        'status': status_code
    })

def verify_api_key(api_key: str) -> Optional[Dict[str, Any]]:
    """Verify API key and return key info if valid"""
    if not api_key:
        return None
    
    # Hash the provided key
    key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    
    try:
        supabase = get_supabase_client()
        response = supabase.table('api_keys')\
            .select('*')\
            .eq('key_hash', key_hash)\
            .eq('is_active', True)\
            .execute()
        
        if response.data and len(response.data) > 0:
            # Update last used timestamp
            key_id = response.data[0]['id']
            supabase.table('api_keys')\
                .update({'last_used_at': datetime.now().isoformat()})\
                .eq('id', key_id)\
                .execute()
            
            return response.data[0]
        return None
    except Exception as e:
        print(f"Error verifying API key: {e}")
        return None

def check_rate_limit(api_key_info: Dict[str, Any], ip_address: str) -> bool:
    """
    Check if request is within rate limit
    Returns True if allowed, False if rate limit exceeded
    """
    try:
        supabase = get_supabase_client()
        api_key_id = api_key_info['id']
        rate_limit = api_key_info.get('rate_limit_per_minute', 100)
        
        # Check requests in last minute
        one_minute_ago = (datetime.now() - timedelta(minutes=1)).isoformat()
        
        response = supabase.table('api_usage')\
            .select('id', count='exact')\
            .eq('api_key_id', api_key_id)\
            .gte('timestamp', one_minute_ago)\
            .execute()
        
        request_count = response.count if response.count else 0
        
        return request_count < rate_limit
    except Exception as e:
        print(f"Error checking rate limit: {e}")
        # Allow request if rate limit check fails (fail open)
        return True

def log_api_usage(api_key_id: int, endpoint: str, ip_address: str, 
                 response_time_ms: int, status_code: int):
    """Log API usage for analytics and monitoring"""
    try:
        supabase = get_supabase_client()
        data = {
            'api_key_id': api_key_id,
            'endpoint': endpoint,
            'ip_address': ip_address,
            'response_time_ms': response_time_ms,
            'status_code': status_code
        }
        supabase.table('api_usage').insert(data).execute()
    except Exception as e:
        print(f"Error logging API usage: {e}")

def extract_api_key(handler: BaseHTTPRequestHandler) -> Optional[str]:
    """Extract API key from request headers"""
    return handler.headers.get('X-API-Key')

def get_client_ip(handler: BaseHTTPRequestHandler) -> str:
    """Get client IP address"""
    # Check for forwarded IP first (behind proxy/load balancer)
    forwarded = handler.headers.get('X-Forwarded-For')
    if forwarded:
        return forwarded.split(',')[0].strip()
    
    real_ip = handler.headers.get('X-Real-IP')
    if real_ip:
        return real_ip
    
    # Fallback to direct connection
    return handler.client_address[0] if handler.client_address else 'unknown'

def authenticate_request(handler: BaseHTTPRequestHandler) -> Optional[Dict[str, Any]]:
    """
    Authenticate request and check rate limit
    Returns API key info if authenticated, None otherwise
    """
    api_key = extract_api_key(handler)
    
    if not api_key:
        error_response(handler, 401, 'API key required. Include X-API-Key header.')
        return None
    
    # Verify API key
    api_key_info = verify_api_key(api_key)
    if not api_key_info:
        error_response(handler, 403, 'Invalid or inactive API key')
        return None
    
    # Check rate limit
    ip_address = get_client_ip(handler)
    if not check_rate_limit(api_key_info, ip_address):
        rate_limit = api_key_info.get('rate_limit_per_minute', 100)
        error_response(handler, 429, f'Rate limit exceeded. Maximum {rate_limit} requests per minute.')
        return None
    
    return api_key_info
