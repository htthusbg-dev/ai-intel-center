---
name: scoring-framework
description: SK-09 Chấm điểm đối tác/nhà đầu tư/KCN theo khung trọng số cấu hình được, bắt buộc dẫn claim, loại tiêu chí thiếu dữ liệu khỏi mẫu số. Dùng cho AG-08.
---
`aiic.scoring.score({"P1": {"score": 4, "based_on": "C-0001", "rationale": "..."}, "P3": {"score": None, "note": "lý do"}})`
→ điểm có trọng số, độ phủ trọng số, danh sách lỗi. `to_markdown(res)` sinh bảng. Trọng số: `config/scoring/partner.yaml`.
