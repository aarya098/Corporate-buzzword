# Corporate Buzzword Translator AI

A sophisticated web application that translates corporate jargon, business emails, meeting notes, and management buzzwords into plain English, engineer-friendly language, or sarcastic commentary.

## 🎯 Features

### Core Translation Modes

- **Plain English**: Convert corporate jargon to simple, clear language
- **Engineer Mode**: Translate to technical, straightforward terminology
- **Sarcastic Mode**: Reveal the humorous truth behind corporate speak

### RAG (Retrieval-Augmented Generation)

- **Retrieval**: Store and retrieve corporate buzzwords from Qdrant vector database
- **Reranking**: Intelligent ranking of relevant context
- **Conversation Context**: Maintain chat history with follow-up capabilities
- **Context Compression**: Intelligently compress long texts while preserving meaning
- **Guardrails**: Prompt injection detection, toxic content filtering, sensitive information masking

### Additional Capabilities

- 📄 **Document Upload**: Support for TXT, PDF, and DOCX files
- 🔍 **Buzzword Extraction**: Automatic identification of corporate jargon in documents
- 💾 **Knowledge Base**: Build a local repository of corporate terms
- 💬 **Session Management**: Maintain separate chat sessions
- 📊 **Analytics**: Track translation history and statistics

## 🛠 Tech Stack

### Backend

- **FastAPI** (Python 3.12)
- **Qdrant** (Vector Database - Local)
- **OpenAI API** (GPT-4 Turbo, Text Embeddings)
- **SQLite** (Session and chat history)
- **Python-docx, PyPDF2** (Document processing)

### Frontend

- **React 18** (UI Framework)
- **Vite** (Build tool)
- **Tailwind CSS** (Styling)
- **Axios** (HTTP client)

### Infrastructure

- Local Qdrant vector database (no Docker required)
- SQLite database file
- File uploads to local storage

## 📋 Prerequisites

- **Windows** (tested on Windows 10/11)
- **Python 3.12+**
- **Node.js 18+**
- **npm or yarn**
- **OpenAI API Key** (get at https://platform.openai.com/api-keys)
- **Qdrant** (local installation)

## 🚀 Setup Instructions

### 1. Install Qdrant (Local)

#### Option A: Using Executable (Easiest)

1. Download the latest Qdrant release for Windows from: https://github.com/qdrant/qdrant/releases
2. Extract the executable to a folder (e.g., `C:\qdrant`)
3. Run: `qdrant.exe`
4. Verify it's running at: http://localhost:6333

#### Option B: Using Rust/Cargo

```powershell
cargo install qdrant-cli
qdrant
```

#### Verify Qdrant is running:

```powershell
# In PowerShell
$response = Invoke-WebRequest -Uri "http://localhost:6333/health" -UseBasicParsing
Write-Host $response.Content
```

You should see: `{"status":"ok"}`

### 2. Backend Setup

```powershell
# Navigate to backend directory
cd "C:\Users\HP\Desktop\Cor buzz\backend"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create .env file
Copy-Item ..\\.env.example .env

# Edit .env and add your OpenAI API key
notepad .env
```

Edit `.env` and set your OpenAI API key:

```
OPENAI_API_KEY=sk-your-api-key-here
QDRANT_HOST=localhost
QDRANT_PORT=6333
DATABASE_PATH=./data/buzzword_translator.db
```

### 3. Initialize Database and Load Sample Data

```powershell
# In backend directory with venv activated
python

# In Python shell:
from app.database.models import init_db, BuzzwordCacheManager
from app.services.rag_pipeline import RAGPipeline
import json

# Initialize database
init_db()

# Load sample buzzwords
with open("../data/sample_buzzwords.json") as f:
    buzzwords = json.load(f)

rag = RAGPipeline()
for bw in buzzwords:
    rag.extract_and_index_buzzwords(bw["buzzword"])

print("Database initialized and sample data loaded!")
exit()
```

### 4. Start Backend Server

```powershell
# In backend directory with venv activated
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 5. Frontend Setup

```powershell
# Open new PowerShell window
# Navigate to frontend directory
cd "C:\Users\HP\Desktop\Cor buzz\frontend"

# Install dependencies
npm install

# Start development server
npm run dev
```

You should see:

```
  VITE v5.0.2  ready in 123 ms

  ➜  Local:   http://localhost:5173/
```

### 6. Access the Application

Open your browser and go to: **http://localhost:5173**

## 📖 Usage

### Translate Text

1. Enter corporate jargon in the text area
2. Select translation mode (Plain English, Engineer, or Sarcastic)
3. Toggle "Use RAG context" to enhance translations with retrieved context
4. Click "Translate"
5. View the translation, confidence score, and retrieved terms

### Upload Documents

1. Click "Upload Document" section
2. Drag and drop or click to select a file (TXT, PDF, DOCX)
3. System automatically extracts buzzwords and adds to knowledge base
4. View extracted buzzwords in the sidebar

### View History

- Chat history displays in the right sidebar
- Each message shows the translation mode used
- Session is automatically maintained

## 📚 API Endpoints

### Health & Info

- `GET /health` - Health check
- `GET /stats` - Get application statistics

### Translations

- `POST /translate` - Translate text
- `GET /chat/{session_id}` - Get chat history
- `POST /sessions` - Create new session
- `GET /sessions/{session_id}` - Get session details
- `GET /sessions/{user_id}/list` - List user sessions

### Documents

- `POST /documents/upload` - Upload document
- `GET /documents/{session_id}` - Get session documents

### Buzzwords

- `POST /buzzwords/extract` - Extract buzzwords from text
- `GET /buzzwords/cache` - Get all cached buzzwords
- `GET /buzzwords/{buzzword}` - Get buzzword info

## 🧪 Testing

### Run Backend Tests

```powershell
cd backend
python -m pytest tests/ -v --cov=app
```

### Manual API Testing

```powershell
# Using curl or Invoke-WebRequest
$body = @{
    text = "We need to leverage cross-functional synergies"
    mode = "plain_english"
    use_context = $true
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/translate" `
  -Method Post `
  -Body $body `
  -ContentType "application/json"
```

## 🔒 Security Features

### Implemented Guardrails

- **Prompt Injection Detection**: Blocks attempts to manipulate system behavior
- **Toxic Content Filtering**: Identifies potentially harmful content
- **Sensitive Information Masking**: Redacts emails, phone numbers, credit cards, SSNs
- **Input Sanitization**: Validates and cleans all user inputs
- **Maximum Input Length**: Limits text size (10,000 characters)

### Security Best Practices

- Environment variables for sensitive configuration
- No hardcoded API keys
- Request validation on all endpoints
- CORS enabled for frontend access
- Logging of security events

## 📊 Project Structure

```
Cor buzz/
├── backend/
│   ├── app/
│   │   ├── api/                 # API routes
│   │   ├── database/
│   │   │   ├── models.py        # SQLite models
│   │   │   └── qdrant_manager.py # Vector DB integration
│   │   ├── services/
│   │   │   ├── openai_manager.py # OpenAI integration
│   │   │   └── rag_pipeline.py   # RAG implementation
│   │   ├── utils/
│   │   │   ├── guardrails.py    # Security features
│   │   │   ├── document_processor.py # File handling
│   │   │   └── logger.py        # Logging setup
│   │   └── config.py            # Configuration
│   ├── tests/                   # Unit tests
│   ├── main.py                  # FastAPI app entry point
│   └── requirements.txt         # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── api.js               # API client
│   │   ├── App.jsx              # Main app
│   │   └── main.jsx             # Entry point
│   ├── package.json             # Dependencies
│   ├── vite.config.js           # Vite config
│   └── tailwind.config.js       # Tailwind CSS config
├── data/
│   └── sample_buzzwords.json    # Sample data
└── .env.example                 # Environment template
```

## 🔧 Configuration

All configuration is in `.env` file. Key settings:

```ini
# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Database
DATABASE_PATH=./data/buzzword_translator.db

# Security
MAX_TEXT_LENGTH=10000
ENABLE_SANITIZATION=true

# Logging
LOG_LEVEL=INFO
```

## 🚀 Performance Tips

1. **Backend**: Use `--workers 4` for production (adjust based on CPU cores)
2. **Qdrant**: Monitor memory usage; uses ~100MB for sample dataset
3. **Frontend**: Build for production with `npm run build`
4. **Database**: Regular cleanup of old sessions recommended

## 🐛 Troubleshooting

### Backend won't start

```
Error: OPENAI_API_KEY not set
```

**Solution**: Ensure `.env` file has valid OpenAI API key

### Qdrant connection refused

```
Error: [Errno 111] Connection refused
```

**Solution**: Start Qdrant server (qdrant.exe) first

### Frontend can't reach backend

```
Error: Failed to connect to backend
```

**Solution**: Ensure backend is running on localhost:8000 and CORS is enabled

### Document upload fails

```
Error: PyPDF2 not installed
```

**Solution**: Run `pip install PyPDF2 python-docx`

## 📝 Database Schema

### sessions

- id (TEXT, PRIMARY KEY)
- user_id (TEXT)
- title (TEXT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
- metadata (TEXT JSON)

### chat_messages

- id (INTEGER, PRIMARY KEY)
- session_id (FOREIGN KEY)
- role (TEXT: user/assistant)
- content (TEXT)
- mode (TEXT: plain_english/engineer/sarcastic)
- retrieved_terms (TEXT JSON)
- created_at (TIMESTAMP)

### documents

- id (INTEGER, PRIMARY KEY)
- session_id (FOREIGN KEY)
- filename (TEXT)
- file_type (TEXT)
- content (TEXT)
- extracted_buzzwords (TEXT JSON)
- created_at (TIMESTAMP)

### buzzword_cache

- id (INTEGER, PRIMARY KEY)
- buzzword (TEXT UNIQUE)
- plain_english (TEXT)
- explanation (TEXT)
- context (TEXT)
- embedding_id (TEXT)
- created_at (TIMESTAMP)

### translations

- id (INTEGER, PRIMARY KEY)
- session_id (FOREIGN KEY)
- original_text (TEXT)
- translated_text (TEXT)
- mode (TEXT)
- retrieved_terms (TEXT JSON)
- confidence_score (REAL)
- created_at (TIMESTAMP)

## 🌟 Advanced Features

### RAG Pipeline

The RAG pipeline implements:

1. **Retrieval**: Query Qdrant with text embeddings
2. **Reranking**: Score and rank retrieved context
3. **Compression**: Reduce long text while preserving meaning
4. **Context Window**: Manage LLM context efficiently

### Caching Strategy

- Local SQLite cache for frequently accessed buzzwords
- Qdrant vector cache for semantic search
- Automatic cache invalidation and updates

## 📄 Adding Custom Buzzwords

1. Create a JSON file with buzzwords:

```json
[
  {
    "buzzword": "synergy",
    "plain_english": "teamwork",
    "explanation": "Working together effectively"
  }
]
```

2. Load into system:

```python
from app.services.rag_pipeline import RAGPipeline
import json

rag = RAGPipeline()
with open("buzzwords.json") as f:
    for bw in json.load(f):
        rag.extract_and_index_buzzwords(bw["buzzword"])
```

## 📞 Support

For issues or questions:

1. Check troubleshooting section
2. Review logs in `./logs/` directory
3. Verify all services are running (backend, Qdrant)
4. Check environment variables in `.env`

## 📄 License

This project is provided as-is for educational and commercial use.

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)
- [React Documentation](https://react.dev/)
- [Vite Documentation](https://vitejs.dev/)

---

**Built with ❤️ for corporate jargon translators everywhere** 🎭
