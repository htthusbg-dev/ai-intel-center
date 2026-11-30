"""Sổ bằng chứng ca thử Chery × Geleximco — phiên bản 2 (30/11/2026).

Phiên bản 1 (29/11): chỉ có tóm tắt WebSearch → 0 claim VERIFIED.
Phiên bản 2: sau khi chủ dự án mở mạng, đã chụp 15 trang báo + tải thông báo kết quả năm 2025 của
Chery trên HKEXnews (hạng A). Mọi trích dẫn được kiểm tra nguyên văn trong văn bản đã lưu.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from aiic.ledger import add_claim, write_ledger  # noqa: E402
from aiic.evidence import save_text_evidence, verify_quote  # noqa: E402
from aiic.finance import compute  # noqa: E402

LG, EV = HERE / "ledger.csv", HERE / "evidence"
PG, DOC = EV / "pages", EV / "docs"
shutil.rmtree(EV / "quotes", ignore_errors=True)
shutil.rmtree(EV / "search", ignore_errors=True)
for old in EV.glob("C-*.json"):
    old.unlink()
write_ledger(LG, [])
n = 0

PAGES = {
    "P01": ("https://www.vietnam.vn/khanh-thanh-nha-may-san-xuat-o-to-tai-hung-yen-voi-tong-von-dau-tu-319-trieu-usd", "Vietnam.vn — Khánh thành nhà máy sản xuất ô tô tại Hưng Yên với tổng vốn đầu tư 319 triệu USD", "P01-vietnamvn-khanhthanh"),
    "P02": ("https://autopro.com.vn/nha-may-omoda-jaecoo-319-trieu-usd-tai-hung-yen-chinh-thuc-hoat-dong-jaecoo-j5-va-icaur-v27-duoc-lap-rap-dau-tien-quy-mo-120000-xe-nam-177261129141923461.chn", "Autopro — Nhà máy Omoda & Jaecoo 319 triệu USD tại Hưng Yên chính thức hoạt động", "P02-autopro-khanhthanh"),
    "P03": ("https://nhandan.vn/hung-yen-khoi-cong-nha-may-san-xuat-o-to-gel-oj-von-dau-tu-319-trieu-usd-post919289.html", "Nhân Dân — Hưng Yên khởi công Nhà máy sản xuất ô-tô GEL-O&J vốn đầu tư 319 triệu USD", "P03-nhandan-khoicong"),
    "P04": ("https://theinvestor.vn/vietnamese-conglomerate-geleximco-chinas-chery-auto-sign-800-mln-auto-factory-deal-d7274.html", "The Investor — Geleximco, Chery Auto sign $800 mln auto factory deal", "P04-theinvestor-800m"),
    "P05": ("https://baodautu.vn/lien-doanh-geleximco-va-omodajaecoo-dau-tu-nha-may-san-xuat-o-to-tri-gia-hon-800-trieu-usd-d212316.html", "Báo Đầu tư — Liên doanh Geleximco và Omoda&Jaecoo đầu tư nhà máy ô tô trị giá hơn 800 triệu USD", "P05-baodautu-800m-2024"),
    "P06": ("https://www.vietnam.vn/nha-may-san-xuat-o-to-cong-suat-120-nghin-xe-nam-tai-hung-yen", "Vietnam.vn — Nhà máy sản xuất ô tô công suất 120 nghìn xe/năm tại Hưng Yên", "P06-vietnamvn-120k"),
    "P07": ("https://www.vietnam.vn/khanh-thanh-nha-may-oto-khoi-cong-nha-may-chip-ban-dan-va-robot-tai-hung-yen", "Vietnam.vn — Khánh thành nhà máy ôtô, khởi công nhà máy chip bán dẫn và robot tại Hưng Yên", "P07-vietnamvn-chip-robot"),
    "P08": ("https://theleader.vn/geleximco-lien-doanh-voi-omoda-jaecoo-dau-tu-nha-may-o-to-tai-viet-nam-d5100.html", "The Leader — Geleximco liên doanh với Omoda & Jaecoo đầu tư nhà máy ô tô", "P08-theleader-hdld"),
    "P09": ("https://vcci.com.vn/tin-tuc/trao-giay-chung-nhan-dang-ky-dau-tu-cho-lien-doanh-geleximco-chery", "VCCI — Trao giấy chứng nhận đăng ký đầu tư cho liên doanh Geleximco - Chery", "P09-vcci-gcn"),
    "P10": ("https://baodautu.vn/cong-ty-co-phan-o-to-gel-oj-nhan-giay-chung-nhan-dau-tu-tai-thai-binh-d277499.html", "Báo Đầu tư — Công ty cổ phần ô tô GEL-O&J nhận Giấy chứng nhận đầu tư tại Thái Bình", "P10-baodautu-gelo-j"),
    "P11": ("https://www.thestandard.com.hk/finance/article/312522/Chery-Auto-Listed-on-HKEX-Backed-by-Cornerstone-Investors-Dual-Drivers-of-New-Energy-and-Globalization-Accelerate-Growth", "The Standard (HK) — Chery Auto Listed on HKEX", "P11-thestandard-listing"),
    "P13": ("https://www.thestandard.com.hk/finance/article/312466/Chinas-Chery-Automobile-shares-surge-in-Hong-Kong-after-US12-billion-IPO", "The Standard (HK) — Chery Automobile shares surge after US$1.2 billion IPO", "P13-thestandard-ipo"),
    "P14": ("https://viettimes.vn/tap-doan-geleximco-cua-dai-gia-vu-van-tien-kinh-doanh-the-nao-post176003.html", "VietTimes — Tập đoàn Geleximco của đại gia Vũ Văn Tiền kinh doanh thế nào", "P14-viettimes-geleximco"),
    "P17": ("https://english.vov.vn/en/economy/work-begins-on-us319-million-auto-factory-by-geleximco-and-chinese-partners-in-thai-binh-post1198811.vov", "VOV — Work begins on US$319 million auto factory by Geleximco and Chinese partners in Thai Binh", "P17-vov-khoicong"),
    "P18": ("https://cafeland.vn/su-kien/khu-cong-nghiep-gan-2000-ty-dong-tai-thai-binh-sap-khoi-cong-138107.html", "Cafeland — Khu công nghiệp gần 2.000 tỷ đồng tại Thái Bình sắp khởi công", "P18-cafeland-kcn"),
    "P20": ("https://www.acnnewswire.com/press-release/English/102743/Chery-Auto-Listed-on-HKEX:-Bac", "ACN Newswire — Chery Auto Listed on HKEX (thông cáo báo chí)", "P20-acn-chery"),
    "P15": ("https://viettimes.vn/geleximco-bao-lai-66-ti-dong-nam-2022-tong-tai-san-dat-gan-28000-ti-dong-post168473.html", "VietTimes — Geleximco báo lãi 66 tỉ đồng năm 2022", "P15-viettimes-2022"),
}
HKEX_URL = "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0318/2026031800323.pdf"
HKEX_TITLE = "HKEXnews — Chery Automobile Co., Ltd. (9973) Annual Results Announcement for the year ended 31 December 2025 (18/03/2026)"
HKEX_TXT = DOC / "HKEX-9973-2025-annual-results.txt"


def _base(**kw):
    global n
    n += 1
    return add_claim(LG, **kw).claim_id


def page(page_id, entity, statement, quote, tier="B", status="UNVERIFIED", corr="", **kw):
    url, title, stem = PAGES[page_id]
    txt = PG / f"{stem}.txt"
    if not verify_quote(txt, quote):
        raise SystemExit(f"Trích dẫn KHÔNG có trong trang {page_id}: {quote[:80]}")
    q = save_text_evidence(EV / "quotes", f"{page_id}-{n+1:04d}", url, quote, tool="playwright-capture", title=title)
    return _base(entity=entity, statement=statement, source_url=url, source_title=title, source_tier=tier,
                 evidence_path=f"evidence/pages/{stem}.png; {q.relative_to(HERE)}", collected_via="capture",
                 status=status, corroborated_by=corr, language=kw.pop("language", "vi"), **kw)


def hkex(entity, statement, quote, **kw):
    if not verify_quote(HKEX_TXT, quote):
        raise SystemExit(f"Trích dẫn KHÔNG có trong PDF HKEX: {quote}")
    q = save_text_evidence(EV / "quotes", f"HKEX-{n+1:04d}", HKEX_URL, quote, tool="pdf-download", title=HKEX_TITLE)
    return _base(entity=entity, statement=statement, source_url=HKEX_URL, source_title=HKEX_TITLE, source_tier="A",
                 evidence_path=f"evidence/docs/HKEX-9973-2025-annual-results.pdf; {q.relative_to(HERE)}",
                 collected_via="document", status="VERIFIED", language="en", confidence="high", **kw)


def search(entity, statement, url, title, tier, summary, **kw):
    q = save_text_evidence(EV / "search", f"S-{n+1:04d}", url, summary, tool="websearch", title=title)
    return _base(entity=entity, statement=statement, source_url=url, source_title=title, source_tier=tier,
                 evidence_path=str(q.relative_to(HERE)), collected_via="websearch", status="UNVERIFIED", **kw)


def analysis(entity, statement, based_on, conf="medium", notes=""):
    return _base(entity=entity, statement=statement, status="ANALYSIS", based_on=based_on, confidence=conf, notes=notes)


NM, JV, CH, GX, KCN = ("Nhà máy GEL-O&J", "Liên doanh Geleximco–Chery", "Chery Automobile (奇瑞汽车)",
                       "Tập đoàn Geleximco", "KCN Hưng Phú")

# ===== Nhà máy: khánh thành, vốn, công suất =====
f1 = page("P01", NM, "Ngày 29/11/2026 Omoda & Jaecoo Việt Nam khánh thành nhà máy sản xuất ô tô tại KCN Hưng Phú, tỉnh Hưng Yên",
          "Ngày 29/11/2026, Omoda & Jaecoo Việt Nam đã khánh thành nhà máy sản xuất ô tô tại Khu công nghiệp Hưng Phú, tỉnh Hưng Yên",
          value="29/11/2026", period="2026", confidence="high")
f2 = page("P02", NM, "Autopro xác nhận lễ khánh thành ngày 29/11/2026 tại KCN Hưng Phú, Hưng Yên",
          "Ngày 29/11/2026, Omoda & Jaecoo Việt Nam khánh thành nhà máy sản xuất ô tô tại Khu công nghiệp Hưng Phú, tỉnh Hưng Yên.",
          value="29/11/2026", period="2026", confidence="high", status="VERIFIED", corr=f1)
f3 = page("P01", NM, "Giai đoạn 1 và 2 (2025–2029): tổng vốn đầu tư 319 triệu USD, công suất thiết kế 120.000 xe/năm",
          "Trong giai đoạn 1 và 2 (2025-2029), tổng vốn đầu tư đạt 319 triệu USD, với công suất thiết kế 120.000 xe/năm.",
          value="319", unit="triệu USD", period="GĐ1+GĐ2 (2025–2029)", confidence="high")
f4 = page("P03", NM, "Báo Nhân Dân (lễ khởi công): vốn 319 triệu USD triển khai 2 giai đoạn (2025–2026 và 2027–2029)",
          "319 triệu USD sẽ được triển khai trong 2 giai đoạn (2025-2026 và 2027-2029)",
          value="319", unit="triệu USD", period="GĐ1+GĐ2 (2025–2029)", confidence="high", status="VERIFIED", corr=f3)
f5 = page("P10", JV, "Dự án của Công ty cổ phần ô tô GEL-O&J: tổng vốn 319 triệu USD, đất dự kiến trên 381.000 m², công suất khoảng 120.000 xe/năm",
          "có tổng vốn đầu tư 319 triệu USD, quy mô diện tích đất dự kiến sử dụng trên 381.000 m2; công suất sản xuất, lắp ráp khoảng 120.000 xe ô tô/năm.",
          value="319", unit="triệu USD", period="Theo GCN đăng ký đầu tư", confidence="high", status="VERIFIED", corr=f4)
f6 = page("P02", NM, "Công suất thiết kế 120.000 xe/năm trong giai đoạn đầu; nhà máy rộng hơn 380.000 m²",
          "Trong giai đoạn 1 và 2 (2025–2029), tổng vốn đầu tư là 319 triệu USD, công suất thiết kế đạt 120.000 xe/năm.",
          value="120000", unit="xe/năm", period="GĐ1+GĐ2", confidence="high", status="VERIFIED", corr=f3)
f7 = page("P03", NM, "Báo Nhân Dân ghi diện tích đất sử dụng 38 ha",
          "tổ chức Lễ khởi công Nhà máy sản xuất ô-tô GEL-O&J trên diện tích đất sử dụng 38ha.",
          value="38", unit="ha", period="2025", confidence="high",
          notes="Lệch nhỏ với 381.000 m² (≈38,1 ha) ở C-0005: khác biệt do làm tròn, không trọng yếu. Tóm tắt WebSearch trước đó gán '38,1ha' cho Nhân Dân — sai so với trang gốc.")
f8 = page("P01", NM, "Giai đoạn 3 (sau 2029): tổng vốn đầu tư dự kiến 875 triệu USD, công suất 200.000 xe/năm",
          "875 triệu USD, với kỳ vọng nâng công suất thiết kế lên 200.000 xe/năm",
          value="875", unit="triệu USD", period="Tổng dự kiến sau GĐ3 (sau 2029)", confidence="medium",
          notes="Hai bài cùng một cơ quan (vietnam.vn: trang P01 và P06) → chưa coi là 2 nguồn độc lập.")
f9 = page("P02", NM, "Autopro: nhà máy dự kiến nâng công suất lên 200.000 xe/năm",
          "Nhà máy dự kiến nâng công suất lên 200.000 xe/năm",
          value="200000", unit="xe/năm", period="Mục tiêu sau 2029", confidence="high", status="VERIFIED", corr=f8)
f10 = page("P03", NM, "Lễ khởi công nhà máy tổ chức ngày 30/10/2025 (bài đăng Thứ Năm 30/10/2025)",
           "Thứ Năm, ngày 30/10/2025",
           value="30/10/2025", period="2025", confidence="high", status="VERIFIED", corr=f1,
           notes="Vietnam.vn (C-0001) ghi 'lễ động thổ tháng 10/2025' — khớp tháng.")
f11 = page("P02", NM, "Hai mẫu xe đầu tiên lắp ráp: Jaecoo J5 và iCAUR V27",
           "Jaecoo J5 và iCAUR V27 là hai mẫu xe đầu tiên được lựa chọn lắp ráp tại đây.", period="2026", confidence="high")
f12 = page("P07", NM, "Cùng sự kiện: khánh thành Trung tâm R&D, khánh thành giai đoạn 1 KCN Hưng Phú, khởi công 2 nhà máy chip bán dẫn và robot; Phó Thủ tướng Thường trực Phạm Gia Túc dự",
           "Trung tâm Nghiên cứu và Phát triển (R&D), khánh thành giai đoạn 1 Khu công nghiệp Hưng Phú và khởi công Dự án thành phần giai đoạn 1 hai nhà máy sản xuất chip bán dẫn và robot.",
           period="2026", confidence="medium", notes="Ảnh bài viết ghi nguồn TTXVN.")
f13 = page("P06", JV, "Liên doanh Omoda & Jaecoo Việt Nam do ông Vũ Văn Tiền làm Chủ tịch",
           "Nhà máy của Liên doanh Omoda & Jaecoo Việt Nam do ông Vũ Văn Tiền làm Chủ tịch", period="2026", confidence="medium")

# ===== Kế hoạch ban đầu 2024 =====
f14 = page("P05", JV, "04/04/2024 ký hợp đồng liên doanh; kế hoạch 3 giai đoạn, tổng vốn ước tính hơn 800 triệu USD, công suất 200.000 xe/năm, GĐ1 hoàn thành quý I/2026",
           "Việc xây dựng nhà máy sẽ được thực hiện theo ba giai đoạn, tổng vốn đầu tư ước tính hơn 800 triệu USD. Giai đoạn đầu tiên dự kiến sẽ hoàn thành vào quý I/2026.",
           value="800", unit="triệu USD", period="Kế hoạch 04/2024 (3 giai đoạn)", confidence="high")
f15 = page("P08", JV, "The Leader: ký hợp đồng liên doanh ngày 4/4; tổng vốn ước tính hơn 800 triệu USD cho 3 giai đoạn",
           "tổng vốn đầu tư ước tính hơn 800 triệu USD. Giai đoạn đầu tiên dự kiến sẽ hoàn thành vào quý I/2026.",
           value="800", unit="triệu USD", period="Kế hoạch 04/2024 (3 giai đoạn)", confidence="high", status="VERIFIED", corr=f14,
           notes="Nội dung gần trùng nguyên văn với Báo Đầu tư → có thể cùng thông cáo báo chí; độc lập ở mức trung bình.")
f16 = page("P04", JV, "The Investor: Omoda & Jaecoo Automobile — công ty con của Chery (doanh nghiệp nhà nước TQ) — ký thỏa thuận lập nhà máy 800 triệu USD tại Thái Bình",
           "a subsidiary of Chinese state-owned automaker Chery Automobile, signed an agreement Thursday to establish an $800-million automobile plant in Thai Binh province.",
           value="800", unit="triệu USD", period="Kế hoạch 04/2024", language="en", confidence="high", status="VERIFIED", corr=f14)
f17 = page("P15", JV, "VietTimes: kế hoạch 2 giai đoạn, tổng 800 triệu USD, giai đoạn 1 là 300 triệu USD",
           "tổng mức đầu tư giai đoạn 1 là 300 triệu USD", value="300", unit="triệu USD", period="Kế hoạch GĐ1 (2024)",
           confidence="medium", notes="MÂU THUẪN với C-0018 (MarkLines: GĐ1 220 triệu USD) và với C-0014 (3 giai đoạn).")
f18 = search(NM, "MarkLines: theo thỏa thuận 04/2024, GĐ1 đầu tư 220 triệu USD, 50.000 xe/năm, hoàn thành quý I/2026",
             "https://www.marklines.com/cn/news/335167", "MarkLines (bản tiếng Trung)", "B",
             "Tóm tắt WebSearch: 2024年4月的协议中，工厂原定一期投资2.2亿美元，预计2026年第一季度完工，年产能5万辆。",
             value="220", unit="triệu USD", period="Kế hoạch GĐ1 (2024)", language="zh-Hans", confidence="low",
             notes="MÂU THUẪN với C-0017 (300 triệu USD). Đã mở marklines.com nhưng nội dung bài cần đăng nhập trả phí → không đọc được, không tự đăng ký.")
f19 = page("P09", JV, "VCCI: Chủ tịch UBND tỉnh Thái Bình Nguyễn Khắc Thận trao GCN đăng ký đầu tư; dự kiến tổng mức đầu tư 800 triệu USD, công suất tới 50.000 xe/năm khi hoàn thiện năm 2026",
           "Nhà máy sản xuất tại khu công nghiệp Hưng Phú dự kiến có tổng mức đầu tư 800 triệu USD, với công suất lên tới 50.000 xe/năm khi hoàn thiện vào năm 2026.",
           value="50000", unit="xe/năm", period="Kế hoạch 2024", confidence="medium")
f20 = page("P10", JV, "Pháp nhân dự án: Công ty cổ phần ô tô GEL-O&J, được cấp GCN đăng ký đầu tư lần đầu (cơ quan cấp: Ban Quản lý khu kinh tế và các KCN tỉnh Thái Bình)",
           "Công ty cổ phần ô tô GEL-O&J vừa được cấp Giấy chứng nhận đăng ký đầu tư lần đầu", period="2024", confidence="medium",
           notes="Số GCN, ngày cấp, vốn điều lệ, tỷ lệ góp vốn: Không tìm thấy dữ liệu. Cần tra dangkykinhdoanh.gov.vn (hạng A; tra cứu có biểu mẫu/captcha).")

# ===== KCN & địa giới =====
f21 = page("P03", KCN, "KCN Hưng Phú do Công ty Cổ phần khu công nghiệp Geleximco Hưng Phú làm chủ đầu tư, tổng diện tích khoảng 200 ha, khởi công tháng 5/2025",
           "do Công ty Cổ phần khu công nghiệp Geleximco Hưng Phú làm chủ đầu tư có tổng diện tích khoảng 200ha đã được khởi công vào tháng 5 vừa qua",
           value="200", unit="ha", period="2025", confidence="medium")
f22 = page("P18", KCN, "KCN Hưng Phú được Thủ tướng chấp thuận chủ trương đầu tư từ 09/2024, tổng vốn 1.939,64 tỷ đồng (vốn góp nhà đầu tư 300 tỷ đồng); chủ đầu tư: CTCP KCN Geleximco Hưng Phú (thuộc Tập đoàn Geleximco)",
           "Khu Công nghiệp Hưng Phú được Thủ tướng Chính phủ chấp thuận chủ trương đầu tư từ tháng 9/2024, với tổng vốn đầu tư 1.939,64 tỷ đồng",
           value="1939.64", unit="tỷ đồng", period="Chủ trương đầu tư 09/2024", confidence="high", status="VERIFIED", corr=f21,
           notes="Cùng bài: 'Dự án được triển khai bởi Công ty cổ phần Khu công nghiệp Geleximco Hưng Phú (thuộc Tập đoàn Geleximco)'.")
f22b = page("P18", NM, "Cafeland (bài trước sự kiện): cùng ngày 12/5/2025, nhà máy GEL-O&J vốn 319 triệu USD cũng sẽ được khởi công cùng KCN Hưng Phú",
            "Cùng ngày, Nhà máy sản xuất ô tô GEL-O&J tại khu công nghiệp Hưng Phú, với tổng vốn đầu tư 319 triệu USD",
            value="12/05/2025", period="2025", confidence="medium")
f23 = page("P17", NM, "VOV: ngày 12/5/2025 liên danh Geleximco và đối tác Trung Quốc động thổ nhà máy GEL-O&J tại KCN Hưng Phú, huyện Tiền Hải, tỉnh Thái Bình",
           "on May 12 broke ground on the GEL-O&J auto manufacturing plant at Hung Phu Industrial Park in Tien Hai District, Thai Binh province.",
           value="12/05/2025", period="2025", language="en", confidence="high", status="VERIFIED", corr=f22b,
           notes="Không mâu thuẫn với C-0010: nhà máy có 2 lễ khởi công/động thổ được báo chí ghi nhận (12/5/2025 khi còn thuộc Thái Bình; 30/10/2025 tại Hưng Yên).")
f24 = search(KCN, "Tỉnh Thái Bình hợp nhất vào Hưng Yên từ 07/2025; KCN Hưng Phú nay thuộc Hưng Yên",
             "https://www.marklines.com/cn/news/335167", "MarkLines (bản tiếng Trung)", "B",
             "Tóm tắt WebSearch: 该项目位于前太平省的Hung Phu工业园区（太平省于7月与兴安省合并，现属兴安省）",
             value="07/2025", period="2025", language="zh-Hans", confidence="medium",
             notes="Phù hợp với việc bài 2024 ghi 'huyện Tiền Hải, tỉnh Thái Bình' (C-0020) và bài 10/2025 ghi 'xã Hưng Phú, tỉnh Hưng Yên' (C-0010). Cần Nghị quyết gốc (hạng A).")

# ===== Chery — nguồn hạng A: HKEXnews =====
h1 = hkex(CH, "Chery Automobile Co., Ltd. (奇瑞汽車股份有限公司) — công ty cổ phần thành lập tại CHND Trung Hoa, mã cổ phiếu HKEX 9973",
          "(Stock Code: 9973)", value="9973", period="2025")
h2 = hkex(CH, "Doanh thu năm 2025: 300.287 triệu NDT, tăng 11,3% so với 269.897 triệu NDT năm 2024 (đã kiểm toán, hợp nhất)",
          "Revenue 300,287 269,897 11.3", value="300287", unit="triệu NDT", period="FY2025")
h3 = hkex(CH, "Lợi nhuận gộp năm 2025: 41.443 triệu NDT (2024: 36.308 triệu NDT)",
          "Gross profit 41,443 36,308 14.1", value="41443", unit="triệu NDT", period="FY2025")
h4 = hkex(CH, "Lợi nhuận năm 2025: 19.507 triệu NDT, tăng 36,1% (2024: 14.334 triệu NDT)",
          "Profit for the year 19,507 14,334 36.1", value="19507", unit="triệu NDT", period="FY2025")
h5 = hkex(CH, "Doanh thu từ khách hàng ngoài Trung Quốc (gồm cả HK, Macao, Đài Loan trong nhóm Trung Quốc): 157.419 triệu NDT năm 2025 (2024: 100.897 triệu NDT)",
          "Other countries/regions 157,419 100,897", value="157419", unit="triệu NDT", period="FY2025")
h6 = hkex(CH, "Vốn chủ sở hữu ngày 31/12/2025: 50.798 triệu NDT (31/12/2024: 25.924 triệu NDT)",
          "Total equity 50,798 25,924", value="50798", unit="triệu NDT", period="31/12/2025")
h7 = hkex(CH, "Tài sản ngắn hạn 190.612 triệu NDT; nợ ngắn hạn 180.944 triệu NDT (31/12/2025)",
          "Total current assets 190,612 162,401", value="190612", unit="triệu NDT", period="31/12/2025")
h8 = hkex(CH, "Nợ ngắn hạn ngày 31/12/2025: 180.944 triệu NDT",
          "Total current liabilities 180,944 165,802", value="180944", unit="triệu NDT", period="31/12/2025")
h9 = hkex(CH, "OMODA và JAECOO thuộc thương hiệu CHERY, chủ yếu nhắm thị trường nước ngoài",
          "as well as OMODA and JAECOO mainly targeting overseas markets", period="FY2025")
c1 = page("P11", CH, "Chery niêm yết HKEX ngày 25/09/2025, mã 9973.HK",
          "On September 25, Chery Automobile Co., Ltd. (“Chery Auto,” stock code: 9973.HK)",
          value="25/09/2025", period="2025", language="en", confidence="high",
          notes="Ngày niêm yết chưa đối chiếu được với tài liệu HKEX (PDF kết quả năm không nêu ngày niêm yết).")
c2 = page("P13", CH, "IPO: bán 297,4 triệu cổ phiếu giá 30,75 HKD; quy mô 1,2 tỷ USD (9,36 tỷ HKD)",
          "Chery last week sold 297.4 million shares at HK$30.75 each", value="30.75", unit="HKD/cổ phiếu",
          period="IPO 09/2025", language="en", confidence="high",
          notes="Tóm tắt WebSearch ngày 29/11 ghi 9,14 tỷ HKD — SAI so với trang gốc (9,36 tỷ HKD). Lỗi đã được loại khỏi sổ.")
c3 = page("P20", CH, "Thông cáo báo chí (ACN Newswire): doanh thu nước ngoài 2024 đạt 97,87 tỷ NDT, chiếm 39,7% doanh thu",
          "generating overseas revenue of RMB97.87 billion, accounting for 39.7% of its total reven",
          tier="C", value="97.87", unit="tỷ NDT", period="FY2024", language="en", confidence="medium",
          notes=f"MÂU THUẪN với {h5} (HKEX: doanh thu 'Other countries/regions' 2024 = 100.897 triệu NDT, ≈37,4%). Khả năng khác định nghĩa (doanh thu xuất khẩu theo đơn vị bán vs theo địa điểm khách hàng); ưu tiên số liệu HKEX.")

# ===== Geleximco =====
g1 = page("P15", GX, "Geleximco tiền thân là Công ty TNHH Xuất nhập khẩu tổng hợp Hà Nội, thành lập năm 1993",
          "Geleximco tiền thân là Công ty TNHH Xuất nhập khẩu tổng hợp Hà Nội, được thành lập từ năm 1993",
          value="1993", period="1993", confidence="high")
g2 = page("P05", GX, "Báo Đầu tư: Tập đoàn Geleximco được thành lập năm 1993",
          "Tập đoàn Geleximco được thành lập vào năm 1993", value="1993", period="1993", confidence="high",
          status="VERIFIED", corr=g1)
g3 = search(GX, "Tên pháp nhân Tập đoàn Geleximco – Công ty Cổ phần, MST 0100514947; Chủ tịch HĐQT kiêm TGĐ: ông Vũ Văn Tiền",
            "https://thuvienphapluat.vn/ma-so-thue/tap-doan-geleximco-cong-ty-cp-mst-0100514947.html",
            "Tập đoàn Geleximco - Công ty CP — MST 0100514947 (trang tổng hợp)", "C",
            "Tóm tắt WebSearch: tập đoàn hiện là công ty cổ phần, mã số thuế cấp năm 1998, tên quốc tế Geleximco Group Joint Stock Company ... Chủ tịch HĐQT kiêm Tổng Giám đốc.",
            value="0100514947", period="Hiện hành (tra cứu 29/11/2026)", confidence="medium",
            notes="Trang tổng hợp hạng C; thuvienphapluat.vn chặn truy cập tự động (Cloudflare) → không vượt. Cổng ĐKKD không trả kết quả cho truy vấn tự động → cần tra thủ công.")
g4 = page("P15", GX, "Năm 2022 Geleximco lãi sau thuế 66 tỷ đồng, giảm 86,4% so với năm trước",
          "báo lãi sau thuế ở mức 66 tỉ đồng, giảm 86,4% so với cùng kỳ năm trước",
          value="66", unit="tỷ đồng", period="FY2022", confidence="medium",
          notes="Chưa rõ hợp nhất hay riêng lẻ; nguồn gốc số liệu có thể là công bố trái phiếu trên HNX.")
g5 = page("P14", GX, "VietTimes: tổng tài sản Geleximco đạt 30.983 tỷ đồng",
          "tổng tài sản của Geleximco đạt 30.983 tỷ đồng", value="30983", unit="tỷ đồng",
          period="Không rõ kỳ (theo bài báo)", confidence="low",
          notes="Bài viết không nêu rõ kỳ trong đoạn trích; không dùng để so sánh xu hướng.")

# ===== Nhận định phân tích =====
fin = {r["ratio"]: r for r in compute({"periods": {"FY2025": {
    "revenue": [300287, h2], "gross_profit": [41443, h3], "net_income": [19507, h4], "equity": [50798, h6],
    "current_assets": [190612, h7], "current_liabilities": [180944, h8]}}})}
ov25, ov24 = 157419 / 300287, 100897 / 269897

analysis(JV, "Mâu thuẫn 319 và 800 triệu USD được giải thích: 319 triệu USD là vốn GĐ1+GĐ2 (2025–2029); con số 'hơn 800 triệu USD' (2024) và 875 triệu USD (2026) là tổng dự kiến khi gồm cả GĐ3",
         f"{f3};{f8};{f14}", conf="high")
analysis(NM, "Tiến độ: GĐ1 dự kiến xong quý I/2026 theo kế hoạch 2024 nhưng khánh thành 29/11/2026 — chậm khoảng 3 quý; đồng thời công suất giai đoạn đầu được nâng từ 50.000 lên 120.000 xe/năm",
         f"{f14};{f19};{f1};{f3}", conf="high")
analysis(NM, "ĐÍNH CHÍNH nhận định phiên bản 2: ngày 12/5/2025 KHÔNG chỉ là khởi công KCN. Báo chí ghi nhận nhà máy có 2 lễ: động thổ 12/5/2025 (cùng KCN, khi địa bàn còn thuộc Thái Bình) và lễ khởi công 30/10/2025 tại Hưng Yên sau hợp nhất tỉnh; tính chất của lễ thứ hai (khởi công xây dựng nhà xưởng hay nghi thức lại) chưa xác minh",
         f"{f23};{f22b};{f10};{f24}", conf="medium")
analysis(CH, f"Chery FY2025: biên lợi nhuận gộp {fin['gross_margin']['value']:.1%}, biên lợi nhuận ròng {fin['net_margin']['value']:.1%}, hệ số thanh toán hiện hành {fin['current_ratio']['value']:.2f} (tính bằng aiic.finance từ số liệu HKEX)",
         f"{h2};{h3};{h4};{h7};{h8}", conf="high",
         notes="ROE theo vốn chủ cuối kỳ không dùng vì vốn chủ tăng gấp đôi sau IPO 09/2025.")
analysis(CH, f"Tỷ trọng doanh thu ngoài Trung Quốc tăng từ {ov24:.1%} (2024) lên {ov25:.1%} (2025): Chery đã phụ thuộc hơn một nửa vào thị trường nước ngoài; nhà máy Việt Nam (thương hiệu Omoda & Jaecoo hướng xuất khẩu) phù hợp chiến lược này",
         f"{h2};{h5};{h9}", conf="high")
analysis(GX, "Geleximco vừa là chủ đầu tư hạ tầng KCN Hưng Phú (qua công ty mang tên Geleximco Hưng Phú) vừa là đối tác liên doanh nhà máy: lợi thế chủ động mặt bằng, nhưng tập trung rủi ro vào một nhóm doanh nghiệp",
         f"{f21};{f22};{f13}", conf="medium", notes="Cafeland (C-0022) nêu CTCP KCN Geleximco Hưng Phú 'thuộc Tập đoàn Geleximco'; tỷ lệ sở hữu cụ thể chưa xác minh.")
analysis(GX, "Thông tin tài chính công khai của Geleximco mỏng và cũ (lợi nhuận 2022 giảm mạnh; tổng tài sản không rõ kỳ); đánh giá năng lực tài chính đối tác Việt Nam cần BCTC kiểm toán",
         f"{g4};{g5}", conf="medium")

# =====================================================================
# GIAI ĐOẠN 2 (30/11/2026): tài chính tự động, OFAC, cờ đỏ, chấm điểm, hồ sơ chuẩn
# =====================================================================
import json  # noqa: E402
import re as _re  # noqa: E402
from aiic.ledger import update_claim  # noqa: E402
from aiic.financials import extract as fin_extract, ratios as fin_ratios, redflags as fin_redflags  # noqa: E402
from aiic.redflags import ofac_search, parse_ofac_rows, validate as rf_validate  # noqa: E402
from aiic.scoring import score as partner_score  # noqa: E402

# --- P2-01: trích khoản mục từ PDF HKEX, mỗi khoản mục = 1 claim hạng A với trích dẫn nguyên văn ---
items = fin_extract(HKEX_TXT.read_text(encoding="utf-8"))
LABEL_VI = {"cost_of_sales": "Giá vốn hàng bán", "other_income": "Thu nhập khác và lãi", "rnd": "Chi phí R&D",
            "profit_before_tax": "Lợi nhuận trước thuế", "inventories": "Hàng tồn kho",
            "trade_receivables": "Phải thu khách hàng (ngắn hạn)", "trade_payables": "Phải trả người bán và hối phiếu",
            "cash": "Tiền và tương đương tiền", "time_deposits": "Tiền gửi có kỳ hạn (ngắn hạn)",
            "borrowings_current": "Vay ngắn hạn", "borrowings_non_current": "Vay dài hạn",
            "non_current_liabilities": "Nợ dài hạn"}
EXISTING = {"revenue": h2, "gross_profit": h3, "net_income": h4, "equity": h6, "current_assets": h7,
            "current_liabilities": h8}
item_claim = dict(EXISTING)
for key, vi in LABEL_VI.items():
    it = items[key]
    if it is None:
        continue
    item_claim[key] = hkex(CH, f"{vi} FY2025: {it['cur']:,.0f} triệu NDT (FY2024: {it['prev']:,.0f}) — trang {it['page']} thông báo HKEX".replace(",", "."),
                           it["line"], value=str(it["cur"]), unit="triệu NDT", period="FY2025", topic="co.financials")
fr = fin_ratios(items)
fin_flag_claims = {}
FLAG_TEXT = {
    "FR2": lambda: f"Phải thu khách hàng tăng {fr['growth']['trade_receivables']:.0%} trong khi doanh thu tăng {fr['growth']['revenue']:.0%}; số ngày thu tiền tăng từ {fr['prev']['dso_days']:.0f} lên {fr['cur']['dso_days']:.0f} ngày",
    "FR4": lambda: f"Nợ phải trả gấp {fr['cur']['liabilities_to_equity']:.1f} lần vốn chủ (năm trước {fr['prev']['liabilities_to_equity']:.1f}); phần lớn là phải trả người bán, vay có lãi chỉ {fr['cur']['debt_to_equity']:.2f} lần vốn chủ",
    "FR5": lambda: f"Thu nhập khác và lãi chiếm {fr['cur']['other_income_to_pbt']:.0%} lợi nhuận trước thuế (năm trước {fr['prev']['other_income_to_pbt']:.0%}) — lợi nhuận phụ thuộc đáng kể vào khoản ngoài hoạt động bán xe",
    "FR6": lambda: f"Số ngày phải trả người bán khoảng {fr['cur']['dpo_days']:.0f} ngày — Chery dùng nhiều vốn của nhà cung cấp; rủi ro lan sang chuỗi cung ứng nếu siết thanh toán",
    "FR7": lambda: f"Năm 2024 vốn lưu động ròng âm (hệ số thanh toán hiện hành {fr['prev']['current_ratio']:.2f}); năm 2025 cải thiện lên {fr['cur']['current_ratio']:.2f} sau IPO",
}
for f in fin_redflags(fr):
    basis = ";".join(item_claim[k] for k in f["items"] if k in item_claim)
    if f["result"] == "FOUND" and f["code"] in FLAG_TEXT:
        fin_flag_claims[f["code"]] = analysis(CH, f"🚩 {f['code']} {f['desc']}: {FLAG_TEXT[f['code']]()}", basis, conf="high",
                                              notes="Tính tự động bằng aiic.financials từ số liệu HKEX; ngưỡng cờ đỏ là quy tắc cố định của hệ thống, không phải kết luận gian lận.")
fin_summary = analysis(CH, f"Tổng quan tài chính Chery FY2025: tiền + tiền gửi có kỳ hạn vượt vay có lãi khoảng {fr['cur']['net_cash']:,.0f} triệu NDT (tiền ròng dương); biên gộp {fr['cur']['gross_margin']:.1%}; R&D {fr['cur']['rnd_to_revenue']:.1%} doanh thu".replace(",", "."),
                       ";".join(item_claim[k] for k in ("cash", "time_deposits", "borrowings_current", "borrowings_non_current", "gross_profit", "revenue", "rnd") if k in item_claim),
                       conf="high")

# --- P2-03: tra OFAC (có bộ nhớ đệm để chạy lại không cần mạng) ---
OFAC_DIR = EV / "ofac"


def ofac_cached(name):
    key = _re.sub(r"[^A-Za-z0-9]+", "_", name)[:40]
    txt = OFAC_DIR / f"OFAC-{key}.txt"
    meta = OFAC_DIR / f"OFAC-{key}.json"
    if meta.exists():
        return json.loads(meta.read_text(encoding="utf-8"))
    r = ofac_search(name, OFAC_DIR, min_score=90)
    if r:
        meta.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


ofac_claims = {}
for nm, ent in [("ROSNEFT", "Đối chứng dương"), ("Geleximco", GX), ("Chery Automobile", CH),
                ("Omoda Jaecoo", JV), ("GEL-O&J", JV), ("Vu Van Tien", GX)]:
    r = ofac_cached(nm)
    if not r:
        continue
    if not verify_quote(r["txt"], r["quote"]):
        raise SystemExit(f"OFAC trích dẫn không khớp: {nm}")
    rows = parse_ofac_rows(Path(r["txt"]).read_text(encoding="utf-8"))
    listed = "" if not rows else " — " + "; ".join(f"{x['name']} ({x['programs']}, điểm {x['score']})" for x in rows[:5])
    ofac_claims[nm] = _base(entity=ent, statement=f"Tra OFAC Sanctions List Search tên '{nm}' (ngưỡng khớp {r['min_score']}): {r['hits']} kết quả{listed}",
                            value=str(r["hits"]), unit="kết quả", period=f"Tra cứu {r['accessed_at'][:10]}",
                            source_url=r["url"], source_title="U.S. Treasury OFAC — Sanctions List Search", source_tier="A",
                            language="en", accessed_at=r["accessed_at"],
                            evidence_path=str(Path(r["png"]).relative_to(HERE)) if Path(r["png"]).is_absolute() else r["png"],
                            collected_via="capture", status="VERIFIED", confidence="high", topic="dd.sanctions",
                            notes=("Phép thử đối chứng dương: xác nhận công cụ tra cứu hoạt động (tên đã biết có trong danh sách)."
                                   if nm == "ROSNEFT" else "Chỉ tra danh sách OFAC (Mỹ); chưa tra EU/UN/UK. Tên tiếng Trung chưa tra (OFAC dùng chữ Latin)."))

# Rà soát thủ công kết quả khớp mờ (do Master Agent thực hiện, ghi thành nhận định)
ofac_review = analysis(JV, "Rà soát 4 kết quả OFAC cho 'GEL-O&J': đều là khớp mờ theo chuỗi 'GEL'/'GAEL' — KONGRA-GEL (tên khác của PKK, chương trình FTO/SDGT) và 3 công ty Mexico tên GAEL (chương trình SDNTK). Không trùng tên, loại hình, quốc gia với Công ty cổ phần ô tô GEL-O&J → dương tính giả",
                       f"{ofac_claims['GEL-O&J']};C-0020", conf="high",
                       notes="Tên viết tắt ngắn dễ khớp nhầm; nên tra thêm theo tên đầy đủ khi có tên tiếng Anh chính thức của pháp nhân.")

# --- P2-03: checklist cờ đỏ thẩm định ---
neg = [ofac_claims[k] for k in ("Geleximco", "Chery Automobile", "Omoda Jaecoo", "GEL-O&J", "Vu Van Tien") if k in ofac_claims]
RF = {
    "RF01": {"result": "NOT_CHECKED", "note": "Tỷ lệ góp vốn liên doanh và cổ đông Geleximco chưa có; cổng ĐKKD cần tra thủ công."},
    "RF02": {"result": "NOT_CHECKED", "note": "Chưa tra cơ sở dữ liệu bản án/thi hành án (VN và TQ)."},
    "RF03": {"result": "NOT_FOUND", "based_on": ";".join(neg + [ofac_review]),
             "sources_checked": "OFAC Sanctions List Search 30/11/2026 (đối chứng dương ROSNEFT có kết quả); CHƯA tra EU/UN/UK."},
    "RF04": {"result": "NOT_CHECKED", "note": "tracuunnt.gdt.gov.vn từ chối kết nối."},
    "RF05": {"result": "NOT_CHECKED", "note": "Ngoài phạm vi ca thử."},
    "RF06": {"result": "FOUND", "based_on": "C-0044"},
    "RF07": {"result": "FOUND", "based_on": "C-0017;C-0018;C-0037"},
    "RF08": {"result": "NOT_CHECKED", "note": "Cần lịch sử đăng ký doanh nghiệp (dịch vụ có phí của cổng ĐKKD) — không tự mua."},
    "RF09": {"result": "NOT_CHECKED", "note": "Chưa rà soát truyền thông tiêu cực có hệ thống."},
    "RF10": {"result": "FOUND", "based_on": "C-0048"},
}
errs = rf_validate(RF)
if errs:
    raise SystemExit("Checklist cờ đỏ sai quy tắc: " + "; ".join(errs))
(HERE / "redflags.json").write_text(json.dumps(RF, ensure_ascii=False, indent=1), encoding="utf-8")

# --- P2-06: chấm điểm Chery với vai trò đối tác nước ngoài ---
SC = {
    "P1": {"score": 4, "based_on": f"{fin_summary};{h4}",
           "rationale": "Lãi lớn, tiền ròng dương; trừ điểm vì cờ đỏ FR5–FR6 (chất lượng lợi nhuận, dựa vốn nhà cung cấp)"},
    "P2": {"score": 3, "based_on": "C-0044;C-0001",
           "rationale": "Đã đưa nhà máy vào vận hành nhưng chậm khoảng 3 quý so với kế hoạch 2024"},
    "P3": {"score": None, "note": "Mới tra OFAC; chưa tra kiện tụng, EU/UN/UK — không đủ căn cứ chấm"},
    "P4": {"score": 4, "based_on": "C-0047;C-0034",
           "rationale": "Hơn 50% doanh thu ngoài TQ; Omoda & Jaecoo là dòng hướng xuất khẩu"},
    "P5": {"score": 3, "based_on": f"{fin_summary}",
           "rationale": "R&D 3,8% doanh thu; chưa đánh giá công nghệ sản phẩm cụ thể"},
    "P6": {"score": 5, "based_on": f"{h1};{h2}",
           "rationale": "Niêm yết HKEX, công bố BCTC kiểm toán"},
    "P7": {"score": None, "note": "Chưa phân tích chính sách thương mại/địa chính trị"},
}
sres = partner_score(SC)
if sres["errors"]:
    raise SystemExit("Chấm điểm sai quy tắc: " + "; ".join(sres["errors"]))
(HERE / "scoring.json").write_text(json.dumps(SC, ensure_ascii=False, indent=1), encoding="utf-8")
score_claim = analysis(CH, f"Điểm đối tác Chery (khung 7 tiêu chí): {sres['weighted']:.2f}/5 trên {sres['coverage']:.0%} trọng số có dữ liệu; 2 tiêu chí chưa đủ dữ liệu",
                       ";".join(sorted({x for v in SC.values() if v.get('based_on') for x in v['based_on'].split(';')})),
                       conf="medium", notes="Điểm là nhận định; kết luận cuối cùng thuộc chủ dự án.")

# --- P2-04/05: gắn trường hồ sơ chuẩn ---
TOPICS = {
    f21: "kcn.name;kcn.developer;kcn.area;kcn.timeline", f22: "kcn.approval;kcn.capital;kcn.developer",
    f24: "kcn.province;fdi.location", f12: "kcn.timeline", f1: "kcn.tenants;fdi.project;fdi.location;fdi.milestones",
    f20: "fdi.legal_entity;fdi.irc", f16: "fdi.investors", f14: "fdi.investors;fdi.phases", f19: "fdi.irc",
    f5: "fdi.capital_registered;fdi.land", f3: "fdi.phases;fdi.capital_registered", f8: "fdi.phases",
    f7: "fdi.land", f6: "fdi.capacity", f9: "fdi.capacity", f11: "fdi.products",
    f10: "fdi.milestones", f23: "fdi.milestones", h1: "co.legal_name;co.id", h2: "co.revenue", h4: "co.profit",
    h6: "co.assets", c1: "co.listing", h9: "co.international;co.business", g1: "co.founded",
}
for cid, tp in TOPICS.items():
    update_claim(LG, cid, topic=tp)


# =====================================================================
# GIAI ĐOẠN 3 (30/11/2026): sàng lọc UN/EU/UK, báo cáo thường niên Chery, thị trường ô tô VN
# =====================================================================
import shutil as _sh  # noqa: E402
from aiic.sanctions import load as sl_load, screen as sl_screen  # noqa: E402
from aiic.market import triangulate  # noqa: E402

PAGES.update({
    "M02": ("https://vneconomy.vn/automotive/thi-truong-xe-viet-tang-nhiet-tro-lai-dip-cuoi-nam-xe-xanh-dan-dau.htm", "VnEconomy — Thị trường xe Việt tăng nhiệt trở lại dịp cuối năm", "M02-vneconomy-cuoinam"),
    "M03": ("https://vneconomy.vn/automotive/vama-suc-mua-cua-thi-truong-tang-ky-luc-trong-thang-11.htm", "VnEconomy — VAMA: Sức mua của thị trường tăng kỷ lục trong tháng 11", "M03-vneconomy-t11"),
    "M04": ("https://vietnamnet.vn/thi-truong-o-to-bat-ngo-giam-nhiet-nguoi-viet-chuong-xe-nhap-hon-xe-trong-nuoc-2441634.html", "VietNamNet — Thị trường ô tô bất ngờ giảm nhiệt", "M04-vietnamnet"),
    "M05": ("https://nhandan.vn/ocop/nhap-khau-o-to-tang-manh-trong-nam-2025-post939815.html", "Nhân Dân — Nhập khẩu ô-tô tăng mạnh trong năm 2025", "M05-nhandan-nhapkhau"),
    "M01": ("https://www.nso.gov.vn/tin-tuc-thong-ke/2026/01/thong-cao-bao-chi-tinh-hinh-kinh-te-xa-hoi-quy-iv-va-nam-2025/", "Cục Thống kê — Thông cáo báo chí tình hình KT-XH quý IV và năm 2025", "M01-nso-q4-2025"),
})

# --- Sàng lọc UN / EU / UK từ tệp gốc ---
SL_DIR = HERE.parents[1] / "knowledge" / "sanctions"
SL_EV = EV / "sanctions"
SL_EV.mkdir(exist_ok=True)
_sh.copy(SL_DIR / "meta.json", SL_EV / "meta.json")
sl_meta = json.loads((SL_DIR / "meta.json").read_text(encoding="utf-8"))
RECS = sl_load(SL_DIR)
NAMES = ["Geleximco", "Chery Automobile", "Omoda Jaecoo", "GEL-O&J", "Vu Van Tien", "奇瑞汽车", "奇瑞汽車"]
CONTROLS = {"UN": "Al-Qaida", "EU": "Bank Melli Iran", "UK": "Bank Melli Iran"}
screen_out = {}
sl_claims = []
for lst in ("UN", "EU", "UK"):
    recs = [r for r in RECS if r["list"] == lst]
    m = sl_meta[lst]
    res = {n: sl_screen(n, recs) for n in NAMES + [CONTROLS[lst]]}
    screen_out[lst] = {k: [{x: h[x] for x in ("id", "name", "programme", "score", "why")} for h in v] for k, v in res.items()}
    ctrl = len(res[CONTROLS[lst]])
    found = {n: len(res[n]) for n in NAMES}
    sl_claims.append(_base(
        entity=JV, statement=f"Sàng lọc danh sách {m['title']} (tệp gốc ngày tạo {m['generated']}): "
        + "; ".join(f"{n}: {k} kết quả" for n, k in found.items())
        + f". Đối chứng dương '{CONTROLS[lst]}': {ctrl} kết quả",
        value=str(sum(found.values())), unit="kết quả", period=f"Danh sách ngày {m['generated'][:10]}",
        source_url=m["url"], source_title=m["title"], source_tier="A", language="en", accessed_at=m["accessed_at"],
        evidence_path=f"evidence/sanctions/meta.json (SHA-256 {m['sha256'][:16]}…); evidence/sanctions/screening.json",
        collected_via="document", status="VERIFIED", confidence="high", topic="dd.sanctions",
        notes="So khớp bằng aiic.sanctions (bỏ dấu, bỏ hậu tố pháp lý, khớp đủ từ; chữ Hán khớp chuỗi)."))
    if ctrl == 0:
        raise SystemExit(f"Đối chứng dương thất bại cho danh sách {lst} — không tin cậy kết quả 0")
(SL_EV / "screening.json").write_text(json.dumps(screen_out, ensure_ascii=False, indent=1), encoding="utf-8")

RF["RF03"] = {"result": "NOT_FOUND", "based_on": ";".join(neg + [ofac_review] + sl_claims),
              "sources_checked": "OFAC (Mỹ) qua trang tra cứu 30/11/2026; UN, EU, UK từ tệp gốc chính thức (ngày tạo 26–29/11/2026); có đối chứng dương cho từng danh sách."}
assert not rf_validate(RF)
(HERE / "redflags.json").write_text(json.dumps(RF, ensure_ascii=False, indent=1), encoding="utf-8")

# --- P3-02: báo cáo thường niên 2025 của Chery ---
AR_URL = "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0402/2026040203392.pdf"
AR_TXT = DOC / "2026040203392.txt"
ar_quote = "The Company did not have any significant investment, material acquisition and disposals of subsidiaries, associates and joint ventures during the Year."
if not verify_quote(AR_TXT, ar_quote):
    raise SystemExit("Trích dẫn báo cáo thường niên không khớp")
qa_ = save_text_evidence(EV / "quotes", "HKEX-AR2025", AR_URL, ar_quote, tool="pdf-download", title="Chery Automobile — 2025 Annual Report (HKEXnews, 02/04/2026)")
ar1 = _base(entity=CH, statement="Báo cáo thường niên 2025 của Chery: trong năm không có khoản đầu tư trọng yếu, mua bán hay thoái vốn công ty con, liên kết, liên doanh nào",
            source_url=AR_URL, source_title="Chery Automobile — 2025 Annual Report (HKEXnews, 02/04/2026)", source_tier="A",
            language="en", evidence_path=f"evidence/docs/2026040203392.pdf; {qa_.relative_to(HERE)}", collected_via="document",
            status="VERIFIED", confidence="high", period="FY2025")
ar_text = AR_TXT.read_text(encoding="utf-8")
terms = ["Vietnam", "Viet Nam", "越南", "Geleximco", "Hung Yen", "Thai Binh"]
hits_ar = {t: ar_text.lower().count(t.lower()) for t in terms}
ar2 = analysis(CH, "Tìm toàn văn báo cáo thường niên 2025 của Chery (175 trang) với các từ " + ", ".join(terms)
               + f": {sum(hits_ar.values())} lần xuất hiện. Dự án Việt Nam không được công bố riêng — nhiều khả năng dưới ngưỡng trọng yếu của tập đoàn; thông tin liên doanh phải lấy từ phía Việt Nam",
               f"{ar1};{h2}", conf="high", notes="Báo cáo có nhắc liên doanh tại Tây Ban Nha, cho thấy việc trích văn bản PDF hoạt động bình thường.")

# --- P2-02: thị trường ô tô Việt Nam ---
m1 = page("M01", "Kinh tế Việt Nam", "Năm 2025 chỉ số sản xuất công nghiệp (IIP) ước tăng 9,2%; ngành chế biến, chế tạo tăng 10,5%",
          "Năm 2025, chỉ số sản xuất công nghiệp (IIP) ước tăng 9,2% so với năm trước (năm 2024 tăng 8,2%). Trong đó, ngành chế biến, chế tạo tăng 10,5%", tier="A",
          status="VERIFIED", value="9.2", unit="%", period="2025", confidence="high")
m2 = page("M03", "Thị trường ô tô VN", "Doanh số lũy kế của thành viên VAMA (không gồm VinFast, Hyundai) đến hết tháng 11/2025: 328.669 xe, tăng 6,5%",
          "VAMA năm 2025 tính đến hết tháng 11 vừa qua đạt 328.669 chiếc, tăng 6,5% so với cùng kỳ năm 2024",
          value="328669", unit="xe", period="11 tháng 2025 (chỉ thành viên VAMA)", confidence="high")
m3 = page("M03", "Thị trường ô tô VN", "Theo Cục Thống kê, tháng 11/2025 có 67.156 ô tô mới (sản xuất trong nước và nhập khẩu) bổ sung cho thị trường",
          "trong tháng 11/2025, ước tính có tổng cộng 67.156 chiếc ô tô mới", value="67156", unit="xe",
          period="Tháng 11/2025 (nguồn cung)", confidence="medium")
m4 = page("M05", "Thị trường ô tô VN", "Năm 2025 nhập khẩu ô tô nguyên chiếc đạt kỷ lục 205.630 chiếc, kim ngạch gần 4,74 tỷ USD (theo Cục Hải quan)",
          "năm 2025 nhập khẩu ô-tô nguyên chiếc đạt mức kỷ lục với 205.630 chiếc các loại, tổng kim ngạch gần 4,74 tỷ USD",
          value="205630", unit="xe", period="2025", confidence="high")
m5 = page("M02", "Thị trường ô tô VN", "VinFast (không thuộc VAMA) bán lũy kế 103.884 xe đến hết quý III/2025",
          "nâng tổng số lũy kế từ đầu năm đến hết quý III/2025 lên 103.884 xe", value="103884", unit="xe",
          period="9 tháng 2025", confidence="medium")
m6 = search("Thị trường ô tô VN", "Ước tính tổng thị trường 2025 (VAMA + VinFast 175.099 + Hyundai 53.229): khoảng 604.000 xe",
            "https://vnbusiness.vn/thi-truong-oto-viet-nam-2025-da-lap-ky-luc-hon-600000-xe-nhu-the-nao.html",
            "VnBusiness — Thị trường ô tô Việt Nam năm 2025", "B",
            "Tóm tắt WebSearch: tổng lượng ô tô tiêu thụ trên toàn thị trường Việt Nam năm 2025 ước đạt khoảng 604.000 xe (cộng VinFast 175.099 xe và Hyundai 53.229 xe).",
            value="604000", unit="xe", period="2025 (toàn thị trường, ước tính)", confidence="medium",
            notes="vnbusiness.vn chưa mở mạng → chưa đọc trang gốc.")
m7 = search("Thị trường ô tô VN", "The Saigon Times: cả nước rút tháng 12 đưa thị trường ô tô Việt Nam vượt 600.000 xe năm 2025",
            "https://thesaigontimes.vn/saigontimes/cu-nuoc-rut-thang-12-dua-thi-truong-o-to-viet-nam-vuot-600-000-xe/",
            "The Saigon Times — Cú nước rút tháng 12 đưa thị trường ô tô Việt Nam vượt 600.000 xe", "B",
            "Tiêu đề bài (theo URL): cu nuoc rut thang 12 dua thi truong o to viet nam vuot 600 000 xe",
            value="600000", unit="xe", period="2025 (toàn thị trường, ước tính)", confidence="medium",
            notes="thesaigontimes.vn chưa mở mạng → chỉ có tiêu đề.")
tri = triangulate([{"claim_id": m6, "value": 604000, "unit": "xe", "period": "2025", "scope": "toàn thị trường"},
                   {"claim_id": m7, "value": 600000, "unit": "xe", "period": "2025", "scope": "toàn thị trường"}])
m8 = analysis("Thị trường ô tô VN",
              f"Đối chiếu quy mô thị trường 2025: {tri['n']} nguồn, khoảng " + f"{tri['low']:,.0f}–{tri['high']:,.0f}".replace(",", ".") + f" xe (chênh {tri['spread']:.1%})".replace(".", ",")
              + " → nhất quán về con số, nhưng cả hai mới qua tóm tắt/tiêu đề nên vẫn ⚠️; số chính thức cần VAMA (trang bị chặn từ môi trường này)",
              tri["based_on"], conf="medium")
m9 = analysis("Thị trường ô tô VN",
              "Bối cảnh cho nhà máy GEL-O&J: xe nhập khẩu nguyên chiếc đạt kỷ lục 205.630 xe năm 2025 và chiếm hơn một nửa doanh số VAMA 8 tháng đầu năm; lắp ráp trong nước (CKD) giúp thương hiệu Trung Quốc như Omoda & Jaecoo cạnh tranh với xe nhập khẩu, nhưng công suất 120.000 xe/năm tương đương khoảng 1/5 quy mô thị trường ~600.000 xe → cần xuất khẩu hoặc dòng xe khác để lấp đầy công suất",
              f"{m4};{m6};C-0006", conf="medium",
              notes="Tỷ trọng xe nhập 8 tháng theo VietNamNet (trang M04): 115.242/220.733 xe.")
m10 = page("M04", "Thị trường ô tô VN", "8 tháng 2025, thành viên VAMA bán 105.491 xe lắp ráp trong nước và 115.242 xe nhập khẩu",
           "Trong 8 tháng đầu năm 2025, doanh số bán hàng của ô tô lắp ráp trong nước đạt 105.491 chiếc",
           value="105491", unit="xe", period="8 tháng 2025 (thành viên VAMA)", confidence="medium")
update_claim(LG, m9, based_on=f"{m4};{m6};C-0006;{m10}")

from aiic.ledger import propagate_corroboration  # noqa: E402
print(f"Đối chứng hai chiều: nâng {propagate_corroboration(LG)} claim lên VERIFIED")
print(f"Đã ghi {n} claim vào {LG}")
