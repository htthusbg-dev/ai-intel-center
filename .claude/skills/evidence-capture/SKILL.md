---
name: evidence-capture
description: SK-04 Lưu bằng chứng cho claim - trích dẫn nguyên văn (luôn dùng được) hoặc ảnh chụp/HTML trang (chỉ khi tên miền được mở mạng).
---
- Trích dẫn: `aiic.evidence.save_text_evidence(evidence_dir, key, url, quote, tool="web-fetch")` → JSON có URL, thời điểm, SHA-256. Ghi đường dẫn vào `evidence_path` của claim.
- Ảnh chụp: `aiic.evidence.capture_page(evidence_dir, key, url)`; trả về None nếu bị chặn mạng → KHÔNG giả lập, ghi chú "chưa chụp được: mạng chưa mở".
- Trích dẫn phải là nguyên văn do công cụ trả về, không diễn giải.
