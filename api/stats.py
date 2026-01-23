"""
API endpoint for database statistics
GET /api/stats
"""

from http.server import BaseHTTPRequestHandler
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
        """Handle GET request for database stats"""
        start_time = datetime.now()
        
        # Authenticate request
        api_key_info = authenticate_request(self)
        if not api_key_info:
            return
        
        try:
            supabase = get_supabase_client()
            
            # Get latest metadata
            metadata_response = supabase.table('data_metadata')\
                .select('*')\
                .order('last_updated', desc=True)\
                .limit(1)\
                .execute()
            
            response_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            
            if metadata_response.data and len(metadata_response.data) > 0:
                metadata = metadata_response.data[0]
                result = {
                    'success': True,
                    'stats': {
                        'total_banks': metadata.get('total_banks'),
                        'total_branches': metadata.get('total_branches'),
                        'last_updated': metadata.get('last_updated'),
                        'data_source': metadata.get('data_source')
                    },
                    'response_time_ms': response_time_ms
                }
            else:
                result = {
                    'success': True,
                    'stats': {
                        'total_banks': 'N/A',
                        'total_branches': 'N/A',
                        'last_updated': None,
                        'data_source': 'RBI - https://rbi.org.in/scripts/bs_viewcontent.aspx?Id=2009'
                    },
                    'message': 'Metadata not available yet',
                    'response_time_ms': response_time_ms
                }
            
            # Log API usage
            log_api_usage(
                api_key_info['id'],
                '/api/stats',
                get_client_ip(self),
                response_time_ms,
                200
            )
            
            json_response(self, 200, result)
            
        except Exception as e:
            response_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            print(f"Error fetching stats: {e}")
            
            log_api_usage(
                api_key_info['id'],
                '/api/stats',
                get_client_ip(self),
                response_time_ms,
                500
            )
            
            error_response(self, 500, 'Internal server error')
