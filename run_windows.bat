@echo off
cd /d "%~dp0"
if not exist .venv (
  if exist "%LOCALAPPDATA%\Programs\Python\Launcher\py.exe" (
    "%LOCALAPPDATA%\Programs\Python\Launcher\py.exe" -3 -m venv .venv
  ) else if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" -m venv .venv
  ) else (
    python -m venv .venv
  )
)
if not exist .venv\Scripts\activate.bat (
  echo Failed to create virtual environment. Install Python 3.11 or 3.12 and try again.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if not exist .env copy .env.example .env
python app.py
pause
