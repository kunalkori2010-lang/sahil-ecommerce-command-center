@echo off
cd /d "%~dp0"

echo ============================================
echo  E-Commerce Seller Command Center
echo ============================================
echo.

REM ---- Check if PostgreSQL is running ----
sc query postgresql-x64-18 >nul 2>&1
if not errorlevel 1 (
    echo [OK] PostgreSQL service detected
) else (
    echo [WARN] PostgreSQL service not detected - make sure it is running
)

REM ---- Setup Python virtual environment if missing ----
if not exist "backend\.venv\Scripts\python.exe" (
    echo [SETUP] Creating Python virtual environment...
    py -3.11 -m venv backend\.venv
    echo [SETUP] Installing dependencies...
    backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
)

echo [OK] Backend dependencies ready

REM ---- Create database if missing ----
set "PGPASSWORD=2502"
"C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h localhost -p 5432 -t -c "SELECT 1 FROM pg_database WHERE datname='ecommerce_command_center'" | findstr /c:"1" >nul
if errorlevel 1 (
    echo [SETUP] Creating database and loading schema + sample data...
    "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h localhost -p 5432 -c "CREATE DATABASE ecommerce_command_center"
    "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h localhost -p 5432 -d ecommerce_command_center -f database\schema.sql
    "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h localhost -p 5432 -d ecommerce_command_center -f database\sample_data.sql
) else (
    echo [OK] Database already exists
)

REM ---- Start backend ----
echo [START] Starting FastAPI backend on http://127.0.0.1:8000 ...
start "Command Center Backend" /min cmd /c "cd /d ""%~dp0"" && backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000"

REM ---- Wait for backend to start ----
echo [WAIT] Waiting for backend...
timeout /t 6 /nobreak >nul

REM ---- Open dashboard ----
echo [START] Opening Seller Dashboard in browser...
start "" "%~dp0frontend\index.html"

echo.
echo ============================================
echo  Dashboard:   frontend\index.html
echo  API docs:    http://127.0.0.1:8000/docs
echo ============================================
pause
