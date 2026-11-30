"""Sổ bằng chứng — Ca 7: Dòng vốn FDI vào Quảng Trị — phiên bản 2 (làm lại theo yêu cầu, 30/11/2026).

Thay đổi so với v1: thay các tóm tắt tìm kiếm bằng trang gốc đã chụp (báo cáo giám sát HĐND tỉnh qua Báo Đầu tư,
số liệu KKT/KCN 08/2026, hội nghị công bố quy hoạch 04/07/2026 có hai nguồn độc lập); sửa phạm vi con số
"15 dự án ~299 triệu USD" (chỉ khu vực NGOÀI KKT, KCN).
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from aiic.build import Builder  # noqa: E402
from aiic.market import triangulate  # noqa: E402

b = Builder(HERE)
QT = "Tỉnh Quảng Trị — FDI"
KCN_DIR = HERE.parent / "20261130-kcn-quang-tri" / "evidence" / "pages"
for ext in ("txt", "png", "html"):
    src = KCN_DIR / f"Q04-nhandan-kcn.{ext}"
    if src.exists() and not (b.ev / "pages" / src.name).exists():
        shutil.copy(src, b.ev / "pages" / src.name)

b.add_page("F04", "https://baodautu.vn/quang-tri-kien-quyet-xu-ly-cac-du-an-cham-tien-do-d606487.html", "Báo Đầu tư — Quảng Trị kiên quyết xử lý các dự án chậm tiến độ (28/05/2026)", "F04-baodautu-chamtiendo")
b.add_page("F05", "https://baodautu.vn/hdnd-tinh-quang-tri-thong-qua-nghi-quyet-de-xu-ly-151-du-an-cham-tien-do-d646461.html", "Báo Đầu tư — HĐND tỉnh Quảng Trị thông qua nghị quyết xử lý 151 dự án chậm tiến độ (18/07/2026)", "F05-baodautu-hdnd151")
b.add_page("F07", "https://theinvestor.vn/central-vietnam-province-quang-tri-revises-development-plan-secures-77-bln-in-investment-commitments-d19462.html", "The Investor — Quang Tri revises development plan, secures $7.72 bln in investment commitments (06/07/2026)", "F07-theinvestor-772")
b.add_page("F08", "https://doanhnhan.baophapluat.vn/quang-tri-thu-hut-12-du-an-moi-vao-kkt-kcn-voi-tong-von-hon-2-000-ty-dong-e8e7c7ed.html", "Doanh Nhân — Quảng Trị thu hút 12 dự án mới vào KKT, KCN (01/08/2026)", "F08-dn-12duan")
b.add_page("F10", "https://tapchicongthuong.vn/quang-tri-cong-bo-quy-hoach-moi--don-gan-200-000-ty-dong-von-dau-tu-531155.htm", "Tạp chí Công Thương — Quảng Trị công bố Quy hoạch mới, đón gần 200.000 tỷ đồng vốn đầu tư", "F10-tcct-200k")
b.add_page("Q04", "https://nhandan.vn/quang-tri-thu-hut-dau-tu-vao-khu-cong-nghiep-post928669.html", "Nhân Dân — Quảng Trị thu hút đầu tư vào khu công nghiệp (08/12/2025)", "Q04-nhandan-kcn")

# --- Lũy kế toàn tỉnh (báo cáo giám sát HĐND tỉnh, qua Báo Đầu tư)
c1 = b.page("F05", QT, "Toàn tỉnh có 66 dự án FDI còn hiệu lực, tổng vốn đăng ký 4,484 tỷ USD (kết quả giám sát của HĐND tỉnh)",
            "có 66 dự án FDI còn hiệu lực với tổng vốn đăng ký 4,484 tỷ USD", value="4.484", unit="tỷ USD", period="Đến hết quý I/2026",
            confidence="high", notes="Nguồn gốc: báo cáo giám sát trình HĐND tỉnh; chưa đọc được văn bản gốc trên cổng HĐND (tên miền chưa mở).")
c2 = b.page("F05", QT, "Trong đó 50 dự án FDI đang hoạt động (1,699 tỷ USD) và 16 dự án đang triển khai xây dựng (2,784 tỷ USD); tạo việc làm thường xuyên cho hơn 3.500 lao động",
            "Hiện có 50 dự án FDI đang hoạt động với tổng vốn đầu tư đăng ký là 1,699 tỷ USD; 16 dự án đang triển khai xây dựng với tổng số vốn đăng ký là 2,784 tỷ USD",
            value="1.699", unit="tỷ USD", period="Đến hết quý I/2026", confidence="high")
c3 = b.page("F05", QT, "Khu vực NGOÀI KKT, KCN: từ đầu 2021 đến hết quý I/2026 thu hút thêm 15 dự án FDI, tổng vốn gần 299 triệu USD",
            "khu vực ngoài khu kinh tế -  khu công nghiệp (KKT, KCN) thu hút thêm 1", value="299", unit="triệu USD",
            period="01/2021–Q1/2026 (ngoài KKT, KCN)", confidence="high")
c3b = b.page("F04", QT, "Báo Đầu tư (05/2026, dẫn Sở Tài chính): 15 dự án FDI được cấp GCN đăng ký đầu tư, khoảng 298,918 triệu USD; thêm 16 trường hợp góp vốn, mua cổ phần khoảng 130,35 triệu USD",
             "toàn tỉnh có 15 dự án được cấp giấy chứng nhận đăng ký đầu tư với tổng vốn đăng ký khoảng 298,918 triệu USD", value="298.918",
             unit="triệu USD", period="01/2021–03/2026 (ngoài KKT, KCN)", confidence="high",
             notes="Hai bài cùng Báo Đầu tư → không tính là 2 nguồn độc lập. Bài F05 cho thấy phạm vi là khu vực ngoài KKT, KCN (v1 hiểu nhầm là toàn tỉnh).")
# --- KKT, KCN
k1 = b.page("Q04", QT, "Đến 12/2025: KKT, KCN thu hút 394 dự án (241.000 tỷ đồng), trong đó 18 dự án FDI khoảng 66.000 tỷ đồng",
            "trong đó 18 dự án có vốn đầu tư trực tiếp nước ngoài (FDI) với tổng mức đầu tư khoảng 66.000 tỷ đồng", value="66000",
            unit="tỷ đồng", period="08/12/2025 (KKT, KCN)", confidence="medium")
k2 = b.page("F08", QT, "Đến 08/2026: KKT, KCN có 404 dự án còn hiệu lực (hơn 288.111 tỷ đồng), trong đó 19 dự án FDI khoảng 72.446 tỷ đồng (tương đương 2,9 tỷ USD)",
            "Trong đó có 19 dự án FDI với tổng vốn đăng ký khoảng 72.446 tỷ đồng (tương đương 2,9 tỷ USD)", value="72446", unit="tỷ đồng",
            period="01/08/2026 (KKT, KCN)", confidence="medium")
# --- Hội nghị công bố quy hoạch 04/07/2026 (2 nguồn độc lập)
h1 = b.page("F07", QT, "Ngày 04/07/2026 tỉnh công bố quy hoạch điều chỉnh và trao chủ trương, GCN đầu tư, văn bản nghiên cứu cho 33 dự án, tổng vốn khoảng 7,72 tỷ USD",
            "granting approvals for 33 projects worth about $7.72", value="7.72", unit="tỷ USD", period="04/07/2026", language="en",
            confidence="high")
h2 = b.page("F10", QT, "Tạp chí Công Thương: tổng vốn đăng ký trao tại hội nghị 194.580 tỷ đồng (tương đương 7,719 tỷ USD)",
            "Tổng nguồn vốn đăng ký đầu tư được trao tại Hội nghị là 194.580 tỷ đồng, (tương đương 7,719 tỷ USD)", value="7.719",
            unit="tỷ USD", period="04/07/2026", confidence="high", status="VERIFIED", corr=h1)
h3 = b.page("F10", QT, "Trong đó: 29 dự án được trao chủ trương/GCN với 118.777 tỷ đồng (4,712 tỷ USD), gồm 5 dự án FDI với 9.117 tỷ đồng; 4 đề xuất chỉ được chấp thuận nghiên cứu, khảo sát (75.803 tỷ đồng)",
            "trong đó có 05 dự án đầu tư trực tiếp nước ngoài (FDI) với tổng vốn đăng ký 9.117 tỷ đồng", value="9117", unit="tỷ đồng",
            period="04/07/2026", confidence="high")
# --- Rủi ro thực thi
r1 = b.page("F05", QT, "Kết quả giám sát: còn 151 dự án chậm tiến độ chưa xử lý — 35 trong KKT, KCN và 116 ngoài KKT, KCN",
            "Quảng Trị vẫn còn 151 dự án chậm tiến độ chưa được xử lý", value="151", unit="dự án", period="07/2026", confidence="high")
r2 = b.page("F04", QT, "Ngoài KKT, KCN: 38 dự án chậm tiến độ chưa được giao đất, cho thuê đất (một số vào kế hoạch thanh tra 2026)",
            "toàn tỉnh còn 38 dự án chậm tiến độ chưa được giao đất, cho thuê đất", value="38", unit="dự án",
            period="05/2026 (nhóm chưa giao đất)", confidence="medium", notes="Phạm vi hẹp hơn con số 151 dự án chậm tiến độ (bài F05).")
b.add_page("F11", "https://www.vietnamplus.vn/quang-tri-lap-to-cong-tac-dac-biet-xu-ly-du-an-cham-tien-do-post1146519.vnp", "VietnamPlus — Quảng Trị lập tổ công tác đặc biệt xử lý dự án chậm tiến độ", "F11-vnplus-togiaccongtac")
b.add_page("F12", "https://thanhtra.com.vn/ban-chi-dao-236-D2B8327E4/quang-tri-quyet-liet-thao-go-xu-ly-dut-diem-151-du-an-dau-tu-ngoai-ngan-sach-cham-tien-do-trong-nam-2026-6fd1a6bfb.html", "Thanh Tra — Quảng Trị quyết liệt xử lý dứt điểm 151 dự án chậm tiến độ trong năm 2026", "F12-thanhtra-151")
b.add_page("F13", "https://tienphong.vn/nhieu-du-an-dau-tu-ngoai-ngan-sach-o-quang-tri-dap-chieu-keo-dai-post1861323.tpo", "Tiền Phong — Nhiều dự án đầu tư ngoài ngân sách ở Quảng Trị 'đắp chiếu' kéo dài", "F13-tienphong-dapchieu")
r1b = b.page("F13", QT, "Tiền Phong: đến hết 31/3/2026 tỉnh còn 151 dự án đầu tư ngoài ngân sách chậm tiến độ chưa xử lý dứt điểm; 249 dự án đã bị thu hồi chủ trương hoặc chấm dứt",
             "Đến hết ngày 31/3/2026, tỉnh Quảng Trị còn 151 dự án đầu tư ngoài ngân sách chậm tiến độ chưa được xử lý dứt điểm",
             value="151", unit="dự án", period="31/03/2026", confidence="high", status="VERIFIED", corr=r1)
n40 = b.page("F11", QT, "Việc giám sát theo Nghị quyết 40/NQ-HĐND ngày 17/7/2026; đã xử lý 18 dự án (15 chấm dứt hoạt động, 3 hoàn thành)",
             "Trong số 151 dự án thuộc diện giám sát theo Nghị quyết số 40/NQ-HĐND ngày 17/7/2026", period="07–11/2026", confidence="high")
n40b = b.page("F12", QT, "Thanh Tra: UBND tỉnh ban hành Kế hoạch 4262/KH-UBND cụ thể hóa Nghị quyết 40/NQ-HĐND về giám sát dự án ngoài ngân sách chậm tiến độ",
              "UBND tỉnh Quảng Trị vừa ban hành Kế hoạch số 4262/KH-UBND nhằm cụ thể hóa Nghị quyết số 40/NQ-HĐND", period="2026",
              confidence="high", status="VERIFIED", corr=n40)
r3 = b.page("F04", QT, "Nhà đầu tư lớn đã khảo sát: Hòa Phát, T&T, Gazprom International, Hanwha, KOGAS, Sumitomo Corporation, AirAsia",
            "Hòa Phát, T&T, Gazprom International, Hanwha, KOGAS, Sumitomo Corporation, AirAsia", period="05/2026", confidence="medium")

tri = triangulate([{"claim_id": h1, "value": 7.72, "unit": "tỷ USD", "period": "04/07/2026"},
                   {"claim_id": h2, "value": 7.719, "unit": "tỷ USD", "period": "04/07/2026"}])
b.analysis(QT, "Cơ cấu FDI lũy kế: khoảng 62% vốn (2,784/4,484 tỷ USD) nằm ở 16 dự án còn đang xây dựng — dòng vốn thực hiện phụ thuộc vào tiến độ vài dự án lớn",
           f"{c1};{c2}", conf="high")
b.analysis(QT, "FDI mới chảy chủ yếu vào KKT, KCN: vốn FDI tại KKT, KCN tăng từ khoảng 66.000 tỷ (12/2025, 18 dự án) lên 72.446 tỷ đồng (08/2026, 19 dự án); khu vực ngoài KKT, KCN chỉ khoảng 299 triệu USD trong hơn 5 năm",
           f"{k1};{k2};{c3}", conf="medium")
b.analysis(QT, f"Hội nghị 04/07/2026: con số 7,72 tỷ USD nhất quán giữa 2 nguồn (chênh {tri['spread']:.2%})".replace(".", ",")
           + " nhưng là cam kết, gồm cả 4 đề xuất mới ở bước nghiên cứu; phần FDI chỉ 5 dự án với 9.117 tỷ đồng — không nên cộng thẳng vào vốn FDI",
           f"{h1};{h2};{h3}", conf="high")
b.analysis(QT, "Rủi ro thực thi cao: 151 dự án chậm tiến độ chưa xử lý — nhà đầu tư mới cần đánh giá kỹ giải phóng mặt bằng và năng lực triển khai của tỉnh",
           f"{r1};{r1b};{r2};{n40}", conf="high")
b.analysis(QT, "So với v1: lũy kế 4,3–4,48 tỷ USD trước đây từ tóm tắt tìm kiếm nay được xác định là 4,484 tỷ USD (66 dự án, hết quý I/2026) từ bài dẫn báo cáo giám sát HĐND; các con số 4,3 và 4,39 tỷ USD nhiều khả năng là các thời điểm sớm hơn",
           f"{c1}", conf="medium")
b.finish()
