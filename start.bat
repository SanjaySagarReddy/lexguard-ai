@echo off
echo ========================================
echo   LexGuard AI - Starting Services
echo ========================================
echo.

:: Start Backend in a new window
echo [1/2] Starting FastAPI Backend...
start "LexGuard Backend" cmd /k "cd /d %~dp0backend && pip install -r requirements.txt -q && python -m uvicorn main:app --reload --port 8000"

:: Wait 2 seconds then start frontend
timeout /t 2 /nobreak >nul

:: Start Frontend in a new window
echo [2/2] Starting Vite Frontend...
start "LexGuard Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo   Both services are starting!
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:5173
echo ========================================
echo.
echo Wait ~10 seconds then open your browser at:
echo http://localhost:5173
echo.
pause
