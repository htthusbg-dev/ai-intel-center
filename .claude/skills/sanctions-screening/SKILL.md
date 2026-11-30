---
name: sanctions-screening
description: SK-14 Sàng lọc tên cá nhân/tổ chức trên danh sách trừng phạt UN, EU, UK (tệp gốc chính thức) và OFAC (trang tra cứu), có đối chứng dương và rà soát khớp mờ.
---
```python
from aiic.sanctions import download, load, screen
download("knowledge/sanctions")            # cập nhật tệp gốc; meta.json lưu ngày tạo + SHA-256
R = load("knowledge/sanctions")            # ~55.000 tên và bí danh
screen("Tên cần tra", R)                   # danh sách khớp kèm điểm và lý do
```
- Chạy kèm tên đối chứng dương (UN: Al-Qaida; EU/UK: Bank Melli Iran). Đối chứng = 0 → dừng, không tin kết quả.
- Ưu tiên không bỏ sót: truy vấn ≥2 từ mà mọi từ đều có trong tên → luôn đưa ra để người rà soát.
- Mọi kết quả > 0 phải rà soát và ghi claim ANALYSIS (dương tính thật/giả).
