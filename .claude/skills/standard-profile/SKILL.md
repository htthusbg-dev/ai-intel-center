---
name: standard-profile
description: SK-13 Hồ sơ chuẩn (KCN, dự án FDI, doanh nghiệp) - gắn topic cho claim theo khung trường cố định, sinh bảng hồ sơ và đo độ phủ trường bắt buộc. Dùng cho AG-02, AG-06, AG-07.
---
- Khung trường: `config/profiles/{kcn,fdi_project,company}.yaml`.
- Gắn `topic="kcn.developer;kcn.area"` khi ghi claim (hoặc `update_claim(..., topic=...)`).
- `python -m aiic.profile projects/<mã> kcn` → bảng Markdown + độ phủ; trường thiếu tự ghi "Không tìm thấy dữ liệu".
