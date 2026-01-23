"""
API endpoint for searching branches
GET /api/search?bank=State Bank&city=Mumbai&limit=10
"""

from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.utils.auth import (
    authenticate_request, json_response, error_response,
    get_client_ip, log_api_usage, get_supabase_client
)

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        """Handle preflight CORS requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-API-Key')
        self.send_header('Access-Control-Max-Age', '86400')
        self.end_headers()
    
    def do_GET(self):
        """Handle GET request for branch search"""
        start_time = datetime.now()
        
        # Authenticate request
        api_key_info = authenticate_request(self)
        if not api_key_info:
            return
        
        # Parse query parameters
        parsed_url = urlparse(self.path)
        params = parse_qs(parsed_url.query)
        
        bank = params.get('bank', [None])[0]
        city = params.get('city', [None])[0]
        state = params.get('state', [None])[0]
        limit = int(params.get('limit', [50])[0])
        
        # Limit maximum results
        if limit > 100:
            limit = 100
        
        try:
            supabase = get_supabase_client()
            query = supabase.table('neft_branches')\
                .select('ifsc_code, bank_name, branch_name, city, district, state')
            
            # Apply filters
            if bank:
                query = query.ilike('bank_name', f'%{bank}%')
            if city:
                query = query.ilike('city', f'%{city}%')
            if state:
                query = query.ilike('state', f'%{state}%')
            
            # Execute query with limit
            response = query.limit(limit).execute()
            
            response_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            
            result = {
                'success': True,
                'count': len(response.data),
                'limit': limit,
                'data': response.data,
                'response_time_ms': response_time_ms
            }
            
            # Log API usage
            log_api_usage(
                api_key_info['id'],
                '/api/search',
                get_client_ip(self),
                response_time_ms,
                200
            )
            
            json_response(self, 200, result)
            
        except Exception as e:
            response_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            print(f"Error searching database: {e}")
            
            log_api_usage(
                api_key_info['id'],
                '/api/search',
                get_client_ip(self),
                response_time_ms,
                500
            )
            
            error_response(self, 500, 'Internal server error')
