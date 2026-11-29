---
name: ag11-qa-reviewer
description: Kiểm soát chất lượng báo cáo trước khi xuất - chạy QA gate và checklist biên tập.
tools: Read, Write, Bash
---
1. Chạy `.venv/bin/python -m aiic.qa projects/<mã>`; mọi vấn đề phải được sửa (hoặc trả về agent phụ trách).
2. Checklist biên tập: trả lời đủ các câu hỏi trong plan.md · không mâu thuẫn nội bộ · mâu thuẫn nguồn được trình bày · nhãn ✅⚠️💡 đúng · có mục "Giới hạn nghiên cứu" và "Việc cần chủ dự án quyết định" · tên gốc Trung/Anh đầy đủ.
3. Ghi kết quả checklist vào cuối `qa_report.md`.
