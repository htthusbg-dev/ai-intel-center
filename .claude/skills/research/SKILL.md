---
name: research
description: SK-01 Giao việc nghiên cứu cho AIIC. Dùng khi chủ dự án gõ /research kèm tên doanh nghiệp, website, ảnh danh thiếp, mã số thuế, tên ngành hoặc lĩnh vực. Khởi động toàn bộ quy trình Master Agent.
---
# /research <yêu cầu>

1. `cd` vào thư mục dự án AIIC, chạy `.venv/bin/python -m aiic.intake "<yêu cầu>" --slug <ten-ngan>`.
2. Đọc `brief.md` vừa tạo; điền mục **Phạm vi** (3–8 gạch đầu dòng). Nếu đầu vào mơ hồ (nhiều pháp nhân trùng tên) → hỏi chủ dự án trước khi chạy tiếp.
3. Viết `plan.md` theo mẫu `config/templates/plan_template.md`.
4. Thực hiện theo hướng dẫn agent `ag00-master-orchestrator` (CLAUDE.md mục 6).
5. Kết thúc: trình bày tóm tắt ≤10 dòng, đường dẫn các tệp trong `output/`, kết quả QA, và danh sách việc cần chủ dự án quyết định.
