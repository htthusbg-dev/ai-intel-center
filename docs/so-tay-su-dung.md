# Sổ tay sử dụng — AI Business & Investment Intelligence Center (AIIC)

## 1. Giao việc
**Cách 1 — trang giao việc (điện thoại hoặc máy tính):** https://claude.ai/artifact/D7gtVEagkEoU9o6Nq5yDb3
1. Nhập yêu cầu: tên doanh nghiệp, website, mã số thuế, tên ngành, khu công nghiệp, tỉnh…
2. Chọn loại nghiệp vụ (hoặc để "Tự nhận diện"), mức ưu tiên, hạn, định dạng đầu ra → **Giao việc**.
3. Mở phiên Claude Code của dự án và nhắn: **"xem việc mới"**. Claude đọc các việc trạng thái *Mới* và thực hiện.

**Cách 2 — nhắn trực tiếp trong phiên Claude Code:** `/research <yêu cầu>` hoặc mô tả bằng lời.

**Danh thiếp:** gửi ảnh danh thiếp trong phiên; hệ thống đọc ảnh, tách tên, chức danh, công ty, mã số thuế rồi dùng làm đầu vào nghiên cứu.

## 2. Theo dõi và nghiệm thu
| Trạng thái | Ý nghĩa | Anh/chị cần làm |
|---|---|---|
| Mới | Đã giao, chưa nhận | — |
| Đang làm | Claude đang nghiên cứu | — |
| Cần bổ sung | Thiếu thông tin đầu vào (xem câu hỏi trong kết quả) | Trả lời câu hỏi |
| Chờ nghiệm thu | Báo cáo đã qua QA, có trong danh mục hồ sơ | Đọc báo cáo, nhắn "nghiệm thu <mã việc>" hoặc góp ý |
| Hoàn thành | Đã nghiệm thu | — |

## 3. Đọc báo cáo
- **✅ Đã xác minh:** ≥1 nguồn hạng A (cơ quan nhà nước, sở giao dịch, BCTC kiểm toán, công bố chính thức) hoặc ≥2 nguồn hạng B độc lập, đã đọc trang/tài liệu gốc.
- **⚠️ Chưa xác minh:** 1 nguồn B/C, nguồn mâu thuẫn, hoặc chỉ có tóm tắt từ công cụ tìm kiếm.
- **💡 Nhận định:** suy luận của hệ thống, luôn dẫn mã thông tin căn cứ.
- **[C0012✅]:** mã thông tin trong sổ bằng chứng. Tra nguồn, thời điểm truy cập, trích dẫn nguyên văn và ảnh chụp trong phụ lục DOCX/PDF hoặc sheet "Sổ bằng chứng" của XLSX.
- **🚩 Cờ đỏ:** tín hiệu cần xem xét theo quy tắc cố định — không phải kết luận gian lận.
- Mục **"Mâu thuẫn giữa các nguồn"** luôn nêu đủ các phiên bản số liệu; mục **"Giới hạn nghiên cứu"** nêu rõ phần chưa tra được.

## 4. Đầu ra
Mỗi việc có thư mục `projects/<mã việc>/`:
`brief.md` (phiếu giao việc) · `plan.md` · `ledger.csv` (sổ bằng chứng) · `evidence/` (ảnh chụp trang, PDF gốc, trích dẫn) · `report.md` · `qa_report.md` · `output/` (DOCX, PDF, XLSX, PPTX).

## 5. Quy tắc an toàn (Hiến chương, `CLAUDE.md`)
- Không bịa số liệu; không có nguồn thì ghi "Không tìm thấy dữ liệu".
- Mỗi lần cần mở tên miền mới, hệ thống hiện thẻ xin duyệt — anh/chị bấm duyệt hoặc từ chối.
- Không mua dịch vụ, không đăng nhập, không vượt captcha/tường phí, không gửi dữ liệu ra ngoài (hook bảo vệ chặn lệnh gửi dữ liệu).
- Tài liệu chỉ anh/chị có (BCTC tải từ cổng có đăng nhập, ảnh tra cứu cổng đăng ký doanh nghiệp…) có thể gửi trực tiếp vào phiên để nâng mức xác minh.

## 6. Kho tri thức
Nghiên cứu lại một đối tượng cũ: hệ thống tự chép thông tin đã có và đánh dấu quá hạn (trừng phạt 30 ngày, số liệu 180 ngày, định danh 365 ngày); nhận định cũ không được chép.

## 7. Vận hành kỹ thuật (cho người quản trị)
- Cài đặt phiên mới: `bash scripts/setup.sh`; kiểm thử: `.venv/bin/python -m pytest -q`.
- Cập nhật danh sách trừng phạt: `.venv/bin/python -c "from aiic.sanctions import download; download('knowledge/sanctions')"`.
- Mã nguồn và hồ sơ lưu trong repo GitHub riêng tư `htthusbg-dev/ai-intel-center`.
