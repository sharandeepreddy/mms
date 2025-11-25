# Render Deployment Guide - Step by Step

## 🚀 Deploy to Render.com (Free Tier Available!)

### Prerequisites
- ✅ GitHub account
- ✅ Render.com account (sign up at https://render.com)
- ✅ Groq API Key

---

## Step 1: Push Your Code to GitHub

1. **Create a new repository on GitHub:**
   - Go to https://github.com/new
   - Name it: `rotor-ai-fault-detection`
   - Keep it **Private** or **Public** (your choice)
   - Don't initialize with README (we already have one)
   - Click "Create repository"

2. **Push your code:**
   ```powershell
   # In your project directory
   cd C:\Users\11\Desktop\rotor-ai-api-frontend
   
   # Initialize git (if not already done)
   git init
   
   # Add all files
   git add .
   
   # Commit
   git commit -m "Initial commit - ML fault detection with RAG"
   
   # Add remote (replace YOUR_USERNAME with your GitHub username)
   git remote add origin https://github.com/YOUR_USERNAME/rotor-ai-fault-detection.git
   
   # Push to GitHub
   git push -u origin main
   ```

---

## Step 2: Deploy Backend on Render

1. **Go to Render Dashboard:**
   - Visit: https://dashboard.render.com/
   - Click "New +" → "Web Service"

2. **Connect Repository:**
   - Click "Connect account" to link GitHub
   - Select your `rotor-ai-fault-detection` repository
   - Click "Connect"

3. **Configure Backend Service:**
   - **Name**: `rotor-ai-backend`
   - **Region**: Choose closest to you (e.g., Ohio/Oregon)
   - **Branch**: `main`
   - **Root Directory**: Leave empty
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

4. **Set Environment Variables:**
   - Click "Advanced" → "Add Environment Variable"
   - Add:
     ```
     Key: GROQ_API_KEY
     Value: your_groq_api_key_here
     ```

5. **Choose Plan:**
   - Select **Free** (good for testing)
   - Click "Create Web Service"

6. **Wait for deployment** (~5-10 minutes)
   - Watch the logs
   - Once you see "Application startup complete", copy the URL
   - Your backend URL will be like: `https://rotor-ai-backend.onrender.com`

---

## Step 3: Deploy Frontend on Render

1. **Create Another Web Service:**
   - Click "New +" → "Web Service" again
   - Select same repository

2. **Configure Frontend Service:**
   - **Name**: `rotor-ai-frontend`
   - **Region**: Same as backend
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run frontend/streamlit_app.py --server.port $PORT --server.address 0.0.0.0`

3. **Set Environment Variables:**
   - Add:
     ```
     Key: BACKEND_BASE_URL
     Value: https://rotor-ai-backend.onrender.com
     ```
     (Replace with YOUR actual backend URL from Step 2)

4. **Choose Plan:**
   - Select **Free**
   - Click "Create Web Service"

5. **Wait for deployment** (~5-10 minutes)
   - Your frontend URL will be like: `https://rotor-ai-frontend.onrender.com`

---

## Step 4: Test Your Deployment

1. **Open your frontend URL** in browser
2. **Upload a PDF** in Knowledge Base Management
3. **Upload CSV data** and run prediction
4. **Check if AI explanation appears**
5. **Test the chat feature**

---

## 🎯 Important Notes

### Free Tier Limitations:
- ⚠️ **Cold starts**: Services sleep after 15 min of inactivity (first request takes ~1 min to wake up)
- ⚠️ **750 hours/month**: Free tier limit (enough for one service 24/7)
- ⚠️ **Large models**: Your ML models (~20MB) might make deployments slow
- ⚠️ **No persistent storage**: ChromaDB will reset on each deploy (see solution below)

### Solutions for Free Tier:

**1. Keep Services Awake (Optional):**
   - Use a service like [UptimeRobot](https://uptimerobot.com/) to ping your app every 14 minutes
   - This prevents cold starts

**2. Persistent Vector Database:**
   The free tier doesn't have persistent disk. Options:
   
   **Option A: Use Pinecone (Free Tier):**
   - Sign up at https://www.pinecone.io/
   - Update `app/rag.py` to use Pinecone instead of ChromaDB
   
   **Option B: Re-upload PDFs after each deploy:**
   - Just re-upload your PDFs when needed
   - Simple but manual

**3. Reduce Model Size (If deployment is too slow):**
   - Deploy only 1-2 models instead of all 5
   - Comment out model loading in `app/main.py`

---

## 🔧 Troubleshooting

### Backend won't start:
- Check logs in Render dashboard
- Verify `GROQ_API_KEY` is set correctly
- Ensure `requirements.txt` has all dependencies

### Frontend can't connect to backend:
- Verify `BACKEND_BASE_URL` is correct
- Must include `https://` 
- Check backend is running (green status)

### Models not loading:
- Free tier has 512MB RAM limit
- May need to deploy fewer models
- Or upgrade to paid tier ($7/month for 2GB RAM)

### ChromaDB data lost:
- Expected on free tier (no persistent disk)
- Re-upload PDFs after each deployment
- Or use Pinecone for persistence

---

## 💰 Upgrade Options (Optional)

If you need better performance:

**Starter Plan ($7/month per service):**
- ✅ No cold starts
- ✅ 2GB RAM (can load all models)
- ✅ Persistent disk (ChromaDB stays)
- ✅ Custom domain support

---

## 📋 Post-Deployment Checklist

- [ ] Backend deployed and running
- [ ] Frontend deployed and running  
- [ ] Environment variables set correctly
- [ ] Test PDF upload and ingestion
- [ ] Test fault prediction
- [ ] Test AI explanation feature
- [ ] Test chat functionality
- [ ] Share your app URL! 🎉

---

## 🎉 Success!

Your app is now live on the internet! Share the frontend URL with anyone to use your application.

**Example URLs:**
- Frontend: `https://rotor-ai-frontend.onrender.com`
- Backend: `https://rotor-ai-backend.onrender.com/docs`

---

## 📞 Need Help?

If you encounter issues:
1. Check Render logs (click on service → "Logs" tab)
2. Review `DEPLOYMENT.md` for alternative platforms
3. Consider Railway.app as alternative (easier setup)
