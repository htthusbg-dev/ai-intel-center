#!/usr/bin/env bash
# Cài đặt môi trường dự án (chạy lại được nhiều lần).
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv --system-site-packages
fi
.venv/bin/pip install -q -r requirements.txt

# Gói hệ thống cho OCR danh thiếp (cần quyền root; bỏ qua nếu không có quyền)
if ! command -v tesseract >/dev/null 2>&1; then
  echo "[setup] Chưa có tesseract. Cài bằng: apt-get install -y tesseract-ocr tesseract-ocr-vie tesseract-ocr-chi-sim tesseract-ocr-chi-tra"
fi

.venv/bin/python scripts/check_env.py
