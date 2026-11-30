"""Sổ bằng chứng — Ca 4: Ngành bán dẫn (toàn cầu và Việt Nam), 30/11/2026."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from aiic.build import Builder  # noqa: E402
from aiic.market import triangulate  # noqa: E402

b = Builder(HERE)
G, VN, BN = "Bán dẫn toàn cầu", "Bán dẫn Việt Nam", "Bán dẫn Bắc Ninh"
b.add_page("B01", "https://www.semiconductors.org/global-annual-semiconductor-sales-increase-25-6-to-791-7-billion-in-2025/", "SIA — Global Annual Semiconductor Sales Increase 25.6% to $791.7 Billion in 2025 (06/02/2026)", "B01-sia-2025")
b.add_page("B02", "https://nhandan.vn/post-832501.html", "Nhân Dân — Đến 2050, quy mô doanh thu công nghiệp bán dẫn tại Việt Nam đạt trên 100 tỷ USD/năm", "B02-nhandan-1018")
b.add_page("B03", "https://vneconomy.vn/viet-nam-dat-muc-tieu-hinh-thanh-300-doanh-nghiep-thiet-ke-3-nha-may-che-tao-chip-20-nha-may-dong-goi-ban-dan", "VnEconomy — Việt Nam đặt mục tiêu 300 doanh nghiệp thiết kế, 3 nhà máy chip, 20 nhà máy đóng gói", "B03-vneconomy-muctieu")
b.add_page("B04", "https://vneconomy.vn/bac-ninh-tung-buoc-hinh-thanh-he-sinh-thai-cong-nghiep-ban-dan.htm", "VnEconomy — Bắc Ninh từng bước hình thành hệ sinh thái công nghiệp bán dẫn", "B04-vneconomy-bacninh")
b.add_page("B05", "https://theleader.vn/duong-den-100-ty-usd-cua-nganh-ban-dan-viet-nam-d37125.html", "The Leader — Đường đến 100 tỷ USD của ngành bán dẫn Việt Nam", "B05-theleader-100ty")
SIA_TXT = HERE / "evidence/docs/SIA_2026_State.txt"
SIA_URL = "https://www.semiconductors.org/wp-content/uploads/2026/07/SIA_2026_State-of-the-Semiconductor-Industry.pdf"

g1 = b.page("B01", G, "Doanh số bán dẫn toàn cầu năm 2025: 791,7 tỷ USD, tăng 25,6% so với 630,5 tỷ USD năm 2024 (SIA, 06/02/2026)",
            "global semiconductor sales hit $791.7 billion in 2025, an increase of 25.6% compared to the 2024 total of $630.5 billion",
            tier="A", status="VERIFIED", value="791.7", unit="tỷ USD", period="2025 (công bố 02/2026)", language="en", confidence="high",
            notes="Hiệp hội ngành (SIA) công bố số liệu WSTS — xếp hạng A cho số liệu ngành.")
g2 = b.doc(SIA_TXT, SIA_URL, "SIA — 2026 State of the U.S. Semiconductor Industry (07/2026)", G,
           "Báo cáo SIA 07/2026: doanh số toàn cầu 2025 đạt 795,6 tỷ USD (số điều chỉnh)", "$795.6 billion in 2025", tier="A",
           value="795.6", unit="tỷ USD", period="2025 (điều chỉnh 07/2026)", language="en", confidence="high")
g3 = b.page("B01", G, "SIA dự báo doanh số toàn cầu năm 2026 khoảng 1.000 tỷ USD",
            "global sales in 2026 are projected to reach roughly $1 trillion", tier="A", status="VERIFIED", value="1000", unit="tỷ USD",
            period="Dự báo 2026", language="en", confidence="medium")
v1 = b.page("B02", VN, "Quyết định 1018/QĐ-TTg ngày 21/9/2024 ban hành Chiến lược phát triển công nghiệp bán dẫn Việt Nam đến 2030, tầm nhìn 2050",
            "Quyết định số 1018/QĐ-TTg ngày 21/9/2024 ban hành Chiến lược phát triển công nghiệp bán dẫn Việt Nam đến năm 2030", period="2024",
            confidence="high")
v1b = b.page("B05", VN, "The Leader: Thủ tướng ký Quyết định 1018/QĐ-TTg ngày 21/9/2024", "Quyết định số 1018/QĐ-TTg ngày 21/9/2024",
             period="2024", confidence="high", status="VERIFIED", corr=v1)
v2 = b.page("B02", VN, "Mục tiêu giai đoạn 1 (2024–2030): doanh thu công nghiệp bán dẫn tại Việt Nam trên 25 tỷ USD/năm, giá trị gia tăng 10–15%",
            "Quy mô doanh thu công nghiệp bán dẫn tại Việt Nam đạt trên 25 tỷ USD/năm, giá trị gia tăng tại Việt Nam đạt từ 10 - 15%",
            value="25", unit="tỷ USD/năm", period="Mục tiêu 2030", confidence="high")
v2b = b.page("B03", VN, "VnEconomy: mục tiêu doanh thu bán dẫn 2024–2030 trên 25 tỷ USD/năm; 50 tỷ USD giai đoạn 2030–2040",
             "giai đoạn 2024-2030 đạt trên 25 tỷ USD/năm. Quy mô này sẽ tăng lên 50 tỷ USD trong giai đoạn 2030-2040", value="25",
             unit="tỷ USD/năm", period="Mục tiêu 2030", confidence="high", status="VERIFIED", corr=v2)
v3 = b.page("B02", VN, "Giai đoạn 1: thu hút FDI có chọn lọc, hình thành ít nhất 100 doanh nghiệp thiết kế, 1 nhà máy chế tạo chip quy mô nhỏ và 10 nhà máy đóng gói, kiểm thử",
            "hình thành ít nhất 100 doanh nghiệp thiết kế, 1 nhà máy chế tạo chip bán dẫn quy mô nhỏ và 10 nhà máy đóng gói", value="100",
            unit="doanh nghiệp thiết kế", period="Mục tiêu 2030", confidence="high")
v4 = b.page("B05", VN, "Nhân lực giai đoạn 1: trên 50.000 kỹ sư, cử nhân", "Quy mô nhân lực ngành công nghiệp bán dẫn Việt Nam dự kiến đạt trên 50.000 kỹ sư",
            value="50000", unit="kỹ sư, cử nhân", period="Mục tiêu 2030", confidence="high")
v5 = b.page("B02", VN, "Tầm nhìn 2050: doanh thu công nghiệp bán dẫn trên 100 tỷ USD/năm, giá trị gia tăng 20–25%",
            "mục tiêu đến năm 2050, quy mô doanh thu công nghiệp bán dẫn trong nước đạt trên 100 tỷ USD/năm", value="100",
            unit="tỷ USD/năm", period="Mục tiêu 2050", confidence="high")
v6 = b.page("B03", VN, "Giai đoạn 2040–2050: ít nhất 300 doanh nghiệp thiết kế, 3 nhà máy chế tạo chip, 20 nhà máy đóng gói, kiểm thử",
            "sẽ hình thành ít nhất 300 doanh nghiệp thiết kế, 3 nhà máy chế tạo chip bán dẫn, 20 nhà máy đóng gói", value="300",
            unit="doanh nghiệp thiết kế", period="Mục tiêu 2050", confidence="high")
n1 = b.page("B04", BN, "Amkor (Mỹ – Hàn) đầu tư nhà máy sản xuất, lắp ráp, kiểm thử bán dẫn tại KCN Yên Phong II-C (Bắc Ninh) từ cuối 2023, tổng vốn đến 2035 là 1,6 tỷ USD",
            "có quy mô với tổng vốn đầu tư đến năm 2035 là 1,6 tỷ USD", value="1.6", unit="tỷ USD", period="Đến 2035", confidence="medium")
n2 = b.page("B04", BN, "Micro Commercial Components (KCN Yên Phong I) vốn 90 triệu USD, chạy thử từ quý I/2025; Victory Giant Technology đặt nhà máy tại VSIP Bắc Ninh",
            "với tổng vốn đầu tư 90 triệu USD, hiện đã đi vào hoạt động thử nghiệm từ quý I/2025", value="90", unit="triệu USD", period="2025",
            confidence="medium")

tri = triangulate([{"claim_id": g1, "value": 791.7, "unit": "tỷ USD", "period": "2025"},
                   {"claim_id": g2, "value": 795.6, "unit": "tỷ USD", "period": "2025"}])
b.analysis(G, f"Hai số liệu doanh số 2025 của cùng SIA chênh {tri['spread']:.1%}".replace(".", ",") + " (791,7 công bố 02/2026; 795,6 trong báo cáo 07/2026) — là điều chỉnh số liệu, không phải mâu thuẫn nguồn; dùng 795,6 tỷ USD làm số mới nhất",
           f"{g1};{g2}", conf="high")
b.analysis(VN, "Quy mô mục tiêu của Việt Nam (trên 25 tỷ USD/năm vào 2030) tương đương khoảng 3% doanh số bán dẫn toàn cầu 2025 — tham vọng lớn so với năng lực hiện tại, chủ yếu dựa vào FDI ở khâu đóng gói, kiểm thử (OSAT)",
           f"{v2};{g2};{v3}", conf="medium")
b.analysis(VN, "Khâu Việt Nam có lợi thế gần nhất là đóng gói, kiểm thử (OSAT) và thiết kế; chế tạo chip (fab) chỉ đặt mục tiêu 1 nhà máy quy mô nhỏ đến 2030",
           f"{v3};{v6};{n1}", conf="medium")
b.analysis(VN, "Nút thắt nhân lực: mục tiêu 50.000 kỹ sư, cử nhân vào 2030 là điều kiện tiên quyết để thu hút thêm FDI bán dẫn",
           f"{v4}", conf="medium")
b.analysis(BN, "Bắc Ninh đã hình thành cụm bán dẫn quanh Amkor (1,6 tỷ USD) và hệ sinh thái điện tử Samsung — đối thủ trực tiếp khi các tỉnh miền Trung (như Quảng Trị) muốn thu hút bán dẫn",
           f"{n1};{n2}", conf="low")
b.finish()
