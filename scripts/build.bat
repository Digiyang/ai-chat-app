@echo off
REM Build script for Windows

echo =========================================
echo AI Chat - Build Script (Windows)
echo =========================================
echo.

REM Activate virtual environment
echo Activating virtual environment...
cd /d "%~dp0\.."

call venv\Scripts\activate.bat

REM Install build dependencies
echo Installing build dependencies...
pip install -r requirements-dev.txt

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Build with PyInstaller
echo Building application...
pyinstaller scripts\ai-chat.spec

echo.
echo =========================================
echo Build completed successfully!
echo =========================================
echo.
echo Executable location:
echo   Windows: dist\ai-chat\ai-chat.exe
echo.
echo To run the app:
echo   cd dist\ai-chat
echo   ai-chat.exe
echo.
echo NOTE: Models are downloaded from Hugging Face on first use.
echo.
pause
