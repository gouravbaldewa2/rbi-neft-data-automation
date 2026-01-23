"""
API endpoint for IFSC code lookup
GET /api/ifsc?code=SBIN0001234
"""

from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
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
        """Handle GET request for IFSC lookup"""
        start_time = datetime.now()
        
        # Authenticate request
        api_key_info = authenticate_request(self)
        if not api_key_info:
            return  # Error response already sent
        
        # Parse query parameters
        parsed_url = urlparse(self.path)
        params = parse_qs(parsed_url.query)
        
        ifsc_code = params.get('code', [None])[0]
        
        if not ifsc_code:
            error_response(self, 400, 'IFSC code is required. Use ?code=IFSC_CODE')
            return
        
        # Normalize IFSC code (uppercase, strip whitespace)
        ifsc_code = ifsc_code.upper().strip()
        
        try:
            # Query Supabase
            supabase = get_supabase_client()
            response = supabase.table('neft_branches')\
                .select('ifsc_code, bank_name, branch_name, address, city, district, state, std_code, phone')\
                .eq('ifsc_code', ifsc_code)\
                .execute()
            
            # Calculate response time
            response_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            
            if response.data and len(response.data) > 0:
                # IFSC found
                branch_data = response.data[0]
                result = {
                    'success': True,
                    'exists': True,
                    'data': branch_data,
                    'response_time_ms': response_time_ms
                }
                status_code = 200
            else:
                # IFSC not found
                result = {
                    'success': True,
                    'exists': False,
                    'message': f'IFSC code {ifsc_code} not found in database',
                    'response_time_ms': response_time_ms
                }
                status_code = 404
            
            # Log API usage
            log_api_usage(
                api_key_info['id'],
                f'/api/ifsc?code={ifsc_code}',
                get_client_ip(self),
                response_time_ms,
                status_code
            )
            
            # Send response
            json_response(self, status_code, result)
            
        except Exception as e:
            response_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            print(f"Error querying database: {e}")
            
            # Log error
            log_api_usage(
                api_key_info['id'],
                f'/api/ifsc?code={ifsc_code}',
                get_client_ip(self),
                response_time_ms,
                500
            )
            
            error_response(self, 500, 'Internal server error')
