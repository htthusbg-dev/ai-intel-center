"""Tái tạo sổ bằng chứng cho ca thử Chery × Geleximco (P1-06).

Toàn bộ thông tin thu qua WebSearch ngày 29/11/2026 (web-fetch và truy cập trực tiếp bị chặn mạng),
nên không claim nào được phép VERIFIED. Bằng chứng = đoạn tóm tắt/kết quả của công cụ tìm kiếm.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from aiic.ledger import add_claim, write_ledger  # noqa: E402
from aiic.evidence import save_text_evidence  # noqa: E402

LG = HERE / "ledger.csv"
EV = HERE / "evidence"
write_ledger(LG, [])
import shutil; shutil.rmtree(EV, ignore_errors=True)
n = 0


def fact(entity, statement, url, title, tier, quote, value="", unit="", period="", lang="vi",
         conf="medium", notes="", corr=""):
    global n
    n += 1
    ev = save_text_evidence(EV, f"C-{n:04d}", url, quote, tool="websearch", title=title)
    return add_claim(LG, entity=entity, statement=statement, value=value, unit=unit, period=period,
                     source_url=url, source_title=title, source_tier=tier, language=lang,
                     evidence_path=str(ev.relative_to(HERE)), collected_via="websearch",
                     status="UNVERIFIED", confidence=conf, notes=notes, corroborated_by=corr).claim_id


def analysis(entity, statement, based_on, conf="low", notes=""):
    global n
    n += 1
    return add_claim(LG, entity=entity, statement=statement, status="ANALYSIS",
                     based_on=based_on, confidence=conf, notes=notes).claim_id


NM, JV, CH, GX, KCN = ("Nhà máy GEL-O&J", "Liên doanh Geleximco–Chery", "Chery Automobile (奇瑞汽车)",
                       "Tập đoàn Geleximco", "KCN Hưng Phú")

# --- Nhà máy ---
c1 = fact(NM, "Nhà máy sản xuất ô tô GEL-O&J (Omoda & Jaecoo) khánh thành sáng 29/11/2026 tại KCN Hưng Phú, tỉnh Hưng Yên",
          "https://www.vietnam.vn/khanh-thanh-nha-may-san-xuat-o-to-tai-hung-yen-voi-tong-von-dau-tu-319-trieu-usd",
          "Khánh thành nhà máy sản xuất ô tô tại Hưng Yên với tổng vốn đầu tư 319 triệu USD", "B",
          "Tóm tắt WebSearch: Nhà máy ... khởi công vào tháng 10/2025 và sáng 29/11 được khánh thành tại Khu công nghiệp Hưng Phú, tỉnh Hưng Yên.",
          value="29/11/2026", period="2026", conf="high", notes="Sự kiện diễn ra trong ngày nghiên cứu; nhiều báo đưa tin cùng ngày.")
c2 = fact(NM, "Autopro đưa tin Omoda & Jaecoo khánh thành nhà máy 319 triệu USD tại Hưng Yên, công suất 120.000 xe/năm",
          "https://autopro.com.vn/nha-may-omoda-jaecoo-319-trieu-usd-tai-hung-yen-chinh-thuc-hoat-dong-jaecoo-j5-va-icaur-v27-duoc-lap-rap-dau-tien-quy-mo-120000-xe-nam-177261129141923461.chn",
          "Omoda & Jaecoo khánh thành nhà máy ô tô 319 triệu USD tại Hưng Yên, công suất 120.000 xe/năm", "B",
          "Tiêu đề bài: Omoda & Jaecoo khánh thành nhà máy ô tô 319 triệu USD tại Hưng Yên, công suất 120.000 xe/năm",
          value="120000", unit="xe/năm", period="2026", conf="high",
          notes="Autopro và Soha cùng thuộc một hệ thống truyền thông → không coi là 2 nguồn độc lập với nhau.")
c3 = fact(NM, "Lễ khởi công nhà máy GEL-O&J ngày 30/10/2025 tại KCN Hưng Phú; quy mô sử dụng đất 38,1 ha; tổng vốn 319 triệu USD; triển khai 2 giai đoạn 2025–2029",
          "https://nhandan.vn/hung-yen-khoi-cong-nha-may-san-xuat-o-to-gel-oj-von-dau-tu-319-trieu-usd-post919289.html",
          "Hưng Yên khởi công Nhà máy sản xuất ô-tô GEL-O&J vốn đầu tư 319 triệu USD", "B",
          "Tóm tắt WebSearch: Ngày 30/10, tại Khu công nghiệp Hưng Phú (xã Hưng Phú, tỉnh Hưng Yên), Tập đoàn Geleximco và Tập đoàn Chery đã tổ chức Lễ khởi công Nhà máy sản xuất ô-tô GEL-O&J ... quy mô sử dụng đất 38,1ha, tổng vốn đầu tư 319 triệu USD ... hai giai đoạn từ năm 2025 đến 2029.",
          value="319", unit="triệu USD", period="GĐ1+GĐ2 (2025–2029)", conf="high", corr=c1)
c4 = fact(NM, "VOV đưa tin khởi công nhà máy 319 triệu USD của Geleximco và đối tác Trung Quốc tại Thái Bình, với ngày khác 30/10/2025",
          "https://english.vov.vn/en/economy/work-begins-on-us319-million-auto-factory-by-geleximco-and-chinese-partners-in-thai-binh-post1198811.vov",
          "Work begins on US$319 million auto factory by Geleximco and Chinese partners in Thai Binh", "B",
          "Tóm tắt WebSearch (tiếng Trung): 越南VOV称项目于5月12日动工，而其他来源均为2025年10月30日。",
          value="12/05/2025", period="2025", lang="en", conf="low",
          notes="MÂU THUẪN với C-0003 về ngày khởi công. Chưa đọc được bài gốc để kiểm tra.")
c5 = fact(JV, "Năm 2024, Geleximco và Chery/Omoda & Jaecoo công bố thỏa thuận nhà máy ô tô trị giá 800 triệu USD",
          "https://theinvestor.vn/vietnamese-conglomerate-geleximco-chinas-chery-auto-sign-800-mln-auto-factory-deal-d7274.html",
          "Vietnamese conglomerate Geleximco, China's Chery Auto sign $800 mln auto factory deal", "B",
          "Tiêu đề bài: Vietnamese conglomerate Geleximco, China's Chery Auto sign $800 mln auto factory deal",
          value="800", unit="triệu USD", period="2024 (thỏa thuận)", lang="en", conf="medium",
          notes="MÂU THUẪN với C-0003 (319 triệu USD). Có thể khác phạm vi (tổng cam kết vs vốn nhà máy) — chưa xác minh.")
c6 = fact(JV, "Baodautu đưa tin liên doanh Geleximco và Omoda & Jaecoo đầu tư nhà máy sản xuất ô tô trị giá hơn 800 triệu USD",
          "https://baodautu.vn/lien-doanh-geleximco-va-omodajaecoo-dau-tu-nha-may-san-xuat-o-to-tri-gia-hon-800-trieu-usd-d212316.html",
          "Liên doanh Geleximco và Omoda&Jaecoo đầu tư nhà máy sản xuất ô tô trị giá hơn 800 triệu USD", "B",
          "Tiêu đề bài (theo URL): lien doanh geleximco va omodajaecoo dau tu nha may san xuat o to tri gia hon 800 trieu usd",
          value="800", unit="triệu USD", period="2024 (thỏa thuận)", corr=c5,
          notes="MÂU THUẪN với C-0003 (319 triệu USD).")
c7 = fact(NM, "Kế hoạch ban đầu (thỏa thuận 04/2024): giai đoạn 1 đầu tư 220 triệu USD, công suất 50.000 xe/năm, dự kiến hoàn thành quý I/2026",
          "https://www.marklines.com/cn/news/335167", "MarkLines (bản tiếng Trung)", "B",
          "Tóm tắt WebSearch: 2024年4月的协议中，工厂原定一期投资2.2亿美元，预计2026年第一季度完工，年产能5万辆。",
          value="220", unit="triệu USD", period="Kế hoạch GĐ1 (2024)", lang="zh-Hans", conf="medium")
c8 = fact(NM, "Hai mẫu xe đầu tiên được lắp ráp tại nhà máy là Jaecoo J5 và iCAUR V27",
          "https://soha.vn/nha-may-omoda-jaecoo-319-trieu-usd-tai-hung-yen-chinh-thuc-hoat-dong-jaecoo-j5-va-icaur-v27-duoc-lap-rap-dau-tien-quy-mo-120000-xe-nam-198261129174948693.htm",
          "Nhà máy Omoda & Jaecoo 319 triệu USD tại Hưng Yên chính thức hoạt động: Jaecoo J5 và iCAUR V27 được lắp ráp đầu tiên", "B",
          "Tiêu đề bài: ... Jaecoo J5 và iCAUR V27 được lắp ráp đầu tiên, quy mô 120.000 xe/năm",
          period="2026", conf="high")
c9 = fact(NM, "Nhà máy dự kiến nâng công suất lên 200.000 xe/năm",
          "https://www.vietnam.vn/nha-may-san-xuat-o-to-cong-suat-120-nghin-xe-nam-tai-hung-yen",
          "Nhà máy sản xuất ô tô công suất 120 nghìn xe/năm tại Hưng Yên", "B",
          "Tóm tắt WebSearch: Một nguồn cho biết nhà máy dự kiến nâng công suất lên 200.000 xe/năm.",
          value="200000", unit="xe/năm", period="Mục tiêu (chưa rõ năm)", conf="low",
          notes="Công cụ tìm kiếm không chỉ rõ bài nào nêu con số này.")
c10 = fact(NM, "Tại sự kiện khánh thành còn khởi công nhà máy chip bán dẫn, nhà máy robot và khánh thành Trung tâm R&D",
           "https://www.vietnam.vn/khanh-thanh-nha-may-oto-khoi-cong-nha-may-chip-ban-dan-va-robot-tai-hung-yen",
           "Khánh thành nhà máy ôtô, khởi công nhà máy chip bán dẫn và robot tại Hưng Yên", "B",
           "Tiêu đề bài: Khánh thành nhà máy ôtô, khởi công nhà máy chip bán dẫn và robot tại Hưng Yên",
           period="2026", conf="medium")

# --- Liên doanh & pháp lý ---
c11 = fact(JV, "Geleximco và Công ty TNHH Ô tô Omoda & Jaecoo (thuộc Tập đoàn Chery) ký hợp đồng liên doanh tại Hà Nội ngày 04/04/2024",
           "https://theleader.vn/geleximco-lien-doanh-voi-omoda-jaecoo-dau-tu-nha-may-o-to-tai-viet-nam-d5100.html",
           "Geleximco liên doanh với Omoda & Jaecoo đầu tư nhà máy ô tô tại Việt Nam", "B",
           "Tóm tắt WebSearch: Tập đoàn Geleximco và Công ty TNHH ô tô Omoda & Jaecoo (thuộc Tập đoàn Chery, Trung Quốc) vừa chính thức ký kết hợp đồng liên doanh tại Hà Nội ... ngày 4/4.",
           value="04/04/2024", period="2024", conf="medium", notes="Năm 2024 suy ra từ ngữ cảnh các bài cùng thời điểm.")
c12 = fact(JV, "Chủ tịch UBND tỉnh Thái Bình Nguyễn Khắc Thận trao giấy chứng nhận đăng ký đầu tư và đăng ký doanh nghiệp cho liên doanh Geleximco–Chery (khoảng 10/2024, tại Hội nghị người dùng toàn cầu của Chery ở Trung Quốc)",
           "https://vcci.com.vn/tin-tuc/trao-giay-chung-nhan-dang-ky-dau-tu-cho-lien-doanh-geleximco-chery",
           "Trao giấy chứng nhận đăng ký đầu tư cho liên doanh Geleximco - Chery", "B",
           "Tóm tắt WebSearch: ông Nguyễn Khắc Thận, Chủ tịch UBND tỉnh Thái Bình đã trao giấy chứng nhận đăng ký đầu tư và đăng ký doanh nghiệp cho liên doanh Geleximco - Chery. Các báo đưa tin vào khoảng 22/10/2024.",
           value="~22/10/2024", period="2024", conf="medium",
           notes="Số GCN, ngày cấp chính xác, vốn đăng ký và tỷ lệ góp vốn CHƯA tìm thấy.")
c13 = fact(JV, "Pháp nhân liên doanh được báo chí gọi là Công ty Cổ phần Ô tô GEL-O&J",
           "https://baodautu.vn/cong-ty-co-phan-o-to-gel-oj-nhan-giay-chung-nhan-dau-tu-tai-thai-binh-d277499.html",
           "Công ty Cổ phần Ô tô GEL-O&J nhận giấy chứng nhận đầu tư tại Thái Bình", "B",
           "Tiêu đề bài (theo URL): cong ty co phan o to gel oj nhan giay chung nhan dau tu tai thai binh",
           conf="medium", notes="Cần đối chiếu dangkykinhdoanh.gov.vn (hạng A) để có tên chính xác và mã số doanh nghiệp.")
c14 = fact(KCN, "Tỉnh Thái Bình đã hợp nhất vào tỉnh Hưng Yên từ tháng 7/2025; KCN Hưng Phú trước thuộc Thái Bình nay thuộc Hưng Yên",
           "https://www.marklines.com/cn/news/335167", "MarkLines (bản tiếng Trung)", "B",
           "Tóm tắt WebSearch: 该项目位于前太平省的Hung Phu工业园区（太平省于7月与兴安省合并，现属兴安省）",
           value="07/2025", period="2025", lang="zh-Hans", conf="medium",
           notes="Giải thích việc nguồn 2023–2024 ghi 'Thái Bình' và nguồn 2025–2026 ghi 'Hưng Yên'. Cần văn bản gốc (Nghị quyết) để xác minh.")
c15 = fact(KCN, "KCN Hưng Phú (xã Nam Hưng, huyện Tiền Hải, Thái Bình cũ) có tổng mức đầu tư hạ tầng gần 2.000 tỷ đồng, dự kiến khởi công 12/5/2025",
           "https://cafeland.vn/su-kien/khu-cong-nghiep-gan-2000-ty-dong-tai-thai-binh-sap-khoi-cong-138107.html",
           "Khu công nghiệp gần 2.000 tỷ đồng tại Thái Bình sắp khởi công", "B",
           "Tóm tắt WebSearch: Ngày 12/5 tới đây, tỉnh Thái Bình sẽ chính thức khởi công xây dựng Khu công nghiệp Hưng Phú tại xã Nam Hưng, huyện Tiền Hải với tổng mức đầu tư gần 2.000 tỷ đồng.",
           value="~2000", unit="tỷ đồng", period="2025", conf="medium",
           notes="Chủ đầu tư hạ tầng và tổng diện tích KCN CHƯA tìm thấy. Baodautu nêu ~1.940 tỷ đồng (chưa đọc bài).")

# --- Chery ---
c16 = fact(CH, "Chery Automobile niêm yết trên Sàn chính HKEX ngày 25/09/2025, mã cổ phiếu 9973",
           "https://www.thestandard.com.hk/finance/article/312522/Chery-Auto-Listed-on-HKEX-Backed-by-Cornerstone-Investors-Dual-Drivers-of-New-Energy-and-Globalization-Accelerate-Growth",
           "Chery Auto Listed on HKEX Backed by Cornerstone Investors", "B",
           "Tóm tắt WebSearch: Chery Automobile (stock code 9973) listed on the Hong Kong main board on September 25, 2025.",
           value="9973.HK", period="2025", lang="en", conf="high")
c17 = fact(CH, "SCMP đưa tin Chery – hãng ô tô lớn thứ 2 Trung Quốc – tăng giá ngày chào sàn Hồng Kông sau IPO 1,2 tỷ USD",
           "https://www.scmp.com/business/banking-finance/article/3326761/chery-chinas-no-2-carmaker-soars-hong-kong-debut-after-us12-billion-ipo",
           "Chery, China's No 2 carmaker, soars in Hong Kong debut after US$1.2 billion IPO", "B",
           "Tiêu đề bài: chery chinas no 2 carmaker soars hong kong debut after us12 billion ipo",
           value="1.2", unit="tỷ USD", period="IPO 09/2025", lang="en", conf="high", corr=c16)
c18 = fact(CH, "IPO huy động khoảng 9,14 tỷ HKD (≈1,17 tỷ USD) với giá chào bán 30,75 HKD/cổ phiếu",
           "https://www.thestandard.com.hk/finance/article/312466/Chinas-Chery-Automobile-shares-surge-in-Hong-Kong-after-US12-billion-IPO",
           "China's Chery Automobile shares surge in Hong Kong after US$1.2 billion IPO", "B",
           "Tóm tắt WebSearch: Chery raised about HK$9.14 billion (US$1.17 billion) at HK$30.75 per share.",
           value="9.14", unit="tỷ HKD", period="IPO 09/2025", lang="en", conf="medium", corr=c17)
c19 = fact(CH, "Doanh thu Chery tăng từ 92,618 tỷ NDT (2022) lên 269,897 tỷ NDT (2024), theo bản cáo bạch",
           "https://technode.com/2025/09/25/chery-auto-raises-us1-2b-in-hong-kongs-largest-carmaker-ipo-of-2025/",
           "Chery Auto raises US$1.2B in Hong Kong's largest carmaker IPO of 2025", "B",
           "Tóm tắt WebSearch: Revenue rose from 92.618 billion yuan in 2022 to 269.897 billion yuan in 2024.",
           value="269.897", unit="tỷ NDT", period="FY2024", lang="en", conf="medium",
           notes="Số liệu tài chính phải đối chiếu bản cáo bạch/BCTC trên HKEXnews (hạng A) trước khi dùng. Công cụ không chỉ rõ trang nào nêu số này.")
c20 = fact(CH, "Năm 2024 doanh thu nước ngoài của Chery đạt 97,87 tỷ NDT, chiếm 39,7% tổng doanh thu",
           "https://www.acnnewswire.com/press-release/English/102743/Chery-Auto-Listed-on-HKEX:-Bac",
           "Chery Auto Listed on HKEX (thông cáo báo chí, ACN Newswire)", "C",
           "Tóm tắt WebSearch: In 2024, Chery Auto's overseas sales surged by 37.4% year-on-year, generating overseas revenue of RMB97.87 billion, accounting for 39.7% of its total revenue.",
           value="97.87", unit="tỷ NDT", period="FY2024", lang="en", conf="low",
           notes="Thông cáo báo chí phát hành qua dịch vụ newswire → hạng C cho đến khi đối chiếu HKEXnews.")

# --- Geleximco ---
c21 = fact(GX, "Tên pháp nhân: Tập đoàn Geleximco – Công ty Cổ phần (Geleximco Group JSC), mã số thuế 0100514947; Chủ tịch HĐQT kiêm Tổng Giám đốc: ông Vũ Văn Tiền",
           "https://thuvienphapluat.vn/ma-so-thue/tap-doan-geleximco-cong-ty-cp-mst-0100514947.html",
           "Tập đoàn Geleximco - Công ty CP — MST 0100514947 (trang tổng hợp)", "C",
           "Tóm tắt WebSearch: Theo dữ liệu đăng ký doanh nghiệp, tập đoàn hiện là công ty cổ phần, mã số thuế cấp năm 1998, tên quốc tế Geleximco Group Joint Stock Company ... ông giữ vai trò Chủ tịch HĐQT kiêm Tổng Giám đốc.",
           value="0100514947", period="Hiện hành (tra cứu 29/11/2026)", conf="medium",
           notes="Trang tổng hợp (hạng C). Phải đối chiếu dangkykinhdoanh.gov.vn (hạng A).")
c22 = fact(GX, "Geleximco ra đời năm 1993 với vốn điều lệ ban đầu 3 tỷ đồng, tiền thân là Công ty TNHH Xuất nhập khẩu tổng hợp Hà Nội",
           "https://viettimes.vn/tap-doan-geleximco-cua-dai-gia-vu-van-tien-kinh-doanh-the-nao-post176003.html",
           "Tập đoàn Geleximco của đại gia Vũ Văn Tiền kinh doanh thế nào", "B",
           "Tóm tắt WebSearch: doanh nghiệp này ra đời năm 1993 với vốn điều lệ ban đầu 3 tỷ đồng, tiền thân là Công ty TNHH Xuất nhập khẩu tổng hợp Hà Nội.",
           value="1993", period="1993", conf="medium")
c23 = fact(GX, "Geleximco báo lãi 66 tỷ đồng năm 2022, tổng tài sản gần 28.000 tỷ đồng",
           "https://viettimes.vn/geleximco-bao-lai-66-ti-dong-nam-2022-tong-tai-san-dat-gan-28000-ti-dong-post168473.html",
           "Geleximco báo lãi 66 tỉ đồng năm 2022, tổng tài sản đạt gần 28.000 tỉ đồng", "B",
           "Tiêu đề bài: Geleximco báo lãi 66 tỉ đồng năm 2022, tổng tài sản đạt gần 28.000 tỉ đồng",
           value="66", unit="tỷ đồng (lợi nhuận)", period="FY2022", conf="medium",
           notes="Chưa rõ lợi nhuận trước/sau thuế, hợp nhất hay riêng lẻ. Số liệu 2025 xuất hiện trong tóm tắt tìm kiếm nhưng không xác định được bài nguồn → KHÔNG đưa vào sổ.")
c24 = fact(GX, "Geleximco hoạt động đa ngành: công nghiệp, bất động sản, tài chính – ngân hàng, thương mại – dịch vụ, nông nghiệp công nghệ cao",
           "https://thitruongtaichinhtiente.vn/geleximco-va-buc-tranh-he-sinh-thai-da-nganh-64368.html",
           "Geleximco và bức tranh hệ sinh thái đa ngành", "B",
           "Tóm tắt WebSearch: tập đoàn hoạt động trong lĩnh vực công nghiệp, bất động sản, tài chính - ngân hàng, thương mại - dịch vụ, và nông nghiệp công nghệ cao.",
           conf="medium")

# --- Nhận định phân tích ---
a1 = analysis(JV, "Hai con số 319 và 800 triệu USD nhiều khả năng khác phạm vi (vốn nhà máy GĐ1+2 so với tổng cam kết dài hạn); cần giấy chứng nhận đầu tư để kết luận",
              f"{c3};{c5};{c6}")
a2 = analysis(NM, "Tiến độ thực tế chậm khoảng 3 quý so với kế hoạch ban đầu (Q1/2026 → khánh thành 29/11/2026), đồng thời quy mô được nâng (50.000 → 120.000 xe/năm)",
              f"{c7};{c1};{c2}", conf="medium")
a3 = analysis(KCN, "Ngày 12/5/2025 trùng với lịch khởi công hạ tầng KCN Hưng Phú, nên nhiều khả năng VOV đưa tin lễ khởi công KCN chứ không phải nhà máy",
              f"{c4};{c15}")
a4 = analysis(CH, "Chery là công ty niêm yết tại Hồng Kông nên có nguồn công bố hạng A (HKEXnews): báo cáo năm, cáo bạch, công bố giao dịch liên quan dự án Việt Nam — đây là nguồn cần ưu tiên mở",
              f"{c16}", conf="high")
a5 = analysis(GX, "Thông tin tài chính công khai của Geleximco mỏng (chỉ có số liệu 2022 qua báo chí); đánh giá năng lực tài chính đối tác Việt Nam cần BCTC kiểm toán hoặc nguồn dữ liệu trả phí",
              f"{c23};{c21}", conf="medium")
print(f"Đã ghi {n} claim vào {LG}")
