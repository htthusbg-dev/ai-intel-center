"""Sổ bằng chứng — Ca 7: Dòng vốn FDI vào Quảng Trị (30/11/2026)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from aiic.build import Builder  # noqa: E402
from aiic.market import triangulate  # noqa: E402

b = Builder(HERE)
QT = "Tỉnh Quảng Trị — FDI"
KCN_DIR = HERE.parent / "20261130-kcn-quang-tri" / "evidence" / "pages"
b.add_page("F04", "https://baodautu.vn/quang-tri-kien-quyet-xu-ly-cac-du-an-cham-tien-do-d606487.html", "Báo Đầu tư — Quảng Trị kiên quyết xử lý các dự án chậm tiến độ (28/05/2026)", "F04-baodautu-chamtiendo")

f1 = b.page("F04", QT, "Theo Sở Tài chính Quảng Trị: 15 dự án FDI được cấp GCN đăng ký đầu tư, tổng vốn đăng ký khoảng 298,918 triệu USD; thêm 16 trường hợp góp vốn, mua cổ phần khoảng 130,35 triệu USD",
            "toàn tỉnh có 15 dự án được cấp giấy chứng nhận đăng ký đầu tư với tổng vốn đăng ký khoảng 298,918 triệu USD", value="298.918",
            unit="triệu USD", period="01/2021–03/2026 (theo bài; kỳ suy từ đoạn liền trước)", confidence="medium",
            notes="Bài không ghi kỳ ngay trong câu; đoạn liền trước nêu giai đoạn 1/2021–3/2026.")
f2 = b.page("F04", QT, "Cùng giai đoạn, tỉnh chấp thuận 443 dự án trong nước ngoài KCN, KKT với tổng vốn khoảng 118.097 tỷ đồng",
            "chấp thuận đầu tư 443 dự án trong nước ngoài khu công nghiệp (KCN), khu kinh tế (KKT) với tổng vốn đăng ký khoảng 118.097 tỷ đồng",
            value="443", unit="dự án", period="01/2021–03/2026", confidence="medium")
f3 = b.page("F04", QT, "Toàn tỉnh còn 38 dự án chậm tiến độ chưa được giao đất (ngoài KCN, KKT), một số đã vào kế hoạch thanh tra năm 2026",
            "toàn tỉnh còn 38 dự án chậm tiến độ chưa được giao đất, cho thuê đất", value="38", unit="dự án", period="05/2026",
            confidence="medium")
f4 = b.page("F04", QT, "Nhà đầu tư lớn đã đến khảo sát: Hòa Phát, T&T, Gazprom International, Hanwha, KOGAS, Sumitomo Corporation, AirAsia",
            "Hòa Phát, T&T, Gazprom International, Hanwha, KOGAS, Sumitomo Corporation, AirAsia", period="05/2026", confidence="medium")
# Số liệu KKT/KCN dùng lại từ trang đã chụp ở Ca 6
b.pages["Q04"] = ("https://nhandan.vn/quang-tri-thu-hut-dau-tu-vao-khu-cong-nghiep-post928669.html", "Nhân Dân — Quảng Trị thu hút đầu tư vào khu công nghiệp (08/12/2025)", "Q04-nhandan-kcn")
import shutil  # noqa: E402
for ext in ("txt", "png", "html"):
    src = KCN_DIR / f"Q04-nhandan-kcn.{ext}"
    if src.exists():
        shutil.copy(src, b.ev / "pages" / src.name)
f5 = b.page("Q04", QT, "KKT, KCN của tỉnh có 18 dự án FDI với tổng mức đầu tư khoảng 66.000 tỷ đồng",
            "trong đó 18 dự án có vốn đầu tư trực tiếp nước ngoài (FDI) với tổng mức đầu tư khoảng 66.000 tỷ đồng", value="66000",
            unit="tỷ đồng", period="Đến 12/2025 (chỉ KKT, KCN)", confidence="medium")
SRC = "https://nhadautu.vn/hieu-qua-tu-nguon-von-fdi-tai-quang-tri-d91963.html"
s1 = b.search(QT, "Tóm tắt tìm kiếm: lũy kế khoảng 65 dự án FDI còn hiệu lực, vốn đăng ký hơn 4,3 tỷ USD (các bài khác: 64 dự án/4,39 tỷ; 66 dự án/4,484 tỷ USD)",
              SRC, "Nhiều bài (Nhà Đầu Tư, Diễn đàn Doanh nghiệp, VietnamPlus) — qua công cụ tìm kiếm", "B",
              "Tóm tắt WebSearch: Quảng Trị có 65 dự án FDI còn hiệu lực với tổng vốn đăng ký hơn 4,3 tỷ USD; 64 dự án FDI còn hiệu lực với tổng vốn đăng ký hơn 4,39 tỷ USD; 66 dự án FDI còn hiệu lực với tổng vốn đăng ký khoảng 4,484 tỷ USD.",
              value="4.3", unit="tỷ USD", period="Lũy kế (2026, kỳ không thống nhất)", confidence="low",
              notes="MÂU THUẪN giữa ba con số lũy kế; công cụ tìm kiếm không chỉ rõ bài nào nêu con số nào; trang nhadautu.vn chặn truy cập tự động.")
s2 = b.search(QT, "Tóm tắt tìm kiếm: năm 2025 tỉnh thu hút 6 dự án FDI mới khoảng 218,16 triệu USD (bài khác: 8 dự án, 230,675 triệu USD)",
              SRC, "Nhiều bài — qua công cụ tìm kiếm", "B",
              "Tóm tắt WebSearch: Năm 2025 đánh dấu bước ngoặt khi tỉnh này thu hút 6 dự án FDI với tổng vốn 218,16 triệu USD; 8 dự án mới có tổng vốn đăng ký lên đến 230,675 triệu USD.",
              value="218.16", unit="triệu USD", period="2025", confidence="low", notes="MÂU THUẪN 6 dự án/218,16 triệu USD so với 8 dự án/230,675 triệu USD.")
s3 = b.search(QT, "Tóm tắt tìm kiếm: mục tiêu 2026–2030 thu hút mới khoảng 500 triệu USD FDI và tối thiểu 200 triệu USD ODA",
              SRC, "Nhiều bài — qua công cụ tìm kiếm", "B",
              "Tóm tắt WebSearch: thu hút mới khoảng 500 triệu USD vốn FDI và tối thiểu 200 triệu USD vốn ODA trong giai đoạn 2026 - 2030",
              value="500", unit="triệu USD", period="Mục tiêu 2026–2030", confidence="low")
tri = triangulate([{"claim_id": s1, "value": 4.3, "unit": "tỷ USD", "period": "2026"},
                   {"claim_id": s1, "value": 4.39, "unit": "tỷ USD", "period": "2026"},
                   {"claim_id": s1, "value": 4.484, "unit": "tỷ USD", "period": "2026"}])
b.analysis(QT, f"Quy mô lũy kế FDI dao động 4,3–4,48 tỷ USD (chênh khoảng {tri['spread']:.0%}) giữa các bài — số chênh nhỏ nhưng cùng một nguồn tìm kiếm, kỳ không rõ; cần số liệu chính thức của Sở Tài chính/Cục Đầu tư nước ngoài".replace("0.", "0,"),
           f"{s1}", conf="low")
b.analysis(QT, "Dòng FDI mới vào Quảng Trị nhỏ so với quy mô lũy kế: khoảng 299 triệu USD cho 15 dự án trong hơn 5 năm (2021–3/2026); phần lớn vốn lũy kế nằm ở vài dự án năng lượng, KKT lớn",
           f"{f1};{f5};{s1}", conf="medium")
b.analysis(QT, "Rủi ro thực thi: 38 dự án chậm tiến độ chưa giao đất; tỉnh đang thanh tra, thu hồi — nhà đầu tư mới cần đánh giá kỹ tiến độ giải phóng mặt bằng",
           f"{f3}", conf="medium")
b.analysis(QT, "Cơ hội: KCN Quảng Trị (VSIP–Amata–Sumitomo) và công ty con mới của KBC tại tỉnh cho thấy nhà phát triển hạ tầng lớn đang vào Quảng Trị; tỉnh ưu tiên năng lượng và công nghiệp theo hành lang Đông–Tây",
           f"{f4};{f5}", conf="low")
b.finish()
