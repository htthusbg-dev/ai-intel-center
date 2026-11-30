---
name: business-card-ocr
description: SK-06 Đọc ảnh danh thiếp Việt/Trung/Anh, trích tên, chức danh, công ty, điện thoại, email, website, mã số thuế để làm đầu vào nghiên cứu.
---
1. Đọc ảnh bằng khả năng thị giác của Claude (công cụ Read với tệp ảnh); chép NGUYÊN VĂN từng dòng, không sửa chính tả.
2. `aiic.card.parse(text)` → name, titles, companies, phones, emails, websites, tax_code_vn, uscc_cn, domains, research_queries.
3. Mọi trường là hạng C (tự khai). Đưa `research_queries` vào `/research` để xác minh với nguồn hạng A (đăng ký doanh nghiệp, HKEX...).
4. Không gửi ảnh danh thiếp ra dịch vụ OCR bên ngoài.
Kiểm thử: 10 danh thiếp mẫu (người/công ty hư cấu) trong `tests/fixtures/cards/` — 64/64 trường đúng.
