@echo off
REM Corporate Buzzword Translator AI - Windows Setup Script
REM This script sets up the entire project on Windows

echo ====================================
echo Corporate Buzzword Translator Setup
echo ====================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python 3.12+ is not installed
    echo Please install Python from https://www.python.org
    pause
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)

REM Check Qdrant
powershell -Command "try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $response = Invoke-WebRequest -Uri 'http://localhost:6333/health' -UseBasicParsing -ErrorAction SilentlyContinue; exit 0 } catch { exit 1 }" 2>nul
if %errorlevel% neq 0 (
    echo WARNING: Qdrant is not running on localhost:6333
    echo Please start Qdrant first: run qdrant.exe
    echo.
    pause
)

REM Backend Setup
echo.
echo Step 1: Setting up Backend...
cd /d "%~dp0backend" || exit /b 1

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt --upgrade

echo Backend setup complete!

REM Frontend Setup
echo.
echo Step 2: Setting up Frontend...
cd /d "%~dp0frontend" || exit /b 1

echo Installing Node dependencies...
npm install --legacy-peer-deps

echo Frontend setup complete!

REM Configuration
echo.
echo Step 3: Creating configuration files...
cd /d "%~dp0" || exit /b 1

if not exist ".env" (
    copy .env.example .env
    echo Created .env file. Please edit it with your OpenAI API key!
    echo.
    pause
)

REM Create data directory
if not exist "data" (
    mkdir data
)

REM Initialize database
echo.
echo Step 4: Initializing database...
cd /d "%~dp0backend" || exit /b 1

python -c "^
from app.database.models import init_db
init_db()
print('Database initialized successfully!')
"

echo.
echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo Next Steps:
echo.
echo 1. Edit .env file with your OpenAI API key:
echo    notepad .env
echo.
echo 2. Start Qdrant (in separate terminal):
echo    C:\path\to\qdrant.exe
echo.
echo 3. Start Backend (in separate terminal):
echo    cd backend
echo    .\venv\Scripts\activate.bat
echo    python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
echo.
echo 4. Start Frontend (in separate terminal):
echo    cd frontend
echo    npm run dev
echo.
echo 5. Open browser to http://localhost:5173
echo.
pause
