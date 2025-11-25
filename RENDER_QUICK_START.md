# 🚀 Quick Render Deployment - TL;DR

## Super Fast Setup (3 Steps)

### 1️⃣ Push to GitHub
```powershell
# Run this automated script
.\git-setup.ps1
```
OR manually:
```powershell
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/rotor-ai-fault-detection.git
git push -u origin main
```

### 2️⃣ Deploy Backend
1. Go to https://dashboard.render.com/
2. New + → Web Service → Connect GitHub repo
3. **Name**: `rotor-ai-backend`
4. **Build**: `pip install -r requirements.txt`
5. **Start**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. **Env Var**: `GROQ_API_KEY` = `your_groq_api_key_here`
7. Create Web Service → Wait 5-10 min → Copy URL

### 3️⃣ Deploy Frontend
1. New + → Web Service → Same repo
2. **Name**: `rotor-ai-frontend`
3. **Build**: `pip install -r requirements.txt`
4. **Start**: `streamlit run frontend/streamlit_app.py --server.port $PORT --server.address 0.0.0.0`
5. **Env Var**: `BACKEND_BASE_URL` = `YOUR_BACKEND_URL_FROM_STEP_2`
6. Create Web Service → Wait 5-10 min → Done! 🎉

---

## ⚠️ Important Notes

### Free Tier Limits:
- Services sleep after 15 min inactivity (first request = ~1 min wake up)
- No persistent disk (ChromaDB resets) → Re-upload PDFs after deploy
- 512MB RAM (may need to reduce models if issues)

### Make it Better:
- **Keep awake**: Use UptimeRobot to ping every 14 min
- **Persistent DB**: Upgrade to $7/mo OR use Pinecone (free)
- **Faster loading**: Deploy only 1-2 models instead of 5

---

## 📁 Files Created for Deployment:

✅ `RENDER_DEPLOYMENT.md` - Full detailed guide
✅ `render.yaml` - Auto-deployment config
✅ `git-setup.ps1` - Automated Git push script
✅ This file - Quick reference

---

## 🆘 Troubleshooting

**Problem**: Build fails
- Check logs in Render dashboard
- Verify all files in requirements.txt are available

**Problem**: Out of memory
- Comment out some models in app/main.py
- OR upgrade to Starter plan ($7/mo = 2GB RAM)

**Problem**: ChromaDB data gone
- Expected on free tier
- Solution: Re-upload PDFs OR use Pinecone

---

## 🎯 After Deployment

Your app will be live at:
- Frontend: `https://rotor-ai-frontend.onrender.com`
- Backend: `https://rotor-ai-backend.onrender.com/docs`

Share the frontend URL with anyone! 🌐
