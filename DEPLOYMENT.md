# Deployment Guide - Rotating Machine Fault Classification & AI Assistant

## 🚀 Deployment Options

### Option 1: Docker Deployment (Recommended)

#### Prerequisites
- Docker Desktop installed and running
- Groq API Key

#### Steps

1. **Set Environment Variable**
   ```powershell
   # Windows PowerShell
   $env:GROQ_API_KEY="your_groq_api_key_here"
   ```

2. **Build and Run with Docker Compose**
   ```powershell
   docker-compose up --build -d
   ```

3. **Access the Application**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000/docs

4. **Stop the Application**
   ```powershell
   docker-compose down
   ```

---

### Option 2: Cloud Deployment (Render/Railway/Fly.io)

#### A. Deploy to Render.com (Free Tier Available)

**Backend (FastAPI):**
1. Create a new Web Service on Render
2. Connect your GitHub repository
3. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Environment Variables**: 
     - `GROQ_API_KEY`: your_api_key
     - `PYTHON_VERSION`: 3.10

**Frontend (Streamlit):**
1. Create another Web Service on Render
2. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run frontend/streamlit_app.py --server.port $PORT --server.address 0.0.0.0`
   - **Environment Variables**:
     - `BACKEND_BASE_URL`: https://your-backend-url.onrender.com

---

#### B. Deploy to Railway.app

1. **Install Railway CLI**
   ```powershell
   npm install -g @railway/cli
   ```

2. **Login and Initialize**
   ```powershell
   railway login
   railway init
   ```

3. **Deploy**
   ```powershell
   railway up
   ```

4. **Set Environment Variables**
   ```powershell
   railway variables set GROQ_API_KEY=your_api_key
   ```

---

### Option 3: VPS Deployment (DigitalOcean/AWS/Azure)

#### Using Docker on VPS

1. **SSH into your VPS**
   ```bash
   ssh user@your-server-ip
   ```

2. **Install Docker**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo apt install docker-compose
   ```

3. **Clone Repository**
   ```bash
   git clone your-repo-url
   cd rotor-ai-api-frontend
   ```

4. **Set Environment Variables**
   ```bash
   export GROQ_API_KEY="your_api_key"
   ```

5. **Deploy**
   ```bash
   docker-compose up -d
   ```

6. **Setup Nginx Reverse Proxy (Optional)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://localhost:8501;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
       }

       location /api {
           proxy_pass http://localhost:8000;
       }
   }
   ```

---

### Option 4: Streamlit Cloud (Frontend Only)

1. **Push to GitHub**
2. **Go to**: https://share.streamlit.io/
3. **Deploy** your `frontend/streamlit_app.py`
4. **Add Secrets** in Streamlit Cloud dashboard:
   ```toml
   BACKEND_BASE_URL = "your-backend-url"
   ```

**Note**: You'll need to deploy the backend separately (Render/Railway)

---

## 📋 Pre-Deployment Checklist

- [ ] Update `requirements.txt` with all dependencies
- [ ] Test Docker build locally: `docker-compose up --build`
- [ ] Secure your Groq API key (use environment variables)
- [ ] Update `BACKEND_BASE_URL` in frontend for production
- [ ] Test all endpoints work correctly
- [ ] Prepare sample PDFs for knowledge base
- [ ] Document API endpoints

---

## 🔒 Security Best Practices

1. **Never commit API keys** to Git
2. **Use environment variables** for all secrets
3. **Enable HTTPS** in production
4. **Set up CORS** properly in FastAPI
5. **Add rate limiting** to prevent abuse
6. **Use authentication** if needed

---

## 📊 Monitoring & Maintenance

### Health Checks
- Backend: `http://your-backend/docs`
- Frontend: Check if UI loads

### Logs
```powershell
# Docker logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Backup Vector Database
```powershell
# Backup chroma_db folder regularly
cp -r chroma_db chroma_db_backup_$(date +%Y%m%d)
```

---

## 🆘 Troubleshooting

**Issue**: Models not loading
- **Solution**: Ensure `app/models/` directory is included in Docker image

**Issue**: ChromaDB not persisting
- **Solution**: Check volume mounts in `docker-compose.yml`

**Issue**: Groq API errors
- **Solution**: Verify API key and check Groq status page

---

## 📞 Support

For issues, check:
- Backend logs: `docker-compose logs backend`
- Frontend logs: `docker-compose logs frontend`
- API documentation: `http://localhost:8000/docs`
