# RBI NEFT API Documentation

Public API for querying RBI NEFT-enabled bank branch data with 233 banks and 177,000+ branches.

## 🚀 Base URL

```
https://your-project.vercel.app
```

## 🔐 Authentication

All API requests require an API key passed in the `X-API-Key` header.

```bash
curl -H "X-API-Key: your_api_key_here" \
  https://your-project.vercel.app/api/ifsc?code=SBIN0001234
```

### Getting an API Key

Contact the API administrator to request an API key.

## 📊 Rate Limiting

- **Default Rate Limit**: 100 requests per minute per API key
- **Response Headers**: Rate limit info included in response
- **429 Status**: Returned when rate limit is exceeded

## 🌐 CORS

CORS is enabled for all origins. You can make requests from any web application.

## 📡 API Endpoints

### 1. IFSC Code Lookup

Check if an IFSC code exists and get branch details.

**Endpoint**: `GET /api/ifsc`

**Parameters**:
- `code` (required): IFSC code to lookup

**Example Request**:
```bash
curl -H "X-API-Key: your_api_key" \
  "https://your-project.vercel.app/api/ifsc?code=SBIN0001234"
```

**Success Response** (200):
```json
{
  "success": true,
  "exists": true,
  "data": {
    "ifsc_code": "SBIN0001234",
    "bank_name": "State Bank of India",
    "branch_name": "Mumbai Main Branch",
    "address": "123 Main Street, Fort",
    "city": "Mumbai",
    "district": "Mumbai",
    "state": "Maharashtra",
    "std_code": "022",
    "phone": "22661234"
  },
  "response_time_ms": 45
}
```

**Not Found Response** (404):
```json
{
  "success": true,
  "exists": false,
  "message": "IFSC code INVALID123 not found in database",
  "response_time_ms": 32
}
```

---

### 2. Search Branches

Search for branches by bank name, city, or state.

**Endpoint**: `GET /api/search`

**Parameters**:
- `bank` (optional): Bank name (partial match)
- `city` (optional): City name (partial match)
- `state` (optional): State name (partial match)
- `limit` (optional): Maximum results (default: 50, max: 100)

**Example Request**:
```bash
curl -H "X-API-Key: your_api_key" \
  "https://your-project.vercel.app/api/search?bank=HDFC&city=Delhi&limit=10"
```

**Response** (200):
```json
{
  "success": true,
  "count": 10,
  "limit": 10,
  "data": [
    {
      "ifsc_code": "HDFC0001234",
      "bank_name": "HDFC Bank",
      "branch_name": "Connaught Place",
      "city": "New Delhi",
      "district": "Central Delhi",
      "state": "Delhi"
    },
    ...
  ],
  "response_time_ms": 67
}
```

---

### 3. Database Statistics

Get statistics about the database.

**Endpoint**: `GET /api/stats`

**Example Request**:
```bash
curl -H "X-API-Key: your_api_key" \
  https://your-project.vercel.app/api/stats
```

**Response** (200):
```json
{
  "success": true,
  "stats": {
    "total_banks": 233,
    "total_branches": 177379,
    "last_updated": "2025-12-31T00:00:00Z",
    "data_source": "RBI - https://rbi.org.in/scripts/bs_viewcontent.aspx?Id=2009"
  },
  "response_time_ms": 23
}
```

---

## ❌ Error Responses

### 400 Bad Request
```json
{
  "error": true,
  "message": "IFSC code is required. Use ?code=IFSC_CODE",
  "status": 400
}
```

### 401 Unauthorized
```json
{
  "error": true,
  "message": "API key required. Include X-API-Key header.",
  "status": 401
}
```

### 403 Forbidden
```json
{
  "error": true,
  "message": "Invalid or inactive API key",
  "status": 403
}
```

### 429 Too Many Requests
```json
{
  "error": true,
  "message": "Rate limit exceeded. Maximum 100 requests per minute.",
  "status": 429
}
```

### 500 Internal Server Error
```json
{
  "error": true,
  "message": "Internal server error",
  "status": 500
}
```

---

## 💻 Code Examples

### JavaScript (fetch)
```javascript
const apiKey = 'your_api_key_here';

async function checkIFSC(ifscCode) {
  const response = await fetch(
    `https://your-project.vercel.app/api/ifsc?code=${ifscCode}`,
    {
      headers: {
        'X-API-Key': apiKey
      }
    }
  );
  
  const data = await response.json();
  return data;
}

checkIFSC('SBIN0001234').then(console.log);
```

### Python
```python
import requests

API_KEY = 'your_api_key_here'
BASE_URL = 'https://your-project.vercel.app'

def check_ifsc(ifsc_code):
    headers = {'X-API-Key': API_KEY}
    response = requests.get(
        f'{BASE_URL}/api/ifsc',
        params={'code': ifsc_code},
        headers=headers
    )
    return response.json()

result = check_ifsc('SBIN0001234')
print(result)
```

### cURL
```bash
# Check IFSC
curl -H "X-API-Key: your_api_key" \
  "https://your-project.vercel.app/api/ifsc?code=SBIN0001234"

# Search branches
curl -H "X-API-Key: your_api_key" \
  "https://your-project.vercel.app/api/search?bank=ICICI&city=Bangalore&limit=5"

# Get stats
curl -H "X-API-Key: your_api_key" \
  "https://your-project.vercel.app/api/stats"
```

---

## 📈 Response Times

- Average response time: **50-100ms**
- IFSC lookup (indexed): **~30-50ms**
- Search queries: **~60-150ms**
- Stats endpoint: **~20-40ms**

---

## 🛡️ Security Features

- ✅ API Key Authentication
- ✅ Rate Limiting (per API key)
- ✅ CORS Enabled
- ✅ Request Logging
- ✅ Usage Analytics
- ✅ Secure Headers

---

## 📊 Data Coverage

- **Total Banks**: 233
- **Total Branches**: 177,379
- **Data Source**: Reserve Bank of India
- **Update Frequency**: Monthly (1st of every month)
- **Last Updated**: Check `/api/stats` endpoint

---

## 🔄 Data Updates

The database is automatically updated on the 1st of every month with the latest data from RBI.

---

## 📞 Support

For API access, rate limit increases, or technical issues, please contact:
- GitHub: [gouravbaldewa2/rbi-neft-data-automation](https://github.com/gouravbaldewa2/rbi-neft-data-automation)
- Issues: https://github.com/gouravbaldewa2/rbi-neft-data-automation/issues

---

## ⚖️ License & Terms

- This API provides public data from the Reserve Bank of India
- Data is provided "as-is" without warranty
- Do not abuse the API or attempt to circumvent rate limits
- Commercial usage allowed with proper attribution
