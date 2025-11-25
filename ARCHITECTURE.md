# System Architecture - Rotating Machine Fault Classification & AI Assistant

## 📊 Block Diagram Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          USER (Web Browser)                              │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ HTTP/HTTPS
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND (Port 8501)                        │
├─────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────┐  ┌──────────────────────┐  ┌───────────────┐ │
│  │ Knowledge Base Mgmt  │  │ Fault Classification │  │  AI Chat      │ │
│  │ - Upload PDF         │  │ - Upload CSV         │  │  Interface    │ │
│  │ - Ingest Button      │  │ - Select Model       │  │  - Ask Q&A    │ │
│  │ - Reset DB           │  │ - Run Prediction     │  │  - View Hist  │ │
│  └──────────────────────┘  └──────────────────────┘  └───────────────┘ │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ REST API Calls
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     FASTAPI BACKEND (Port 8000)                          │
├─────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────┐  ┌─────────────────────────────────┐  │
│  │   ML Prediction Endpoints   │  │      RAG Endpoints              │  │
│  │                             │  │                                 │  │
│  │ POST /predict/dual_branch   │  │ POST /rag/ingest                │  │
│  │ POST /predict/inceptiontime │  │ POST /rag/query                 │  │
│  │ POST /predict/minirocket_*  │  │ POST /rag/explain_fault         │  │
│  │                             │  │ POST /rag/reset                 │  │
│  └──────────────┬──────────────┘  └────────────┬────────────────────┘  │
└─────────────────┼──────────────────────────────┼────────────────────────┘
                  │                               │
        ┌─────────┴─────────┐          ┌─────────┴──────────┐
        ▼                   ▼          ▼                    ▼
┌──────────────┐    ┌──────────────────────────┐    ┌─────────────────┐
│  ML MODELS   │    │    RAG ENGINE            │    │ EXTERNAL APIs   │
├──────────────┤    │    (LangChain)           │    ├─────────────────┤
│              │    ├──────────────────────────┤    │                 │
│ • Dual CNN   │    │ 1. PDF Loader (PyPDF)    │    │ • ChromaDB      │
│   (.keras)   │    │ 2. Text Splitter         │    │   (Vector DB)   │
│              │    │    - Chunk: 2000 chars   │    │                 │
│ • Inception  │    │    - Overlap: 400 chars  │    │ • Groq LLM API  │
│   Time       │    │ 3. Embeddings            │    │   (llama-3.3)   │
│   (.keras)   │    │    - HuggingFace         │    │                 │
│              │    │    - all-MiniLM-L6-v2    │    └─────────────────┘
│ • MiniROCKET │    │ 4. Retriever (k=10)      │             ▲
│   + Ridge    │    │ 5. Query Engine          │             │
│   (.joblib)  │    └──────────────┬───────────┘             │
│              │                   │                         │
└──────────────┘                   └─────────────────────────┘
```

---

## 🔄 Data Flow Diagrams

### Flow 1: Fault Classification with AI Explanation

```
User Upload CSV
      │
      ▼
[Streamlit UI]
      │
      ▼
POST /predict/{model}
      │
      ▼
[FastAPI Backend]
      │
      ├──────────────────────┐
      ▼                      ▼
[Load ML Model]      [Extract Features]
      │                      │
      ▼                      ▼
[Run Inference]    [Time + FFT Data]
      │
      ▼
[Prediction Result]
      │
      ├─────────────────────────────┐
      ▼                             ▼
Return to Frontend      POST /rag/explain_fault
                                    │
                                    ▼
                        [RAG Engine Query]
                                    │
                                    ▼
                        [Retrieve from ChromaDB]
                                    │
                                    ▼
                        [Send to Groq LLM]
                                    │
                                    ▼
                        [AI Explanation]
                                    │
                                    ▼
                        Display to User
```

### Flow 2: PDF Ingestion (Knowledge Base)

```
User Upload PDF
      │
      ▼
[Streamlit UI]
      │
      ▼
POST /rag/ingest
      │
      ▼
[FastAPI Backend]
      │
      ▼
[RAG Engine]
      │
      ├─────────────────┐
      ▼                 ▼
[PyPDF Loader]   [Extract Text]
      │
      ▼
[RecursiveCharacterTextSplitter]
      │
      ├─────────────────┐
      ▼                 ▼
[Create Chunks]  [2000 chars, 400 overlap]
      │
      ▼
[Generate Embeddings]
      │ (HuggingFace)
      ▼
[Store in ChromaDB]
      │
      ▼
Return Success Message
```

### Flow 3: Chat with AI Assistant

```
User Types Question
      │
      ▼
[Streamlit Chat Input]
      │
      ▼
POST /rag/query
      │
      ▼
[RAG Engine]
      │
      ▼
[Similarity Search in ChromaDB]
      │ (Retrieve top 10 chunks)
      ▼
[Format Context]
      │
      ▼
[Create Prompt]
      │
      ├─────────────────────┐
      ▼                     ▼
[System Prompt]    [Context + User Query]
      │
      ▼
[Send to Groq LLM API]
      │ (llama-3.3-70b-versatile)
      ▼
[Generate Response]
      │
      ▼
[Return Answer to User]
      │
      ▼
Display in Chat
```

---

## 🗂️ Component Details

### Frontend (Streamlit)
- **Technology**: Streamlit
- **Port**: 8501
- **Responsibilities**:
  - User interface rendering
  - File uploads (CSV, PDF)
  - Data visualization (charts)
  - Chat interface
  - API communication

### Backend (FastAPI)
- **Technology**: FastAPI + Uvicorn
- **Port**: 8000
- **Responsibilities**:
  - REST API endpoints
  - Request validation (Pydantic)
  - ML model loading and inference
  - RAG orchestration
  - Error handling

### ML Models
- **Storage**: `app/models/`
- **Types**:
  - TensorFlow/Keras models (.keras)
  - Scikit-learn pipelines (.joblib)
- **Input**: Vibration data (X, Y, Z axes)
- **Output**: Fault classification + probabilities

### RAG Engine
- **Framework**: LangChain
- **Components**:
  1. Document Loader (PyPDF)
  2. Text Splitter (Recursive)
  3. Embeddings (HuggingFace)
  4. Vector Store (ChromaDB)
  5. LLM (Groq)

### Vector Database (ChromaDB)
- **Location**: `chroma_db/` folder
- **Type**: Persistent SQLite-based
- **Purpose**: Store document embeddings
- **Search**: Similarity search (cosine)

### External API (Groq)
- **Model**: llama-3.3-70b-versatile
- **Purpose**: Generate AI responses
- **Authentication**: API Key (env variable)

---

## 📦 Deployment Architecture

```
┌─────────────────────────────────────────┐
│         Docker Compose                  │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐  ┌─────────────────┐ │
│  │  Backend     │  │   Frontend      │ │
│  │  Container   │  │   Container     │ │
│  │              │  │                 │ │
│  │  Port: 8000  │  │   Port: 8501    │ │
│  └──────┬───────┘  └────────┬────────┘ │
│         │                   │          │
│         └───────┬───────────┘          │
│                 │                      │
│         ┌───────▼────────┐             │
│         │  Shared Volume │             │
│         │  - chroma_db/  │             │
│         └────────────────┘             │
└─────────────────────────────────────────┘
                 │
                 ▼
         ┌───────────────┐
         │  Groq API     │
         │  (External)   │
         └───────────────┘
```

---

## 🔐 Security & Configuration

### Environment Variables
```
GROQ_API_KEY          → Groq LLM authentication
BACKEND_BASE_URL      → Frontend → Backend connection
```

### Ports
```
8000  → FastAPI Backend
8501  → Streamlit Frontend
```

### Data Persistence
```
chroma_db/            → Vector database (persistent)
app/models/           → ML models (read-only)
temp_uploads/         → Temporary PDF storage
```

---

## 📈 Scalability Considerations

1. **Horizontal Scaling**: Deploy multiple backend instances behind load balancer
2. **Database**: Migrate ChromaDB to cloud vector DB (Pinecone, Weaviate)
3. **Caching**: Add Redis for frequent queries
4. **CDN**: Serve static assets via CDN
5. **Monitoring**: Add Prometheus + Grafana

---

This architecture provides a robust, scalable solution for fault classification with AI-powered assistance!
