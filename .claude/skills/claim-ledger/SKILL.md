---
name: claim-ledger
description: SK-05 Ghi, sửa, kiểm tra sổ bằng chứng (ledger.csv). Dùng mỗi khi thu thập được một thông tin quan trọng hoặc khi cập nhật trạng thái xác minh.
---
```python
import sys; sys.path.insert(0, "src")
from aiic.ledger import add_claim, update_claim
add_claim("projects/<mã>/ledger.csv", entity="...", statement="...", value="319", unit="triệu USD",
          period="2025-2029", source_url="https://...", source_title="...", source_tier="B",
          language="vi", status="UNVERIFIED", confidence="medium", notes="")
```
- Hàm từ chối claim vi phạm quy tắc (thiếu URL, thiếu kỳ, VERIFIED không đủ căn cứ, ANALYSIS không có based_on).
- Mâu thuẫn: ghi `MÂU THUẪN với C-xxxx: ...` vào `notes` của cả hai claim.
- Kiểm tra: `.venv/bin/python -m aiic.ledger projects/<mã>/ledger.csv`.
