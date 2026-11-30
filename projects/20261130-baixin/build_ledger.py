"""Sổ bằng chứng — Ca 1: "Bái Xin" = 佰信集团 (Baixin Group) / Bayshine Vietnam. 30/11/2026."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aiic.build import Builder  # noqa: E402
from aiic.evidence import verify_quote  # noqa: E402
from aiic.ledger import update_claim  # noqa: E402
from aiic.redflags import ofac_search, parse_ofac_rows  # noqa: E402
from aiic.sanctions import load as sl_load, screen as sl_screen  # noqa: E402

b = Builder(HERE)
BX = "佰信集团 (Baixin Group / Tập đoàn Bách Tín)"
BV = "佰信（越南）有限公司 — Bayshine Vietnam Co., Ltd."

b.add_page("P02", "https://hea.china.com/articles/20250627/202506271692275.html",
           "中华网 — 佰信集团如何助力中国企业出海越南？(27/06/2025)", "P02-heachina", wait_ms=2000)
b.add_page("P05", "https://www.sohu.com/a/413844373_120738367",
           "搜狐号 佰信投资咨询 — 佰信集团简介 (19/08/2020)", "P05-sohu-gioithieu", wait_ms=2000)
PR = "Bài PR (mục doanh nghiệp/商业动态), cùng nội dung đăng lại trên china.com.cn, cfiex.com, eastday.com — không phải các nguồn độc lập."
SELF = "Bài tự đăng của tài khoản 佰信投资咨询 trên nền tảng Sohu (搜狐号) — tự công bố, chưa có xác nhận độc lập."

# --- Định danh, sự kiện ---
c1 = b.page("P02", BV, "佰信（越南）有限公司 (Bayshine Vietnam Co., Ltd.) tổ chức lễ khai trương ngày 26/6 tại TP. Hồ Chí Minh (bài đăng 27/6/2025)",
            "佰信（越南）有限公司（Bayshine Vietnam Co., Ltd.）开业庆典隆重启幕", tier="C", language="zh", period="26/06/2025",
            confidence="medium", notes=PR, topic="co.legal_name")
c2 = b.page("P02", BV, "Theo bài PR, lễ khai trương diễn ra tại TP. Hồ Chí Minh", "在越南的胡志明洋溢着蓬勃生机", tier="C",
            language="zh", period="26/06/2025", confidence="medium", notes=PR, topic="co.hq")
c3 = b.page("P02", BV, "Bài PR đồng thời viết chi nhánh Việt Nam sẽ phát huy 'hệ thống hộ tống toàn chu kỳ' tại đồng bằng sông Hồng (红河三角洲, miền Bắc)",
            "在红河三角洲绽放新光", tier="C", language="zh", period="06/2025", confidence="low", topic="co.hq",
            notes=f"MÂU THUẪN nội tại với {c2} (TP. Hồ Chí Minh ở miền Nam). " + PR)
update_claim(b.lg, c2, notes=f"MÂU THUẪN nội tại với {c3} (đồng bằng sông Hồng). " + PR)
c4 = b.page("P02", BX, "Chủ tịch HĐQT (董事长) 佰信集团: 王岩 (Wang Yan)", "佰信集团董事长王岩", tier="C", language="zh",
            period="06/2025", confidence="medium", notes=PR, topic="co.leaders")
c5 = b.page("P02", BX, "Tổng giám đốc (总经理) 佰信集团: 薛赛霞 (Xue Saixia)", "佰信集团总经理薛赛霞", tier="C", language="zh",
            period="06/2025", confidence="medium", notes=PR, topic="co.leaders")
c6 = b.page("P02", BV, "Tổng giám đốc 佰信（越南）有限公司: 刘庆勋 (Liu Qingxun)", "佰信（越南）有限公司的总经理刘庆勋", tier="C",
            language="zh", period="06/2025", confidence="medium", notes=PR, topic="co.leaders")
c7 = b.page("P02", BX, "佰信集团 tự giới thiệu là 'nhà cung cấp dịch vụ tổng hợp cho doanh nghiệp Trung Quốc ra nước ngoài', 13 năm trong lĩnh vực dịch vụ thương mại toàn cầu",
            "深耕全球商务服务领域 13 载", tier="C", language="zh", period="06/2025", value="13", unit="năm", confidence="medium",
            notes=PR, topic="co.founded")
c8 = b.page("P02", BV, "Dịch vụ dự kiến: đăng ký công ty ở nước ngoài, tiếp cận thị trường, quảng bá thương hiệu, logistics xuyên biên giới, tuân thủ tài chính – thuế",
            "海外公司注册、市场准入、品牌推广、跨境物流、财税合规等一站式综合服务", tier="C", language="zh", period="06/2025",
            confidence="medium", notes=PR, topic="co.business")
c9 = b.page("P02", BV, "Mảng kinh doanh cốt lõi tại Việt Nam: xây dựng nhà xưởng, đầu tư bất động sản, giáo dục; hỗ trợ DN thiết bị y tế, xây dựng, cơ điện vào Việt Nam; thương mại điện tử – logistics",
            "核心业务覆盖工厂建设、房地产投资、教育产业等多个领域", tier="C", language="zh", period="06/2025", confidence="medium",
            notes=PR, topic="co.business")
c10 = b.page("P02", BX, "佰信集团 thiết lập quan hệ đối tác chiến lược với CTCP Đầu tư Xây dựng Công nghiệp Tân Đô (Long An; 隆安省新都工业建筑投资股份公司) — KCN Tân Đô, Khu đô thị công nghiệp Bắc Bến Lức, KCN Prodezi",
             "佰信集团和隆安省新都工业建筑投资股份公司建立了战略合作伙伴关系", tier="C", language="zh", period="06/2025",
             confidence="medium", notes=PR + " Chưa tìm thấy xác nhận từ phía Tân Đô.", topic="co.international")
c11 = b.page("P02", BX, "Phó TGĐ Tân Đô (阮进叠) phát biểu tại lễ: DN được hưởng ưu đãi thuế TNDN 'miễn 4 năm, giảm 50% trong 9 năm' và giảm tiền thuê đất",
             "企业可享受“四免九减半”所得税优惠", tier="C", language="zh", period="06/2025", confidence="low", topic="co.international",
             notes="Phát ngôn quảng bá trong bài PR; mức ưu đãi thực tế phụ thuộc địa bàn và ngành nghề theo luật Việt Nam — cần đối chiếu.")

# --- Nguồn tự công bố: 深圳佰信集团 ---
s1 = b.page("P05", "深圳佰信集团 (Shenzhen Baixin Group)", "深圳佰信集团 thành lập từ 2012 (Hồng Kông, Thâm Quyến); chính thức lập 佰信集团 tại Thâm Quyến năm 2015",
            "深圳佰信集团始创于2012年", tier="C", language="zh", period="2012–2015", value="2012", unit="năm", confidence="medium",
            notes=SELF, topic="co.founded")
s2 = b.page("P05", "深圳佰信集团 (Shenzhen Baixin Group)", "Năm 2015 chính thức thành lập 佰信集团 tại Thâm Quyến",
            "2015年在深圳正式建立佰信集团", tier="C", language="zh", period="2015", value="2015", unit="năm", confidence="medium",
            notes=SELF, topic="co.founded")
s3 = b.page("P05", "深圳佰信集团 (Shenzhen Baixin Group)", "Ngành nghề gốc: dịch vụ đăng ký công ty, kế toán, kiểm toán năm cho DN Hồng Kông; mở rộng sang đăng ký công ty nước ngoài (trong đó có Việt Nam), sở hữu trí tuệ, tư vấn chính sách",
            "主营公司注册、记账、年审等全方位香港商事业务", tier="C", language="zh", period="2020", confidence="medium",
            notes=SELF, topic="co.business")

# --- Tóm tắt tìm kiếm (không thể đọc trang gốc) ---
m1 = b.search(BV, "Tra cứu MST (bên thứ ba): CÔNG TY TNHH BAYSHINE (VIỆT NAM) — BAYSHINE (VIETNAM) COMPANY LIMITED, MST 0319230664, trụ sở TP. HCM, công ty TNHH có vốn nước ngoài, người đại diện Huỳnh Tứ Phước, ngày hoạt động 23/10/2025, đang hoạt động",
              "https://masothue.com/0319230664-cong-ty-tnhh-bayshine-viet-nam", "MaSoThue — 0319230664 CÔNG TY TNHH BAYSHINE (VIỆT NAM)", "C",
              "Kết quả WebSearch 30/11/2026: 0319230664 - CÔNG TY TNHH BAYSHINE (VIỆT NAM); trụ sở TP. Hồ Chí Minh; đang hoạt động; tên quốc tế BAYSHINE (VIETNAM) COMPANY LIMITED; người đại diện HUỲNH TỨ PHƯỚC; ngày hoạt động 23/10/2025; công ty TNHH có vốn nước ngoài. Trang gốc có captcha Cloudflare — không vượt theo Hiến chương §5.",
              value="0319230664", period="Ngày hoạt động 23/10/2025", confidence="low", topic="co.id",
              notes="Chỉ có tóm tắt tìm kiếm; trùng tên tiếng Anh 'Bayshine Vietnam' nhưng CHƯA có bằng chứng là cùng pháp nhân với 佰信（越南）有限公司. Cần tra Cổng ĐKDN quốc gia.")
m2 = b.search(BX, "Tháng 4/2024 佰信集团 ký hợp tác chiến lược với tập đoàn bất động sản UNILAND (Việt Nam): hỗ trợ kêu gọi DN Trung Quốc thuê khoảng 50 ha đất công nghiệp tại Long An (mạ điện, hóa chất, gia công kim khí)",
              "https://zhuanlan.zhihu.com/p/696185463", "知乎专栏 — 佰信集团与越南著名房地产国企UNILAND集团达成战略合作", "C",
              "Kết quả WebSearch 30/11/2026 (tóm tắt): 2024年4月,佰信集团与越南房地产国企UNILAND集团签约战略合作；UNILAND在隆安省拥有约50公顷工业用地，佰信协助其园区在中国大陆招商，涉及电镀、化工、五金加工等行业。Chưa mở trang gốc (Zhihu).",
              language="zh", period="04/2024", value="50", unit="ha", confidence="low", topic="co.international",
              notes="Nguồn mô tả UNILAND là 'DN nhà nước' — chưa kiểm chứng. Chỉ có tóm tắt tìm kiếm.")

# --- Sàng lọc trừng phạt UN/EU/UK (tệp gốc) ---
NAMES = ["Baixin Group", "Bayshine Vietnam", "Bayshine", "Wang Yan", "Xue Saixia", "Liu Qingxun"]
sl_meta = json.loads((ROOT / "knowledge/sanctions/meta.json").read_text(encoding="utf-8"))
RECS = sl_load(ROOT / "knowledge/sanctions")
controls = {"UN": "Al-Qaida", "EU": "Bank Melli Iran", "UK": "Bank Melli Iran"}
scr, sl_claims = {}, []
for lst in ("UN", "EU", "UK"):
    recs = [r for r in RECS if r["list"] == lst]
    res = {n: sl_screen(n, recs) for n in NAMES + [controls[lst]]}
    scr[lst] = {k: [{x: h[x] for x in ("id", "name", "programme", "score", "why")} for h in v] for k, v in res.items()}
    if not res[controls[lst]]:
        raise SystemExit(f"Đối chứng dương thất bại: {lst}")
    m = sl_meta[lst]
    sl_claims.append(b._base(entity=BX, statement=f"Sàng lọc {m['title']} (ngày tạo {m['generated'][:10]}): "
                             + "; ".join(f"{n}: {len(res[n])} kết quả" for n in NAMES)
                             + f". Đối chứng dương '{controls[lst]}': {len(res[controls[lst]])} kết quả",
                             value=str(sum(len(res[n]) for n in NAMES)), unit="kết quả", period=f"Danh sách ngày {m['generated'][:10]}",
                             source_url=m["url"], source_title=m["title"], source_tier="A", language="en",
                             accessed_at=m["accessed_at"], evidence_path="evidence/sanctions.json", collected_via="document",
                             status="VERIFIED", confidence="high", topic="dd.sanctions",
                             notes="Tên tiếng Trung không tra được (danh sách dùng chữ Latin); tên người dùng phiên âm pinyin."))
(HERE / "evidence/sanctions.json").write_text(json.dumps(scr, ensure_ascii=False, indent=1), encoding="utf-8")
person_hits = {lst: {n: len(scr[lst][n]) for n in NAMES if scr[lst][n]} for lst in scr}

# --- OFAC (trang tra cứu, có bộ nhớ đệm) ---
OFAC_DIR = HERE / "evidence/ofac"


def ofac_cached(name):
    key = re.sub(r"[^A-Za-z0-9]+", "_", name)[:40]
    meta = OFAC_DIR / f"OFAC-{key}.json"
    if meta.exists():
        return json.loads(meta.read_text(encoding="utf-8"))
    r = ofac_search(name, OFAC_DIR, min_score=90)
    if r:
        meta.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


ofac = {}
for nm in ["ROSNEFT", "Baixin", "Bayshine"]:
    r = ofac_cached(nm)
    if not r:
        continue
    if not verify_quote(r["txt"], r["quote"]):
        raise SystemExit(f"OFAC trích dẫn không khớp: {nm}")
    rows = parse_ofac_rows(Path(r["txt"]).read_text(encoding="utf-8"))
    listed = "" if not rows else " — " + "; ".join(f"{x['name']} ({x['programs']}, điểm {x['score']})" for x in rows[:5])
    ofac[nm] = b._base(entity="Đối chứng dương" if nm == "ROSNEFT" else BX,
                       statement=f"Tra OFAC Sanctions List Search tên '{nm}' (ngưỡng khớp {r['min_score']}): {r['hits']} kết quả{listed}",
                       value=str(r["hits"]), unit="kết quả", period=f"Tra cứu {r['accessed_at'][:10]}", source_url=r["url"],
                       source_title="U.S. Treasury OFAC — Sanctions List Search", source_tier="A", language="en",
                       accessed_at=r["accessed_at"], evidence_path=str(Path(r["png"]).relative_to(HERE)), collected_via="capture",
                       status="VERIFIED", confidence="high", topic="dd.sanctions",
                       notes="Phép thử đối chứng dương." if nm == "ROSNEFT" else "")
if "ROSNEFT" not in ofac or ofac_cached("ROSNEFT")["hits"] == 0:
    raise SystemExit("OFAC: đối chứng dương thất bại hoặc không tra được")

# --- Nhận định ---
a1 = b.analysis(BX, "'Bái Xin' khớp nhất với 佰信集团 (Bǎixìn, đồng âm 百信): đã có pháp nhân/chi nhánh tại Việt Nam năm 2025. Bản chất là DN DỊCH VỤ tư vấn – hỗ trợ DN Trung Quốc ra nước ngoài, không phải nhà đầu tư sản xuất có nhà máy",
                f"{c1};{c7};{c8};{s3}", conf="medium", topic="co.business")
a2 = b.analysis(BX, "'13 năm' (tính đến 2025) khớp với mốc 2012 của 深圳佰信集团 → nhiều khả năng cùng một tập đoàn; chưa có giấy tờ đăng ký xác nhận",
                f"{c7};{s1}", conf="medium", topic="co.founded")
a3 = b.analysis(BV, "Lệch thời gian: khai trương 26/6/2025 nhưng Bayshine (Việt Nam) có ngày hoạt động 23/10/2025 → có thể khai trương trước khi có GCN ĐKDN, hoặc là pháp nhân khác; cần tra Cổng ĐKDN",
                f"{c1};{m1}", conf="low", topic="co.id")
a4 = b.analysis(BX, "Không có trên UN/EU/UK và OFAC; đối chứng dương đều có kết quả. Hai kết quả OFAC cho 'Bayshine' là khớp mờ với cá nhân Nga BASHKIN, Aleksandr Davidovich (RUSSIA-EO14024, điểm 90) — khác loại chủ thể, tên, quốc gia → dương tính giả"
                + ("" if not any(person_hits.values()) else " — các khớp với tên người (pinyin phổ biến) cần rà soát thủ công, xem evidence/sanctions.json"),
                ";".join(sl_claims + [ofac[k] for k in ofac]), conf="high", topic="dd.sanctions")
a5 = b.analysis(BX, "Mức tin cậy hồ sơ THẤP: toàn bộ thông tin đến từ bài PR đăng lại và bài tự công bố (hạng C); chưa có nguồn A/B nào. Trước khi hợp tác cần GCN ĐKDN/GCN đầu tư của Bayshine (Việt Nam) và đăng ký kinh doanh của 佰信集团 tại Trung Quốc",
                f"{c1};{s1};{m1};{c10}", conf="high", topic="co.shareholders")
a6 = b.analysis(BX, "Với vai trò đối tác: 佰信 là kênh môi giới đưa DN Trung Quốc vào KCN phía Nam (Tân Đô, UNILAND – Long An) — hữu ích cho xúc tiến đầu tư nhưng KHÔNG phải nguồn vốn FDI trực tiếp",
                f"{c9};{c10};{m2}", conf="medium", topic="co.international")
b.finish()
print("Khớp tên người (cần rà soát):", person_hits)
