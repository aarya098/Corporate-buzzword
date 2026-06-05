# Corporate Buzzword Translator AI - Windows Startup Guide

## Quick Start (5 minutes)

### Prerequisites Check

Before starting, ensure you have:

- Python 3.12+ installed
- Node.js 18+ installed
- Qdrant downloaded (or willing to download)
- OpenAI API key

### Step 1: Run Setup Script (Automatic Setup)

**Option A: Using PowerShell (Recommended)**

```powershell
# Right-click setup.ps1 and select "Run with PowerShell"
# Or in PowerShell:
.\setup.ps1
```

**Option B: Using Command Prompt**

```cmd
setup.bat
```

This will:

- ✓ Check all prerequisites
- ✓ Create Python virtual environment
- ✓ Install all dependencies
- ✓ Initialize SQLite database
- ✓ Install Node packages

### Step 2: Configure Environment

Edit `.env` file with your OpenAI API key:

```ini
OPENAI_API_KEY=sk-your-api-key-here
QDRANT_HOST=localhost
QDRANT_PORT=6333
```

### Step 3: Start Qdrant (First Terminal)

**If you have Qdrant executable:**

```cmd
C:\path\to\qdrant.exe
```

**Or using Rust (if installed):**

```cmd
qdrant
```

Expected output: `Qdrant listening on http://0.0.0.0:6333`

### Step 4: Start Backend (Second Terminal)

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Expected output: `Uvicorn running on http://0.0.0.0:8000`

### Step 5: Start Frontend (Third Terminal)

```powershell
cd frontend
npm run dev
```

Expected output: `Local: http://localhost:5173/`

### Step 6: Open Browser

Navigate to: **http://localhost:5173**

---

## Detailed Installation Guide

### 1. Install Python 3.12

1. Download from https://www.python.org/downloads/
2. Run installer
3. **Important**: Check "Add Python to PATH"
4. Click "Install Now"

Verify:

```powershell
python --version  # Should show Python 3.12.x
```

### 2. Install Node.js

1. Download LTS from https://nodejs.org/
2. Run installer
3. Accept defaults
4. Restart your terminal

Verify:

```powershell
node --version   # Should show v18.x or higher
npm --version    # Should show 9.x or higher
```

### 3. Download Qdrant

**Option A: Download Executable (Easiest)**

1. Visit: https://github.com/qdrant/qdrant/releases
2. Find latest release
3. Download `qdrant-x86_64-pc-windows-msvc.exe`
4. Extract to a folder (e.g., `C:\qdrant`)

**Option B: Using Docker (if installed)**

```cmd
docker run -p 6333:6333 qdrant/qdrant
```

**Option C: Using Rust**

```cmd
cargo install qdrant
```

### 4. Get OpenAI API Key

1. Visit https://platform.openai.com/api-keys
2. Create new API key
3. Copy the key (you won't see it again!)
4. Save in `.env` file

### 5. Download Project

```powershell
# Clone or extract the project to your desired location
cd "C:\Users\HP\Desktop\Cor buzz"
```

### 6. Run Setup Script

```powershell
.\setup.ps1
```

or

```cmd
setup.bat
```

---

## Manual Setup (If Scripts Don't Work)

### Backend Setup

```powershell
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Copy environment template
Copy-Item ..\\.env.example .env

# Edit .env with your OpenAI key
notepad .env

# Initialize database
python -c "from app.database.models import init_db; init_db()"
```

### Frontend Setup

```powershell
cd frontend

# Install dependencies
npm install

# Build frontend (optional)
npm run build
```

---

## Running the Application

### Terminal 1: Start Qdrant

```powershell
C:\qdrant\qdrant.exe
# or: qdrant
```

Wait for: `Qdrant listening on http://0.0.0.0:6333`

### Terminal 2: Start Backend

```powershell
cd C:\Users\HP\Desktop\Cor buzz\backend
.\venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Wait for: `Uvicorn running on http://0.0.0.0:8000`

### Terminal 3: Start Frontend

```powershell
cd C:\Users\HP\Desktop\Cor buzz\frontend
npm run dev
```

Wait for: `Local: http://localhost:5173/`

### Terminal 4: Open Browser

```
http://localhost:5173
```

---

## Loading Sample Data (Optional)

To load sample buzzwords into the system:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python load_data.py
```

---

## Troubleshooting

### Problem: "Python not found"

**Solution:**

- Reinstall Python and check "Add Python to PATH"
- Or use full path: `C:\Python312\python.exe --version`

### Problem: "pip: command not found"

**Solution:**

```powershell
python -m pip install -r requirements.txt
```

### Problem: "Connection refused on localhost:6333"

**Solution:**

- Make sure Qdrant is running in Terminal 1
- Check firewall isn't blocking port 6333

### Problem: "Connection refused on localhost:8000"

**Solution:**

- Make sure backend is running in Terminal 2
- Check port 8000 isn't used by another application
- Try different port: `--port 8001`

### Problem: "Cannot activate virtual environment"

**Solution:**

```powershell
# Use full path
C:\Users\HP\Desktop\Cor buzz\backend\venv\Scripts\Activate.ps1
```

### Problem: "Module not found" errors

**Solution:**

```powershell
# Reactivate virtual environment and reinstall
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

### Problem: "OPENAI_API_KEY not set"

**Solution:**

1. Check `.env` file exists in backend folder
2. Add your API key: `OPENAI_API_KEY=sk-...`
3. Restart backend

### Problem: Frontend shows "Failed to connect to backend"

**Solution:**

- Ensure backend is running on http://localhost:8000
- Check CORS isn't blocked (should be auto-enabled)
- Try accessing http://localhost:8000/health in browser

### Problem: File upload fails

**Solution:**

1. Ensure `uploads` folder exists
2. Check file is < 10 MB
3. Supported formats: TXT, PDF, DOCX

---

## Performance Optimization

### Backend Performance

```powershell
# Use multiple workers
python -m uvicorn main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Database Optimization

```powershell
# Monitor performance
# Check logs in ./logs/ directory
```

### Frontend Performance

```powershell
# Production build
npm run build

# This creates optimized version in dist/
```

---

## Stopping Services

### Stop Backend

In Terminal 2: Press `Ctrl+C`

### Stop Frontend

In Terminal 3: Press `Ctrl+C`

### Stop Qdrant

In Terminal 1: Press `Ctrl+C` or close window

---

## Resetting the Application

### Reset Database

```powershell
cd backend
del data\buzzword_translator.db
python -c "from app.database.models import init_db; init_db()"
```

### Clear Cache

```powershell
# Clear Python cache
rmdir /s __pycache__
rmdir /s .pytest_cache

# Clear Node cache
cd frontend
rmdir /s node_modules
npm install
```

---

## Testing the Application

### Test Backend Health

```powershell
curl http://localhost:8000/health
# or in PowerShell:
Invoke-WebRequest -Uri http://localhost:8000/health
```

### Test Translation API

```powershell
$body = @{
    text = "We need to leverage cross-functional synergies"
    mode = "plain_english"
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:8000/translate `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

---

## Advanced Configuration

### Change Qdrant Port

Edit `.env`:

```ini
QDRANT_HOST=localhost
QDRANT_PORT=6334  # Change from 6333
```

### Change API Port

Edit `.env`:

```ini
API_PORT=8001  # Change from 8000
```

### Enable Debug Logging

Edit `.env`:

```ini
LOG_LEVEL=DEBUG
```

---

## Updating the Application

### Update Dependencies

```powershell
# Backend
cd backend
pip install -r requirements.txt --upgrade

# Frontend
cd frontend
npm install --upgrade
```

### Update from Git

```powershell
git pull origin main
.\setup.ps1
```

---

## Uninstalling

### Remove Virtual Environment

```powershell
cd backend
rmdir /s venv
```

### Remove Node Modules

```powershell
cd frontend
rmdir /s node_modules
```

### Full Cleanup

```powershell
# Removes all generated files but keeps source code
rmdir /s backend\venv
rmdir /s backend\data
rmdir /s backend\logs
rmdir /s backend\uploads
rmdir /s frontend\node_modules
rmdir /s frontend\dist
```

---

## Support and Resources

- **FastAPI Docs**: http://localhost:8000/docs (when running)
- **FastAPI Tutorial**: https://fastapi.tiangolo.com/
- **OpenAI API**: https://platform.openai.com/docs/
- **Qdrant Docs**: https://qdrant.tech/documentation/
- **React Docs**: https://react.dev/

---

## Project Structure

```
Cor buzz/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── database/     # Database models
│   │   ├── services/     # Business logic
│   │   └── utils/        # Utilities
│   ├── tests/            # Unit tests
│   ├── main.py           # Entry point
│   └── requirements.txt
├── frontend/
│   ├── src/              # React components
│   ├── package.json
│   └── vite.config.js
├── data/
│   └── sample_buzzwords.json
├── .env.example
├── setup.ps1
└── README.md
```

---

## Next Steps After Setup

1. **Try translations**: Enter corporate text and see translations
2. **Upload a document**: Try different file formats
3. **Test modes**: See plain English, engineer, and sarcastic modes
4. **View history**: Check chat history in sidebar
5. **Load sample data**: Run `python load_data.py` for more buzzwords

---

Good luck with your Corporate Buzzword Translator AI! 🎭
