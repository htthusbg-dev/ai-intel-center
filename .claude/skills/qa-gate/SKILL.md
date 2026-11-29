---
name: qa-gate
description: SK-12 Cổng kiểm soát chất lượng - kiểm tra số liệu mồ côi, claim không tồn tại, nhận định không căn cứ, mâu thuẫn bị giấu. Chạy trước mọi lần xuất báo cáo.
---
`.venv/bin/python -m aiic.qa projects/<mã>` → `qa_report.md`, `qa_result.json`. Mã thoát 0 = ĐẠT.
Loại lỗi: `ledger`, `dangling`, `orphan-number`, `analysis-no-basis`, `analysis-unlabelled`, `conflict-hidden`.
