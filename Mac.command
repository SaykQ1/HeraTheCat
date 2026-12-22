#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install PySide6-Essentials==6.8.3 pyinstaller==6.16.0
.venv/bin/python -m PyInstaller --noconfirm --windowed --name HeraTheCat --add-data "frames:frames" hera.py
open dist/HeraTheCat.app
