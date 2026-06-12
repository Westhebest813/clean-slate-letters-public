@echo off
setlocal
title Clean Slate Letters
cd /d "%~dp0"

echo.
echo   ============================================
echo     CLEAN SLATE LETTERS
echo   ============================================
echo.

REM --- make sure Ollama is up (start it quietly if not) ---
curl -s -o nul http://localhost:11434/api/tags
if errorlevel 1 (
  echo   Starting Ollama...
  start "" /min ollama serve
  echo   Waiting for Ollama to come online...
  timeout /t 4 /nobreak >nul
)

REM --- pick a python that actually runs (py launcher may be broken) ---
set "PY="
for %%C in (python python3) do (
  if not defined PY ( %%C --version >nul 2>nul && set "PY=%%C" )
)
if not defined PY ( py -3 --version >nul 2>nul && set "PY=py -3" )
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python314\python.exe" set "PY=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
if not defined PY (
  echo   No working Python found on PATH. Install from python.org, then re-run.
  pause
  exit /b 1
)
echo   Using Python: %PY%

echo   Launching UI... your browser will open.
echo   (Keep this window open. Close it to stop.)
echo   IMPORTANT: open the app from the browser tab that opens,
echo   NOT by double-clicking index.html.
echo.

%PY% server.py
set EXITCODE=%errorlevel%

echo.
if not "%EXITCODE%"=="0" (
  echo   Server exited with error code %EXITCODE%.
  echo   Make sure Python and Ollama are installed and on PATH.
) else (
  echo   Server stopped.
)
pause
