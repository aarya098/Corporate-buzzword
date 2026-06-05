# Corporate Buzzword Translator AI - Setup Script

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "Corporate Buzzword Translator Setup" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python installation..."
python --version >$null 2>&1
if ($?) {
    $pythonVersion = python --version 2>&1
    Write-Host "[OK] Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "[FAIL] Python 3.12+ is not installed" -ForegroundColor Red
    Write-Host "Please install from https://www.python.org" -ForegroundColor Yellow
    exit 1
}

# Check Node.js
Write-Host "Checking Node.js installation..."
node --version >$null 2>&1
if ($?) {
    $nodeVersion = node --version 2>&1
    Write-Host "[OK] Node.js found: $nodeVersion" -ForegroundColor Green
} else {
    Write-Host "[FAIL] Node.js is not installed" -ForegroundColor Red
    Write-Host "Please install from https://nodejs.org" -ForegroundColor Yellow
    exit 1
}

# Backend Setup
Write-Host ""
Write-Host "Step 1: Setting up Backend..." -ForegroundColor Cyan
Push-Location "backend"

if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
}

Write-Host "Activating virtual environment..."
& ".\venv\Scripts\Activate.ps1"

Write-Host "Installing dependencies..."
pip install -r requirements.txt --upgrade

Write-Host "[OK] Backend setup complete!" -ForegroundColor Green
Pop-Location

# Frontend Setup
Write-Host ""
Write-Host "Step 2: Setting up Frontend..." -ForegroundColor Cyan
Push-Location "frontend"

Write-Host "Installing Node dependencies..."
npm install --legacy-peer-deps

Write-Host "[OK] Frontend setup complete!" -ForegroundColor Green
Pop-Location

# Configuration
Write-Host ""
Write-Host "Step 3: Creating configuration files..." -ForegroundColor Cyan

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "[OK] Created .env file" -ForegroundColor Green
    Write-Host "[INFO] Please edit .env with your OpenAI API key" -ForegroundColor Yellow
}

# Create data directory
if (-not (Test-Path "data")) {
    New-Item -ItemType Directory -Path "data" | Out-Null
}

# Initialize database
Write-Host ""
Write-Host "Step 4: Initializing database..." -ForegroundColor Cyan
Push-Location "backend"

python -c @"
from app.database.models import init_db
try:
    init_db()
    print('[OK] Database initialized successfully!')
except Exception as e:
    print(f'[FAIL] Error initializing database: {e}')
"@

Pop-Location

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "[OK] Setup Complete!" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Edit .env file with your OpenAI API key:" -ForegroundColor White
Write-Host "   notepad .env" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start Qdrant (in separate terminal):" -ForegroundColor White
Write-Host "   C:\path\to\qdrant.exe" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start Backend (in separate terminal):" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   python -m uvicorn main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Start Frontend (in separate terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "5. Open browser to http://localhost:5173" -ForegroundColor White
Write-Host ""
Write-Host "Done! Run setup.ps1 again to update dependencies" -ForegroundColor Yellow
