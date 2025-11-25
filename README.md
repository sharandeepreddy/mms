# 🔧 Rotating Machine Fault Classification & AI Assistant

An intelligent system for detecting and diagnosing rotating machine faults using ML models and RAG-powered AI assistance.

## ✨ Features

- **Multi-Model Fault Detection**: Choose from 5 different ML models (CNN, InceptionTime, MiniROCKET)
- **AI-Powered Explanations**: Get detailed fault explanations from your technical documentation
- **RAG System**: Upload PDF manuals and query them with natural language
- **Interactive Chat**: Ask questions about maintenance, costs, and procedures
- **Real-time Predictions**: Analyze vibration data (X, Y, Z axes) instantly

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Groq API Key ([Get one here](https://console.groq.com/))

### Local Development

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set API Key**
   ```bash
   # Windows PowerShell
   $env:GROQ_API_KEY="your_api_key_here"
   ```

3. **Run Backend**
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```

4. **Run Frontend** (in new terminal)
   ```bash
   streamlit run frontend/streamlit_app.py
   ```

5. **Access Application**
   - Frontend: http://localhost:8501
   - API Docs: http://localhost:8000/docs

## 🐳 Docker Deployment

```bash
# Set environment variable
$env:GROQ_API_KEY="your_api_key_here"

# Build and run
docker-compose up --build
```

## 📖 Full Deployment Guide

See [DEPLOYMENT.md](DEPLOYMENT.md) for comprehensive deployment options including:
- Docker deployment
- Cloud platforms (Render, Railway, Fly.io)
- VPS deployment
- Production best practices

## 🎯 Usage

1. **Upload Knowledge Base** (Optional)
   - Expand "Knowledge Base Management"
   - Upload PDF technical manuals
   - Click "Ingest PDF"

2. **Run Fault Detection**
   - Select ML model
   - Upload CSV file with vibration data (X, Y, Z axes)
   - Click "Run Prediction"
   - View results + AI explanation

3. **Chat with AI**
   - Scroll to "Chat with AI Assistant"
   - Ask questions about faults, maintenance, costs

## 📊 Supported Models

- Dual-Branch 1D CNN
- Dual-Branch InceptionTime
- MiniROCKET + Ridge (waveform only)
- MiniROCKET + Ridge (FFT only)
- MiniROCKET + Ridge (fusion)

## 🛠️ Tech Stack

- **Backend**: FastAPI, TensorFlow, scikit-learn
- **Frontend**: Streamlit
- **RAG**: LangChain, ChromaDB, Groq LLM
- **Embeddings**: HuggingFace sentence-transformers

## 📁 Project Structure

```
rotor-ai-api-frontend/
├── app/
│   ├── main.py          # FastAPI backend
│   ├── rag.py           # RAG engine
│   └── models/          # ML models (.keras, .joblib)
├── frontend/
│   └── streamlit_app.py # Streamlit UI
├── data/                # Sample CSV data
├── chroma_db/           # Vector database (auto-created)
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## 🔒 Security

- Never commit API keys
- Use environment variables
- Enable HTTPS in production
- See [DEPLOYMENT.md](DEPLOYMENT.md) for security best practices

## 📝 License

MIT License

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a PR.