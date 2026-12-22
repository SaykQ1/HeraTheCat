#!/bin/bash
set -eu
cd "$(dirname "$0")"
if ! command -v python3.12 >/dev/null; then
    echo "Python 3.12 gerekli. https://www.python.org/downloads/release/python-31210/ adresinden macOS universal2 paketini kurup Terminal'i yeniden aç."
    exit 1
fi
python3.12 -m venv .venv
.venv/bin/python -m pip install PySide6-Essentials==6.8.3 pyinstaller==6.16.0
.venv/bin/python -m PyInstaller --noconfirm --windowed --name HeraTheCat hera.py
open dist/HeraTheCat.app

