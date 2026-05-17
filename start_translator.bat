@echo off
REM Local Translation Server Launcher for Windows
REM This script installs dependencies and starts the translation server

echo.
echo ============================================================
echo   LOCAL TRANSLATION SERVER LAUNCHER
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no encontrado en PATH
    echo Descarga Python desde: https://www.python.org/downloads/
    echo Asegúrate de marcar "Add Python to PATH" durante la instalación
    pause
    exit /b 1
)

echo [OK] Python encontrado
python --version

REM Create venv if it doesn't exist
if not exist "venv" (
    echo.
    echo Creando entorno virtual...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual
        pause
        exit /b 1
    )
)

REM Activate venv
echo Activando entorno virtual...
call venv\Scripts\activate.bat

REM Install dependencies using Python installer (more robust)
echo.
echo Instalando dependencias...
python install_deps.py

if errorlevel 1 (
    echo.
    echo [ERROR] Fallo crítico en dependencias
    echo Por favor intenta esto manualmente en una terminal CMD:
    echo.
    echo pip install --force-reinstall --no-cache-dir googletrans flask requests
    echo.
    pause
    exit /b 1
)

echo [OK] Todas las dependencias listas

REM Start server
echo.
echo ============================================================
echo   SERVIDOR ACTIVO
echo ============================================================
echo.
echo URL: http://localhost:5000/translate
echo Presiona CTRL+C para detener
echo.
python local_translator_server.py

pause
