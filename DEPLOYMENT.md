# 🚀 Railway Deployment Guide

Complete step-by-step guide to deploy the AI Watermark Remover on Railway.

## Prerequisites

- [Railway account](https://railway.app) (free tier available)
- [GitHub account](https://github.com) (for code hosting)
- Git installed on your computer

## 📋 Deployment Steps

### Method 1: GitHub Integration (Recommended)

#### Step 1: Push Code to GitHub

1. **Create a new repository on GitHub**
   - Go to [github.com/new](https://github.com/new)
   - Name it `watermark-remover`
   - Make it public or private
   - Don't initialize with README (we have one)

2. **Push your code**
   ```bash
   cd watermark-remover
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/watermark-remover.git
   git push -u origin main
   ```

#### Step 2: Deploy on Railway

1. **Login to Railway**
   - Go to [railway.app](https://railway.app)
   - Sign up or login with GitHub

2. **Create New Project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your `watermark-remover` repository

3. **Configure Deployment**
   - Railway will auto-detect Python and FastAPI
   - Configuration from `railway.json` will be used automatically
   - No manual configuration needed!

4. **Wait for Build**
   - First build takes 2-5 minutes
   - Watch the build logs in Railway dashboard
   - Green checkmark = successful deployment

5. **Get Your URL**
   - Click "Settings" → "Domains"
   - Railway provides a free subdomain: `xxx.railway.app`
   - Or add your custom domain

6. **Test Your Deployment**
   - Visit your Railway URL
   - Upload a test video
   - Verify processing works

### Method 2: Railway CLI

#### Step 1: Install Railway CLI

```bash
npm install -g @railway/cli
```

Or using Homebrew (Mac):
```bash
brew install railway
```

#### Step 2: Login

```bash
railway login
```

This opens a browser window for authentication.

#### Step 3: Initialize Project

```bash
cd watermark-remover
railway init
```

Select "Create new project" and give it a name.

#### Step 4: Deploy

```bash
railway up
```

This command:
- Uploads your code to Railway
- Installs dependencies
- Starts the application

#### Step 5: Open in Browser

```bash
railway open
```

## 🔧 Configuration

### Environment Variables (Optional)

Railway automatically sets `PORT`. Add others if needed:

1. **In Railway Dashboard:**
   - Go to project → Variables
   - Add variables:
     - `MAX_UPLOAD_SIZE=100`
     - `MAX_VIDEO_DURATION=300`
     - `DEBUG=False`

2. **Via CLI:**
   ```bash
   railway variables set MAX_UPLOAD_SIZE=100
   railway variables set MAX_VIDEO_DURATION=300
   ```

### Resource Limits

**Free Tier:**
- 512MB RAM
- 1GB Disk
- $5 credit per month
- Good for: testing, light usage

**Pro Tier ($20/month):**
- 8GB RAM
- 100GB Disk
- Unlimited usage
- Good for: production, heavy processing

### Optimize for Free Tier

To make the most of the free tier:

1. **Limit video size:**
   ```python
   # In .env
   MAX_UPLOAD_SIZE=50  # Reduce to 50MB
   MAX_VIDEO_DURATION=120  # Limit to 2 minutes
   ```

2. **Reduce memory usage:**
   - Process smaller batches
   - Lower sample frame count

## 🔍 Monitoring

### View Logs

**Dashboard:**
- Click on deployment
- Go to "Logs" tab
- Real-time logs appear here

**CLI:**
```bash
railway logs
```

### Health Check

Railway uses the `/api/health` endpoint automatically.

Test it:
```bash
curl https://your-app.railway.app/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "Watermark Remover API",
  "version": "1.0.0"
}
```

## 🛑 Troubleshooting

### Build Fails

**Problem:** Dependencies fail to install

**Solution:**
```bash
# Ensure requirements.txt is correct
# Try locally first:
pip install -r requirements.txt
```

### Application Crashes

**Check logs:**
```bash
railway logs
```

Common issues:
- Out of memory → Upgrade plan or reduce video size limits
- Port binding → Railway sets $PORT automatically, don't hardcode

### Slow Processing

**Free tier limitations:**
- Limited CPU
- No GPU access
- Solution: Upgrade to Pro or reduce video length limit

### Files Not Persisting

Railway's file system is ephemeral. That's okay for this app because:
- Files are meant to be temporary
- Cleanup happens every 24 hours
- For permanent storage, use Railway volumes (Pro feature)

## 📊 Scaling

### Horizontal Scaling

Railway Pro supports multiple replicas:
```bash
railway scale replicas=3
```

### Database (Optional)

For production, replace in-memory task storage with Redis:

1. **Add Redis service:**
   ```bash
   railway add redis
   ```

2. **Update code to use Redis**
   ```python
   # Install: pip install redis
   import redis
   r = redis.from_url(os.getenv('REDIS_URL'))
   ```

## 🔒 Security

### HTTPS

Railway provides HTTPS automatically for all deployments.

### Environment Variables

Never commit `.env` to Git. Set variables in Railway dashboard.

### CORS

The app allows all origins by default. For production:

```python
# In main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 💰 Cost Estimation

**Free Tier:**
- $5 credit/month
- ~$0.01 per hour = 500 hours free
- Good for: 500-1000 video processings/month

**Pro Tier ($20/month):**
- Unlimited usage
- Better performance
- Good for: thousands of videos/month

## 🎯 Custom Domain

1. **Get a domain** (Namecheap, GoDaddy, etc.)

2. **In Railway:**
   - Settings → Domains → Custom Domain
   - Enter your domain: `watermark-remover.com`

3. **In your DNS provider:**
   - Add CNAME record:
     - Name: `@` or `www`
     - Value: `your-app.railway.app`
   - Wait for DNS propagation (5-60 minutes)

## ✅ Post-Deployment Checklist

- [ ] Application is accessible via Railway URL
- [ ] Health check endpoint returns 200
- [ ] Can upload a test video
- [ ] Processing completes successfully
- [ ] Can download the result
- [ ] Logs show no errors
- [ ] (Optional) Custom domain is configured
- [ ] (Optional) Environment variables are set

## 🆘 Getting Help

- **Railway Discord:** [discord.gg/railway](https://discord.gg/railway)
- **Railway Docs:** [docs.railway.app](https://docs.railway.app)
- **Project Issues:** Create an issue on GitHub

---

🎉 **Congratulations!** Your watermark remover is now live on Railway!
