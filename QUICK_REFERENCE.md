# Quick Reference Guide

## 🚀 One-Minute Start

```powershell
# 1. Run setup (one-time)
.\setup.ps1

# 2. Edit .env with your OpenAI key
notepad .env

# 3. Start in 3 terminals
# Terminal 1:
qdrant.exe

# Terminal 2:
cd backend
.\venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload

# Terminal 3:
cd frontend
npm run dev

# 4. Open browser
http://localhost:5173
```

---

## 📋 Key Files

| File               | Purpose            |
| ------------------ | ------------------ |
| `main.py`          | FastAPI backend    |
| `App.jsx`          | React frontend     |
| `README.md`        | Full documentation |
| `SDD.md`           | Design document    |
| `STARTUP_GUIDE.md` | Setup instructions |
| `.env.example`     | Config template    |

---

## 🔗 Ports & URLs

| Service  | URL                        | Port |
| -------- | -------------------------- | ---- |
| Frontend | http://localhost:5173      | 5173 |
| Backend  | http://localhost:8000      | 8000 |
| API Docs | http://localhost:8000/docs | 8000 |
| Qdrant   | http://localhost:6333      | 6333 |

---

## 💻 Common Commands

### Backend

```powershell
# Activate venv
cd backend
.\venv\Scripts\Activate.ps1

# Run server
python -m uvicorn main:app --reload

# Run tests
python -m pytest tests/ -v

# Load sample data
python load_data.py
```

### Frontend

```powershell
cd frontend

# Dev server
npm run dev

# Production build
npm run build

# Install deps
npm install
```

### Database

```powershell
# Initialize
python -c "from app.database.models import init_db; init_db()"

# Reset
del data\buzzword_translator.db

# Backup
copy data\buzzword_translator.db backup.db
```

---

## 🔍 Testing

### Health Check

```powershell
curl http://localhost:8000/health
# or:
Invoke-WebRequest -Uri http://localhost:8000/health
```

### Test Translation

```powershell
$body = @{
    text = "We need to leverage synergies"
    mode = "plain_english"
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:8000/translate `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

---

## ⚙️ Configuration

### .env

```ini
OPENAI_API_KEY=sk-...          # Required
OPENAI_MODEL=gpt-4-turbo       # LLM model
QDRANT_HOST=localhost          # Vector DB
QDRANT_PORT=6333               # Vector DB port
DATABASE_PATH=./data/buzzword_translator.db
API_PORT=8000                  # Backend port
LOG_LEVEL=INFO                 # Logging
```

---

## 🐛 Troubleshooting

| Issue                     | Solution                          |
| ------------------------- | --------------------------------- |
| Python not found          | Add to PATH or use full path      |
| Module not found          | `pip install -r requirements.txt` |
| Qdrant connection refused | Start qdrant.exe first            |
| Backend won't start       | Check port 8000 not in use        |
| Frontend can't connect    | Ensure backend is running         |
| OpenAI errors             | Check API key in .env             |
| File upload fails         | Check file format (TXT/PDF/DOCX)  |

---

## 📊 API Endpoints

### Translation

```
POST /translate
POST /chat/{session_id}
GET /chat/{session_id}
```

### Sessions

```
POST /sessions
GET /sessions/{session_id}
GET /sessions/{user_id}/list
```

### Documents

```
POST /documents/upload
GET /documents/{session_id}
```

### Buzzwords

```
POST /buzzwords/extract
GET /buzzwords/cache
GET /buzzwords/{buzzword}
```

---

## 🔐 Security Features

- ✅ Prompt injection detection
- ✅ Sensitive data masking
- ✅ Input validation
- ✅ Toxic content filtering
- ✅ Rate limiting ready

---

## 📁 Directory Structure

```
Cor buzz/
├── backend/      # Python FastAPI
├── frontend/     # React + Vite
├── data/         # Sample buzzwords
├── README.md
├── SDD.md
└── setup.ps1
```

---

## 🎯 Translation Modes

| Mode              | Example                                      |
| ----------------- | -------------------------------------------- |
| **Plain English** | "We need to work together"                   |
| **Engineer**      | "Combine team efforts on compatible systems" |
| **Sarcastic**     | "Let's have more meetings"                   |

---

## 📦 Dependencies

### Backend (10 packages)

- fastapi, uvicorn, openai
- qdrant-client, pydantic
- PyPDF2, python-docx, pytest

### Frontend (5 packages)

- react, react-dom, axios
- vite, tailwindcss

---

## ✨ Features at a Glance

- 🎭 3 translation modes
- 📄 Document upload (TXT/PDF/DOCX)
- 💬 Chat history
- 🔍 Buzzword extraction
- 🧠 RAG pipeline
- 🔒 Security guardrails
- 📊 Analytics
- 🎨 Modern UI

---

## 🚨 Error Messages & Fixes

### "OPENAI_API_KEY not set"

→ Add key to `.env` and restart backend

### "Connection refused on :6333"

→ Start Qdrant: `qdrant.exe`

### "Module not found"

→ `pip install -r requirements.txt`

### "Port 8000 in use"

→ Use different port or kill process

### "npm ERR! 404"

→ `npm cache clean --force` then `npm install`

---

## 📈 Performance Tips

- Increase workers for production: `--workers 4`
- Cache buzzwords locally for speed
- Compress large documents before upload
- Use RAG context for better results

---

## 🔄 Daily Maintenance

```powershell
# Check health
curl http://localhost:8000/health

# Monitor logs
Get-Content logs\app_*.log -Tail 20

# Backup database
copy data\buzzword_translator.db "backup_$(Get-Date -Format yyyy-MM-dd).db"

# Clean old uploads
cd backend
python -c "from app.utils.document_processor import FileManager; FileManager.cleanup_old_files(7)"
```

---

## 📚 Learning Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [OpenAI API](https://platform.openai.com/docs/)
- [Qdrant Docs](https://qdrant.tech/)
- [React Docs](https://react.dev/)
- [Vite Guide](https://vitejs.dev/)

---

## 🎓 Project Structure Quick View

```
Backend Architecture:
API → RAG Pipeline → LLM → Qdrant/SQLite

Frontend Architecture:
Components → API Client → Backend

Data Flow:
User Input → Validation → RAG → LLM → Database → Response
```

---

## 🎉 You're All Set!

1. ✅ Code is ready
2. ✅ Setup scripts created
3. ✅ Documentation complete
4. ✅ Tests included
5. ✅ No Docker needed

**Ready to translate corporate buzzwords!** 🚀

---

## 📞 Quick Checklist

Before running:

- [ ] Python 3.12+ installed
- [ ] Node.js 18+ installed
- [ ] Qdrant downloaded
- [ ] OpenAI API key obtained
- [ ] Project extracted to `C:\Users\HP\Desktop\Cor buzz`

For first run:

- [ ] Run `.\setup.ps1`
- [ ] Edit `.env` with API key
- [ ] Start Qdrant
- [ ] Start backend
- [ ] Start frontend
- [ ] Open http://localhost:5173

---

**Happy Translating!** 🎭✨
