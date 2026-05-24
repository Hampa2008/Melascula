@echo off
REM ============================================================
REM  Melascula Clicker - Script de build para Windows
REM  Crea un unico .exe portable en la carpeta dist\
REM ============================================================

setlocal

echo.
echo ========================================================
echo   MELASCULA CLICKER - BUILD
echo ========================================================
echo.

REM 1) Comprobar que Python esta instalado
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python no esta instalado o no esta en el PATH.
    echo Descargalo desde https://www.python.org/downloads/
    echo Asegurate de marcar "Add Python to PATH" durante la instalacion.
    pause
    exit /b 1
)

REM 2) Crear venv si no existe
if not exist ".venv" (
    echo [1/4] Creando entorno virtual...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el venv.
        pause
        exit /b 1
    )
) else (
    echo [1/4] Entorno virtual ya existe.
)

REM 3) Instalar dependencias
echo [2/4] Instalando dependencias...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Fallo la instalacion de dependencias.
    pause
    exit /b 1
)

REM 4) Compilar con PyInstaller
echo [3/4] Compilando ejecutable...
pyinstaller ^
    --noconfirm ^
    --onefile ^
    --windowed ^
    --name "MelasculaClicker" ^
    --collect-all customtkinter ^
    --hidden-import pynput.keyboard._win32 ^
    --hidden-import pynput.mouse._win32 ^
    src\main.py

if errorlevel 1 (
    echo [ERROR] PyInstaller fallo.
    pause
    exit /b 1
)

echo [4/4] Limpiando archivos temporales...
if exist build rmdir /s /q build
if exist MelasculaClicker.spec del /q MelasculaClicker.spec

echo.
echo ========================================================
echo   LISTO! El .exe esta en: dist\MelasculaClicker.exe
echo ========================================================
echo.
pause
endlocal
