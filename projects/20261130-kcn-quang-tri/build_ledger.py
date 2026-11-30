"""Sổ bằng chứng — Ca 6: "Khu công nghiệp Quảng Trị của KBC" (30/11/2026)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from aiic.build import Builder  # noqa: E402

b = Builder(HERE)
QT, KBQ = "KCN Quảng Trị (QTIP)", "CTCP Đầu tư hạ tầng Kinh Bắc Quảng Trị (KBQ)"
b.add_page("Q01", "https://cafef.vn/kinh-bac-co-them-mot-cong-ty-con-gian-tiep-188261123120836272.chn", "CafeF — Kinh Bắc có thêm một công ty con gián tiếp", "Q01-cafef-kbq")
b.add_page("Q02", "https://invest.quangtri.gov.vn/vi/news/tin-tuc-dau-tu/khoi-cong-du-an-khu-cong-nghiep-quang-tri-148.html", "Cổng xúc tiến đầu tư tỉnh Quảng Trị — Khởi công Dự án KCN Quảng Trị", "Q02-invest-qtip")
b.add_page("Q03", "https://vnexpress.net/quang-tri-khoi-cong-khu-cong-nghiep-2-000-ty-dong-4689105.html", "VnExpress — Quảng Trị khởi công khu công nghiệp 2.000 tỷ đồng", "Q03-vnexpress-qtip")
b.add_page("Q04", "https://nhandan.vn/quang-tri-thu-hut-dau-tu-vao-khu-cong-nghiep-post928669.html", "Nhân Dân — Quảng Trị thu hút đầu tư vào khu công nghiệp (08/12/2025)", "Q04-nhandan-kcn")

k1 = b.page("Q01", KBQ, "KBC ban hành Nghị quyết HĐQT số 1911/2026/KBC/NQ-HĐQT góp vốn thành lập CTCP Đầu tư hạ tầng Kinh Bắc Quảng Trị (KBQ); KBC sở hữu gián tiếp 97,87%",
            "ban hành Nghị quyết HĐQT số 1911/2026/KBC/NQ-HĐQT thông qua việc góp vốn thành lập Công ty cổ phần Đầu tư hạ tầng Kinh Bắc Quảng Trị (KBQ)",
            period="11/2026", confidence="high", topic="kcn.developer")
q1 = b.page("Q02", QT, "KCN Quảng Trị (huyện Hải Lăng cũ) do Công ty TNHH Liên doanh Phát triển Quảng Trị (QTIP) thực hiện — liên doanh của VSIP, CTCP Đô thị Amata Biên Hòa (Thái Lan) và Tập đoàn Sumitomo (Nhật Bản)",
            "là liên doanh của Công ty Liên doanh TNHH Khu công nghiệp Việt Nam - Singapore, Công ty Cổ phần Đô thị Amata Biên Hòa của Thái Lan và Tập đoàn Sumitomo Nhật Bản",
            tier="A", status="VERIFIED", period="2023", confidence="high", topic="kcn.name;kcn.developer")
q2 = b.page("Q02", QT, "Quy mô sử dụng đất hơn 481 ha, tổng vốn đầu tư 2.074 tỷ đồng; khởi công sáng 15/12/2023",
            "có quy mô sử dụng đất hơn 481 ha, với tổng vốn đầu tư 2.074", tier="A", status="VERIFIED", value="2074", unit="tỷ đồng",
            period="Khởi công 15/12/2023", confidence="high", topic="kcn.area;kcn.capital;kcn.timeline")
q3 = b.page("Q03", QT, "VnExpress: KCN Quảng Trị tại Hải Lăng rộng 481 ha, đầu tư hơn 2.000 tỷ đồng, khởi công",
            "Khu công nghiệp Quảng Trị tại huyện Hải Lăng với diện tích 481 hecta, tổng kinh phí đầu tư hơn 2.000 tỷ đồng được khởi công hôm nay.",
            value="481", unit="ha", period="12/2023", confidence="high", status="VERIFIED", corr=q2, topic="kcn.area;kcn.timeline")
q4 = b.page("Q04", QT, "Đến 12/2025, KCN Quảng Trị thu hút 4 nhà đầu tư với tổng vốn đăng ký 51 triệu USD; có nhà máy xử lý nước thải 4.000 m³/ngày đêm",
            "Hiện, khu công nghiệp thu hút 4 nhà đầu tư với tổng vốn đăng ký 51 triệu USD.", value="51", unit="triệu USD",
            period="08/12/2025", confidence="medium", topic="kcn.tenants;kcn.occupancy")
q5 = b.page("Q04", QT, "Nhân Dân: chủ đầu tư là liên doanh VSIP, Amata Biên Hòa và Sumitomo Corporation",
            "Dự án do liên doanh 3 nhà đầu tư là Công ty liên doanh trách nhiệm hữu hạn Khu công nghiệp Việt Nam-Singapore (VSIP)",
            period="2025", confidence="high", status="VERIFIED", corr=q1, topic="kcn.developer")
q6 = b.page("Q04", "KKT & KCN tỉnh Quảng Trị", "Các KKT, KCN của tỉnh thu hút 394 dự án, tổng vốn đăng ký 241.000 tỷ đồng; trong đó 18 dự án FDI khoảng 66.000 tỷ đồng",
            "394 dự án với tổng mức đầu tư đăng ký 241.000 tỷ đồng, trong đó 18 dự án có vốn đầu tư trực tiếp nước ngoài (FDI) với tổng mức đầu tư khoảng 66.000 tỷ đồng.",
            value="394", unit="dự án", period="Đến 12/2025", confidence="medium")

b.analysis(QT, "Tiền đề của yêu cầu chưa đúng: KCN Quảng Trị (QTIP, 481 ha) không phải dự án của KBC mà của liên doanh VSIP – Amata – Sumitomo",
           f"{q1};{q5};{q2}", conf="high")
b.analysis(KBQ, "KBC mới lập công ty con KBQ tại Quảng Trị (11/2026); chưa tìm thấy dự án KCN cụ thể nào được giao cho KBQ — nhiều khả năng là pháp nhân chuẩn bị cho dự án sắp đề xuất; cần theo dõi quyết định chủ trương đầu tư của tỉnh",
           f"{k1}", conf="medium", topic="kcn.timeline")
b.analysis(QT, "Lấp đầy còn thấp: sau khoảng 2 năm khởi công mới có 4 nhà đầu tư thuê với 51 triệu USD — giai đoạn đầu của một KCN 481 ha ở miền Trung",
           f"{q4};{q2}", conf="medium", topic="kcn.occupancy")
b.finish()
