#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${PROJECT_DIR}/.venv"
PYTHON_BIN="${PYTHON_BIN:-python}"
HOST="${NOVAKAR_HOST:-127.0.0.1}"
PORT="${NOVAKAR_PORT:-5000}"

cd "${PROJECT_DIR}"

if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
    echo "Python was not found. On Arch Linux, install it with: sudo pacman -S python python-pip"
    exit 1
fi

if [ ! -d "${VENV_DIR}" ]; then
    "${PYTHON_BIN}" -m venv "${VENV_DIR}"
fi

source "${VENV_DIR}/bin/activate"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if [ -z "${NOVAKAR_ADMIN_PASSWORD:-}" ]; then
    echo "NOVAKAR_ADMIN_PASSWORD is not set. If no admin user exists yet, set it before the first run."
fi

python app.py
