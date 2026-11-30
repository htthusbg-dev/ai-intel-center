---
name: financial-ratios
description: SK-07 Trích khoản mục BCTC (IFRS/HKFRS) từ PDF, tính chỉ số tài chính và chạy quy tắc cờ đỏ kế toán FR1–FR7 bằng code. Dùng cho AG-04.
---
```python
from aiic.financials import extract, ratios, redflags
items = extract(pdf_text)        # {key: {cur, prev, page, line}} — None nếu không trích được
r = ratios(items)                # biên lợi nhuận, thanh khoản, đòn bẩy, DSO/DPO/DIO, R&D, thu nhập khác/LNTT
flags = redflags(r)              # FOUND / NOT_FOUND / NOT_CHECKED
```
- Văn bản PDF: dùng pdfplumber, thêm dòng `--- page N ---` giữa các trang.
- `line` là dòng gốc → lưu làm trích dẫn và kiểm tra bằng `aiic.evidence.verify_quote`.
- Cờ đỏ là tín hiệu cần xem xét, không phải kết luận gian lận. Thiếu dữ liệu → NOT_CHECKED, không ước lượng.
