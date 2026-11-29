---
name: financial-ratios
description: SK-07 Chuẩn hóa BCTC và tính chỉ số tài chính bằng code (tăng trưởng, biên lợi nhuận, ROE, ROA, đòn bẩy, thanh khoản). Dùng cho AG-04.
---
`.venv/bin/python -m aiic.finance <file.json>` — đầu vào: các khoản mục kèm claim_id; đầu ra: bảng chỉ số, mỗi chỉ số ghi công thức và claim_id căn cứ (để ghi thành claim ANALYSIS). Không tính khi thiếu khoản mục → trả về "Không đủ dữ liệu".
