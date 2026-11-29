---
name: report-export
description: SK-10 Xuất báo cáo DOCX, XLSX, PDF, PPTX từ report.md và ledger.csv. Chỉ xuất bản chính thức khi QA đạt.
---
`.venv/bin/python -m aiic.export projects/<mã> [--formats docx,xlsx,pdf,pptx] [--draft]`
- Mẫu báo cáo: `config/templates/report_template.md`.
- `[C-0001]` → `[C0001✅]` trong tài liệu; phụ lục "Danh mục nguồn và bằng chứng" tự sinh.
- `--draft` đóng dấu "BẢN NHÁP — CHƯA QUA KIỂM SOÁT CHẤT LƯỢNG".
