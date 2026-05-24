#!/usr/bin/env bash
# Script de build para Linux/macOS (genera binario nativo, NO .exe).
# Para generar un .exe real necesitas ejecutar build.bat en Windows.

set -e

echo "=========================================="
echo "  MELASCULA CLICKER - BUILD (Unix)"
echo "=========================================="

if [ ! -d ".venv" ]; then
    echo "[1/4] Creando entorno virtual..."
    python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "[2/4] Instalando dependencias..."
pip install --upgrade pip >/dev/null
pip install -r requirements.txt

echo "[3/4] Compilando ejecutable nativo..."
pyinstaller \
    --noconfirm \
    --onefile \
    --windowed \
    --name "MelasculaClicker" \
    --collect-all customtkinter \
    src/main.py

echo "[4/4] Limpieza..."
rm -rf build MelasculaClicker.spec

echo
echo "Listo! Binario en: dist/MelasculaClicker"
