# Tiến độ & nghiệm thu

Quyết định của chủ dự án (29/11/2026):
- Đồng ý dùng repo GitHub riêng tư để lưu trữ.
- **Mỗi lần mở mạng tới tên miền mới phải xin ý kiến.**
- Không dùng Google Drive làm mặc định.
- Báo cáo tiếng Việt, kèm tên gốc Trung/Anh.
- Ca thử đầu tiên (P1-06): Chery × Geleximco — Nhà máy ô tô GEL-O&J (Omoda & Jaecoo Việt Nam), KCN Hưng Phú, Hưng Yên (khánh thành 29/11/2026 theo báo chí).

## Giai đoạn 0 — Nền tảng

| Mã | Trạng thái | Kết quả | Tiêu chí nghiệm thu |
|---|---|---|---|
| P0-01 Repo GitHub riêng tư | ✅ Xong | Repo `htthusbg-dev/ai-intel-center` (Private), đẩy thành công 30/11/2026 | Push thành công; mở phiên mới clone lại được |
| P0-02 Hiến chương + quyền hạn | ✅ Xong (chờ nghiệm thu) | `CLAUDE.md`, `.claude/settings.json`, `.claude/hooks/guard.py` | Lệnh gửi dữ liệu ra ngoài / đổi quyền bị chặn — kiểm thử `tests/test_guard.py` đạt |
| P0-03 Môi trường | ✅ Xong một phần | `.venv`, `requirements.txt`, `scripts/setup.sh`, `scripts/check_env.py` → ĐẠT. Thiếu `tesseract` (cần apt, chờ duyệt; chỉ cần ở P3-03) | `check_env.py` báo ĐẠT |
| P0-04 Danh sách tên miền | ✅ Xong | Chủ dự án duyệt 20 tên miền (30/11). 18/20 truy cập được (90%); tracuunnt.gdt.gov.vn ngắt kết nối, gsxt.gov.cn trả 403 | Sau khi duyệt, ≥90% truy cập được |
| P0-05 Khung dự án + thư viện | ✅ Xong (chờ nghiệm thu) | Cấu trúc thư mục, `src/aiic/ledger.py` (sổ bằng chứng có kiểm tra quy tắc), danh mục nguồn `config/sources/` | Đúng cấu trúc; `pytest` 10/10 đạt |

## P0-04 — Đề xuất tên miền cần mở cho ca thử (chờ chủ dự án duyệt)

Mục đích: chụp ảnh/tải PDF gốc làm bằng chứng. Chỉ đọc (GET), không gửi dữ liệu.

| # | Tên miền | Lý do | Hạng |
|---|---|---|---|
| 1 | dangkykinhdoanh.gov.vn | Pháp nhân Geleximco, liên doanh GEL-O&J | A |
| 2 | tracuunnt.gdt.gov.vn | Mã số thuế, trạng thái | A |
| 3 | hungyen.gov.vn | Chủ trương đầu tư, KCN Hưng Phú | A |
| 4 | chinhphu.vn | Văn bản, tin chính thức lễ khánh thành | A |
| 5 | www.hkexnews.hk | Công bố/BCTC của Chery (nếu niêm yết HK — cần kiểm tra) | A |
| 6 | www.cninfo.com.cn | Công bố liên quan Chery tại A-share (nếu có) | A |
| 7 | www.gsxt.gov.cn | Đăng ký DN Chery (có thể bị captcha/chặn) | A |
| 8 | sanctionssearch.ofac.treas.gov | Sàng lọc trừng phạt | A |
| 9 | theinvestor.vn | Lưu bằng chứng tin vốn đầu tư | B |
| 10 | nhandan.vn | Lưu bằng chứng tin khởi công | B |
| 11 | www.vietnam.vn | Lưu bằng chứng tin khánh thành | B |
| 12 | baodautu.vn | Tin liên doanh 800 triệu USD | B |

Website chính thức của Geleximco, Chery, Omoda & Jaecoo Việt Nam: **chưa xác minh được tên miền** → sẽ xác minh rồi xin ý kiến riêng.

## Giai đoạn 1 — MVP luồng nghiên cứu đầu-cuối (29/11/2026)

| Mã | Trạng thái | Kết quả | Kiểm chứng |
|---|---|---|---|
| P1-01 Intake + Master | ✅ | `src/aiic/intake.py`, skill `/research`, agent AG-00/AG-01 | Nhận diện đúng 10/10 ca mẫu (`tests/test_pipeline.py`) |
| P1-02 Sổ bằng chứng + bằng chứng | ✅ | `ledger.py` (thêm `collected_via`), `evidence.py` | 100% claim có URL + thời điểm; ảnh chụp trang: **chưa làm được** (mạng chưa mở) |
| P1-03 Company Researcher + nguồn VN | ✅ | AG-02, `config/sources/` | Ca thử: định danh 5 đối tượng, 0 số liệu thiếu nguồn |
| P1-04 Fact-check + QA | ✅ | `qa.py`, AG-10, AG-11 | Bắt 5/5 lỗi cài sẵn; trong ca thử bắt 2 lỗi thật |
| P1-05 Xuất báo cáo | ✅ (vượt phạm vi: cả PDF, PPTX) | `export.py` | Mở được DOCX/XLSX/PDF/PPTX; chặn xuất khi QA chưa đạt |
| P1-06 Ca thử Chery × Geleximco | ⏳ Chờ nghiệm thu | `projects/20261129-chery-geleximco/output/` | 29 claim (24 dữ kiện ⚠️ + 5 nhận định 💡), 0 ✅ do chưa có nguồn A |

Bổ sung ngoài kế hoạch: khung cho P2–P4 (`multilingual.py`, `finance.py`, `kb.py`, 12 skill, 13 agent, checklist cờ đỏ, khung chấm điểm).

Hạn chế đã biết:
- Công cụ đọc trang (web-fetch) cũng bị chặn ở cấp mạng → mọi thông tin chỉ từ tóm tắt tìm kiếm; quy tắc mới: tóm tắt tìm kiếm không bao giờ được gắn VERIFIED.
- Tesseract OCR chưa cài (cần quyền cài gói hệ thống).
- Repo GitHub chưa có → dữ liệu chỉ nằm trên máy chủ tạm.

## Cập nhật 30/11/2026 — Ca thử phiên bản 2 (sau khi mở mạng)

- Chụp 15 trang báo (ảnh + HTML + văn bản) và tải thông báo kết quả năm 2025 của Chery trên HKEXnews (hạng A).
- Bổ sung: kiểm tra trích dẫn nguyên văn (`verify_quote`), đối chứng hai chiều (`propagate_corroboration`), sửa lỗi chụp trang.
- Kết quả: 48 claim — 23 ✅ Đã xác minh (9 từ HKEX hạng A), 18 ⚠️, 7 💡. QA ĐẠT.
- Đọc trang gốc phát hiện 2 lỗi của tóm tắt tìm kiếm (quy mô IPO, diện tích) và giải thích được 2 mâu thuẫn (319/800 triệu USD; ngày 12/5/2025).
- Còn mở: tra cổng đăng ký doanh nghiệp (captcha), 5 tên miền chưa mở (marklines.com, english.vov.vn, cafeland.vn, thuvienphapluat.vn, acnnewswire.com).

## Cập nhật 30/11/2026 (2) — Ca thử phiên bản 3

- Chủ dự án duyệt mở thêm 5 tên miền: marklines.com, english.vov.vn, cafeland.vn, thuvienphapluat.vn, acnnewswire.com.
  - Đọc được: VOV, Cafeland, ACN. Không đọc được: MarkLines (cần tài khoản trả phí), thuvienphapluat (Cloudflare chặn) → không vượt.
- Tra cổng ĐKKD (dichvuthongtin.dkkd.gov.vn): trang tìm kiếm không trả kết quả cho truy vấn tự động → cần tra thủ công.
- **Đính chính:** nhận định phiên bản 2 "12/5/2025 chỉ là khởi công KCN" là SAI. VOV + Cafeland cho thấy nhà máy động thổ 12/5/2025 và có lễ khởi công thứ hai 30/10/2025. Bài học: nhận định dựa trên tóm tắt tìm kiếm phải gắn độ tin cậy thấp — đã làm đúng (confidence=medium) và đã được sửa khi có nguồn gốc.
- Kết quả: 49 claim — 27 ✅, 15 ⚠️, 7 💡. QA ĐẠT.
- Cải tiến đề xuất: QA kiểm tra giá trị số trong câu báo cáo khớp với giá trị của claim được dẫn (hiện kiểm thủ công).

## Giai đoạn 2 — Agent chuyên môn (30/11/2026)

| Mã | Trạng thái | Kết quả | Kiểm chứng |
|---|---|---|---|
| P2-01 Phân tích tài chính | ✅ | `aiic/financials.py`: trích 20/20 khoản mục từ PDF HKEX, chỉ số 2 năm, 7 quy tắc cờ đỏ | Chỉ số tính lại khớp (test); ca thử: 5 cờ đỏ FOUND cho Chery |
| P2-02 Ngành & thị trường | ◐ Công cụ xong, chưa chạy thật | `aiic/market.py` đối chiếu ước tính | Test đạt; cần mở tên miền nguồn ngành (VAMA, thống kê) |
| P2-03 Thẩm định nhà đầu tư | ✅ (OFAC) / ◐ (EU/UN/UK) | `aiic/redflags.py`: OFAC tự động + đối chứng dương + rà soát khớp mờ; checklist RF01–RF10 | ROSNEFT 9 kết quả (đối chứng); GEL-O&J 4 khớp mờ → dương tính giả |
| P2-04 Hồ sơ KCN | ✅ | `aiic/profile.py` + `config/profiles/kcn.yaml` | KCN Hưng Phú: độ phủ trường bắt buộc 78% (thiếu lấp đầy, giá thuê) |
| P2-05 FDI | ✅ | `config/profiles/fdi_project.yaml` | GEL-O&J: độ phủ 90% (thiếu tỷ lệ góp vốn) |
| P2-06 Chấm điểm đối tác | ✅ | `aiic/scoring.py` | Chery 3,73/5 trên 75% trọng số; điểm thiếu căn cứ bị từ chối (test) |

Cải tiến QA: bỏ qua mã nội bộ (RF04, P2-02...) khi tìm số liệu thiếu nguồn. Kiểm thử: 26/26.
Ca thử: 75 claim (45 ✅, 15 ⚠️, 15 💡), QA ĐẠT, 75/75 claim được dẫn.

## Giai đoạn 3 — Đa ngôn ngữ, Trung Quốc, danh thiếp (30/11/2026)

Chủ dự án duyệt mở thêm 19 tên miền (nguồn ngành, danh sách trừng phạt, sở giao dịch TQ). Truy cập được: nso.gov.vn, vneconomy, vietnamnet, EU (webgate), UK (sanctionslist.fcdo.gov.uk/docs), UN (qua unsolprodfiles.blob.core.windows.net), SSE, SZSE, CNINFO. Từ chối kết nối: vama.org.vn, customs.gov.vn, gso.gov.vn.

| Mã | Trạng thái | Kết quả | Kiểm chứng |
|---|---|---|---|
| P3-01 Truy vấn đa ngôn ngữ, chuẩn hóa tên | ✅ | `aiic/china.resolve` (HKEX) + OpenCC + `legal_names_from_filing` | 10/10 doanh nghiệp TQ đúng mã, tên EN/繁/简 |
| P3-02 AG-09 + nguồn TQ/HK | ✅ (HKEX) / ◐ (CNINFO tìm kiếm) | Tra 101 công bố của Chery, tải BCTN 2025 + BC giữa niên độ 2026, tìm toàn văn | DN niêm yết: lấy được tài liệu gốc từ sở giao dịch. CNINFO tìm kiếm cần POST → chờ chủ dự án cho phép |
| P3-03 OCR danh thiếp | ✅ | `aiic/card.py` + đọc ảnh bằng thị giác Claude | 10 danh thiếp mẫu VI/简/繁/EN: 60/64 lần đầu → sửa 3 lỗi → 64/64 |
| Bổ sung P2-03 | ✅ | `aiic/sanctions.py`: UN/EU/UK từ tệp gốc (~55.000 tên) | Đối chứng dương đạt cả 3 danh sách; sửa lỗi bỏ sót "Saddam Hussein" |
| Bổ sung P2-02 | ◐ | Bối cảnh thị trường ô tô VN qua báo chí dẫn VAMA/Cục Thống kê/Hải quan | VAMA chặn kết nối → quy mô thị trường vẫn ⚠️ |

Lỗi phát hiện và sửa: chuẩn hóa Unicode NFC khi kiểm trích dẫn (web tiếng Việt dùng dấu tổ hợp). Tesseract vẫn chưa cài (không cần cho luồng đọc ảnh bằng Claude).
Ca thử: 90 claim (50 ✅, 22 ⚠️, 18 💡), QA ĐẠT. Kiểm thử: 31/31.

## Giai đoạn 4 — Xuất bản, kho tri thức, giao diện (30/11/2026)

| Mã | Trạng thái | Kết quả | Kiểm chứng |
|---|---|---|---|
| P4-01 PDF & PPTX | ✅ | `aiic/design.py`: DOCX/PDF có trang bìa, mục lục, đầu/chân trang số trang, bảng tô màu, phụ lục nguồn; PPTX 16:9 có bìa, slide chỉ số, chương trình, bảng gốc PowerPoint, tự chia slide | Kiểm tra trực quan bản PDF (22 trang) và PPTX (41 slide); tiếng Việt + chữ Hán + nhãn ✅⚠️💡 hiển thị đúng; đã sửa 4 lỗi bố cục |
| P4-02 Kho tri thức | ✅ | `aiic/kb.py`: lưu toàn bộ claim, tìm lại, `reuse` sang nhiệm vụ mới, TTL theo loại (trừng phạt 30 ngày, số liệu 180, định danh 365) | Test: tái sử dụng không chép nhận định, hạ trạng thái claim quá hạn và claim xác minh chéo, không nhân bản khi chạy lại |
| P4-03 Giao diện giao việc | ✅ | Trang riêng tư https://claude.ai/artifact/D7gtVEagkEoU9o6Nq5yDb3 (mã nguồn `ui/giao-viec.html`): giao việc 1 bước, theo dõi trạng thái, danh mục hồ sơ; `aiic/portal.py` sinh danh mục | Đọc lại dữ liệu ở quyền view/interact đạt; đã ghi việc và hồ sơ ca thử thật |

Kiểm thử: 32/32.

## Giai đoạn 5 — Nghiệm thu tổng thể (30/11/2026)

Chủ dự án giao 7 ca qua chat (ghi vào trang giao việc). Kết quả:

| Ca | Lĩnh vực | Mã việc | Trạng thái | Thông tin (✅/⚠️/💡) | Ghi chú |
|---|---|---|---|---|---|
| 1 | DN Trung Quốc — "Bái Xin" = 佰信集团 / Bayshine Vietnam | 20261130-baixin | Hoàn thành (đã nghiệm thu 30/11/2026) | 28 (6/16/6) | DN dịch vụ đưa DN TQ ra nước ngoài; khai trương VN 26/6/2025; MST ứng viên 0319230664 (chưa xác minh); nguồn DN chỉ hạng C |
| 2 | Thẩm định nhà đầu tư — Chery | 20261130-chery-dd | Chờ nghiệm thu | 65 (46/11/8) | Tái sử dụng 39 claim từ kho tri thức; BC giữa niên độ 2026 HKEX |
| 3 | Doanh nghiệp — KBC | 20261130-kbc | Chờ nghiệm thu | 35 (11/17/7) | Chung hồ sơ với Ca 5 |
| 4 | Ngành — bán dẫn | 20261130-ban-dan | Chờ nghiệm thu | 18 (7/6/5) | SIA + QĐ 1018/QĐ-TTg |
| 5 | Tài chính — KBC | 20261130-kbc | Chờ nghiệm thu | (như Ca 3) | 3 con số lợi nhuận 2025 mâu thuẫn; chưa có BCTC kiểm toán gốc |
| 6 | KCN — Quảng Trị "của KBC" | 20261130-kcn-quang-tri | Chờ nghiệm thu | 10 (4/3/3) | Tiền đề chưa đúng: KCN Quảng Trị của VSIP–Amata–Sumitomo |
| 7 | FDI — Quảng Trị | 20261130-fdi-quang-tri | Chờ nghiệm thu (v2) | 17 (2/10/5) | Làm lại: mọi số liệu từ trang gốc; lũy kế 66 dự án, 4,484 tỷ USD (giám sát HĐND); sửa phạm vi 15 dự án là ngoài KKT, KCN |

Tất cả 6 ca có kết quả: QA ĐẠT, xuất đủ DOCX/PDF/XLSX/PPTX, cập nhật trang giao việc và danh mục hồ sơ.
Lĩnh vực "Đánh giá đối tác" được kiểm qua phần chấm điểm trong Ca 2.

Cải tiến phát sinh trong nghiệm thu:
- `aiic/build.py` — bộ dựng sổ bằng chứng dùng chung.
- `capture_page(wait_ms=…)` — chờ trang tải dữ liệu bằng JavaScript.
- `aiic/financials` — hỗ trợ báo cáo giữa niên độ (tiêu đề "INTERIM…", quy đổi số ngày theo kỳ; không kết luận tăng trưởng khi kỳ so sánh lệch).
- `aiic/profile` — tự gắn 💡 khi dòng hồ sơ dẫn nhận định.
- QA phát hiện mâu thuẫn bị ẩn khi tái sử dụng (Ca 2).

Hạn chế / chờ chủ dự án:
- Đẩy lên GitHub bị bộ kiểm duyệt an toàn của môi trường chặn từ lần commit KBC (các commit vẫn ở máy chủ).
- Website KBC, VAMA, Cục Hải quan, Nhà Đầu Tư từ chối kết nối; Vietstock/Simplize cần đăng nhập — không vượt.
- P5-02: sổ tay `docs/so-tay-su-dung.md`.
Kiểm thử: 34/34.
