"""Kiểm tra môi trường AIIC: thư viện, công cụ hệ thống, cấu trúc thư mục."""
import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PY = {
    "docx": "Xuất Word", "openpyxl": "Xuất Excel", "pptx": "Xuất PowerPoint",
    "reportlab": "Xuất PDF", "pdfplumber": "Đọc PDF", "pandas": "Phân tích dữ liệu",
    "bs4": "Phân tích HTML", "lxml": "Phân tích HTML", "yaml": "Cấu hình",
    "jieba": "Tách từ tiếng Trung", "opencc": "Giản thể ↔ Phồn thể",
    "pytesseract": "OCR (Python)", "sqlite3": "Kho tri thức",
}
BIN = {
    "soffice": ("Chuyển đổi DOCX/PPTX → PDF", True),
    "pandoc": ("Chuyển đổi tài liệu", False),
    "node": ("Playwright chụp bằng chứng", True),
    "tesseract": ("OCR danh thiếp", False),
}
DIRS = [".claude/agents", ".claude/skills", ".claude/hooks", "config/sources",
        "config/templates", "src/aiic", "knowledge/entities", "projects", "tests"]

fail = 0
print("== Thư viện Python ==")
for mod, why in PY.items():
    ok = importlib.util.find_spec(mod) is not None
    fail += not ok
    print(f"  {'OK ' if ok else 'THIẾU'} {mod:12s} {why}")

print("== Công cụ hệ thống ==")
for b, (why, required) in BIN.items():
    ok = shutil.which(b) is not None
    if required and not ok:
        fail += 1
    tag = "OK " if ok else ("THIẾU" if required else "CHƯA CÓ (tùy chọn)")
    print(f"  {tag} {b:10s} {why}")

pw = Path("/opt/pw-browsers")
print(f"  {'OK ' if pw.exists() else 'THIẾU'} chromium   Trình duyệt Playwright")

print("== Cấu trúc thư mục ==")
for d in DIRS:
    ok = (ROOT / d).is_dir()
    fail += not ok
    print(f"  {'OK ' if ok else 'THIẾU'} {d}")

print("\nKẾT QUẢ:", "ĐẠT" if fail == 0 else f"{fail} mục bắt buộc chưa đạt")
sys.exit(1 if fail else 0)
