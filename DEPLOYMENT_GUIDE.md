# Deployment Guide: Supabase + Vercel API

Complete step-by-step guide to deploy the RBI NEFT API.

## 📋 Prerequisites

- GitHub account
- Supabase account (free tier)
- Vercel account (free tier)
- Git installed locally

---

## Part 1: Setup Supabase Database

### Step 1: Create Supabase Project

1. Go to [supabase.com](https://supabase.com) and sign in
2. Click **"New Project"**
3. Fill in project details:
   - **Name**: `rbi-neft-api`
   - **Database Password**: (generate a strong password - save it!)
   - **Region**: Choose closest to you
4. Click **"Create new project"** (takes ~2 minutes)

### Step 2: Run Database Schema

1. In Supabase dashboard, go to **SQL Editor** (left sidebar)
2. Click **"New query"**
3. Copy entire content from `supabase_schema.sql`
4. Paste into the editor
5. Click **"Run"** or press `Cmd/Ctrl + Enter`
6. ✅ You should see "Success. No rows returned"

### Step 3: Get Supabase Credentials

1. Go to **Project Settings** (gear icon bottom left)
2. Click **API** tab
3. Copy these values (you'll need them later):
   - **Project URL** (e.g., `https://xxx.supabase.co`)
   - **anon/public** key
   - **service_role** key (⚠️ Keep secret!)

---

## Part 2: Upload Data to Supabase

### Step 1: Install Dependencies

```bash
cd ~/rbi_neft_data
source venv/bin/activate
pip install supabase-py
```

### Step 2: Set Environment Variables

```bash
export SUPABASE_URL="https://your-project.supabase.co"
export SUPABASE_SERVICE_KEY="your-service-role-key"
```

### Step 3: Upload Data

```bash
python upload_to_supabase.py upload consolidated_neft_data.csv
```

This will:
- Read the CSV file
- Clean and normalize data
- Upload ~177K records in batches
- Take approximately 5-10 minutes

### Step 4: Generate API Key

```bash
python upload_to_supabase.py genkey "default-api-key"
```

**Save the generated API key securely!** You'll need it to test the API.

---

## Part 3: Deploy to Vercel

### Step 1: Install Vercel CLI

```bash
npm install -g vercel
```

### Step 2: Login to Vercel

```bash
vercel login
```

Follow the prompts to authenticate.

### Step 3: Set Environment Variables in Vercel

```bash
cd ~/rbi_neft_data

vercel env add SUPABASE_URL
# Paste your Supabase URL when prompted

vercel env add SUPABASE_ANON_KEY
# Paste your anon/public key

vercel env add SUPABASE_SERVICE_KEY
# Paste your service_role key
```

Choose **Production, Preview, and Development** for all variables.

### Step 4: Deploy to Vercel

```bash
vercel --prod
```

Follow the prompts:
- **Set up and deploy?** → Yes
- **Which scope?** → Your account
- **Link to existing project?** → No
- **Project name?** → `rbi-neft-api` (or your choice)
- **Directory?** → `./` (current directory)
- **Override settings?** → No

Wait for deployment to complete (~2-3 minutes).

### Step 5: Test Your API

```bash
# Replace with your deployed URL and API key
curl -H "X-API-Key: your_generated_api_key" \
  "https://rbi-neft-api.vercel.app/api/ifsc?code=SBIN0001234"
```

You should get a JSON response!

---

## Part 4: Update README with API URL

1. Open `API_DOCUMENTATION.md`
2. Replace `https://your-project.vercel.app` with your actual Vercel URL
3. Commit and push changes:

```bash
git add API_DOCUMENTATION.md
git commit -m "Update API documentation with deployment URL"
git push origin main
```

---

## 🔧 Configuration

### Adjust Rate Limits

To change rate limits for API keys:

1. Go to Supabase dashboard
2. Navigate to **Table Editor** → **api_keys**
3. Find your API key
4. Edit `rate_limit_per_minute` column
5. Save changes

### Create Additional API Keys

```bash
python upload_to_supabase.py genkey "production-key"
python upload_to_supabase.py genkey "development-key"
python upload_to_supabase.py genkey "partner-key"
```

---

## 🔄 Monthly Data Updates

### Manual Update

1. Run the download automation:
```bash
~/rbi_neft_data/manage_automation.sh test
```

2. Upload to Supabase:
```bash
cd ~/rbi_neft_data
source venv/bin/activate
export SUPABASE_URL="your-url"
export SUPABASE_SERVICE_KEY="your-key"
python upload_to_supabase.py upload consolidated_neft_data.csv
```

### Automated Updates (Optional)

You can set up GitHub Actions to automatically update Supabase monthly:

1. Add Supabase credentials as GitHub Secrets
2. Create `.github/workflows/update-data.yml`
3. Schedule monthly runs

---

## 📊 Monitoring

### Check API Usage

Query the `api_usage` table in Supabase to see:
- Request count by endpoint
- Response times
- Error rates
- API key usage patterns

```sql
SELECT 
  endpoint,
  COUNT(*) as request_count,
  AVG(response_time_ms) as avg_response_time,
  COUNT(CASE WHEN status_code >= 400 THEN 1 END) as errors
FROM api_usage
WHERE timestamp > NOW() - INTERVAL '24 hours'
GROUP BY endpoint;
```

### Vercel Analytics

1. Go to your Vercel dashboard
2. Select your project
3. View **Analytics** tab for:
   - Request volume
   - Response times
   - Error rates
   - Geographic distribution

---

## 🐛 Troubleshooting

### API Returns 500 Error

1. Check Vercel logs:
```bash
vercel logs
```

2. Verify environment variables:
```bash
vercel env ls
```

3. Ensure Supabase credentials are correct

### Authentication Fails

1. Verify API key exists in database:
   - Go to Supabase → **Table Editor** → **api_keys**
   - Check if key_hash exists and `is_active = true`

2. Test API key generation:
```bash
python upload_to_supabase.py genkey "test-key"
```

### Rate Limit Issues

1. Check current rate limit:
   - Supabase → **Table Editor** → **api_keys**
   - View `rate_limit_per_minute` column

2. Increase if needed (max recommended: 1000/min)

### CORS Errors

CORS is already enabled in the code. If issues persist:
- Clear browser cache
- Check browser console for specific error
- Ensure `X-API-Key` header is being sent

---

## 🚀 Performance Optimization

### Database Indexing

All necessary indexes are created by `supabase_schema.sql`. To verify:

```sql
SELECT indexname, indexdef 
FROM pg_indexes 
WHERE tablename = 'neft_branches';
```

### Caching (Advanced)

For high-traffic APIs, consider:
1. Vercel Edge Caching
2. Redis caching layer
3. CDN for static responses

---

## 🔒 Security Best Practices

1. **Never commit API keys** to Git
2. **Rotate keys regularly** (every 3-6 months)
3. **Monitor for abuse** via usage logs
4. **Use HTTPS only** (Vercel provides this by default)
5. **Keep service_role key secret** (never expose in client-side code)

---

## 📞 Need Help?

- **Supabase Docs**: https://supabase.com/docs
- **Vercel Docs**: https://vercel.com/docs
- **GitHub Issues**: https://github.com/gouravbaldewa2/rbi-neft-data-automation/issues

---

## ✅ Deployment Checklist

- [ ] Supabase project created
- [ ] Database schema executed
- [ ] Data uploaded to Supabase
- [ ] API key generated
- [ ] Vercel CLI installed
- [ ] Environment variables set in Vercel
- [ ] API deployed to Vercel
- [ ] API tested successfully
- [ ] Documentation updated with deployment URL
- [ ] Changes pushed to GitHub

**Congratulations! Your API is live! 🎉**
