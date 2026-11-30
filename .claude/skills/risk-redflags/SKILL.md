---
name: risk-redflags
description: SK-08 Checklist cờ đỏ thẩm định và tra danh sách trừng phạt OFAC tự động (kèm đối chứng dương, rà soát khớp mờ). Dùng cho AG-05, AG-08, AG-09.
---
- Checklist: `config/scoring/redflags.yaml`. Mỗi mục: `FOUND` (based_on claim) / `NOT_FOUND` (sources_checked) / `NOT_CHECKED` (note). Kiểm bằng `aiic.redflags.validate`.
- OFAC: `aiic.redflags.ofac_search(name, evidence_dir, min_score=90)` → hits, rows, ảnh chụp. Chạy kèm một tên đối chứng dương. Kết quả > 0 phải rà soát từng dòng và ghi claim ANALYSIS.
- Không bao giờ kết luận "không có rủi ro" khi còn mục NOT_CHECKED. OFAC chỉ là danh sách Mỹ — ghi rõ chưa tra EU/UN/UK nếu chưa tra.
