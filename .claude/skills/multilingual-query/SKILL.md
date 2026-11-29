---
name: multilingual-query
description: SK-02 Sinh truy vấn và biến thể tên VI / 简体 / 繁體 / EN cho doanh nghiệp, người, địa danh. Dùng khi nghiên cứu đối tượng nước ngoài, đặc biệt Trung Quốc/Hồng Kông/Đài Loan.
---
- Chuyển đổi: `.venv/bin/python -m aiic.multilingual "奇瑞汽车股份有限公司"` → giản thể, phồn thể, gợi ý truy vấn.
- Mỗi câu hỏi then chốt chạy ≥2 ngôn ngữ (ngôn ngữ nước sở tại + tiếng Anh). Với DN Trung Quốc: 简体 cho đại lục, 繁體 cho HK/TW.
- Mẫu truy vấn: `"<tên>" 公告 site:hkexnews.hk`, `"<tên>" 年度报告`, `"<tên>" 越南 合资`, `"<tên VI>" giấy chứng nhận đầu tư`.
