"""Sổ bằng chứng — Ca 2: Thẩm định nhà đầu tư Chery (30/11/2026).

Bước 1 (đã chạy một lần): `python -m aiic.kb reuse "Chery" projects/20261130-chery-dd` — chép 39 claim từ kho tri thức.
Bước 2 (tệp này): bổ sung báo cáo giữa niên độ 2026 (HKEX, hạng A), cờ đỏ, checklist, chấm điểm.
Chạy lại an toàn: giữ nguyên 39 claim tái sử dụng, dựng lại phần bổ sung.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aiic.build import Builder  # noqa: E402
from aiic.financials import extract, ratios, redflags  # noqa: E402
from aiic.ledger import read_ledger, write_ledger  # noqa: E402
from aiic.redflags import validate as rf_validate, to_markdown as rf_md  # noqa: E402
from aiic.scoring import score, to_markdown as sc_md  # noqa: E402

LG = HERE / "ledger.csv"
REUSED = 39
write_ledger(LG, [c for c in read_ledger(LG) if int(c.claim_id[2:]) <= REUSED])   # bỏ phần bổ sung cũ
b = Builder(HERE, reset=False)

DOCS = HERE / "evidence" / "docs"
DOCS.mkdir(parents=True, exist_ok=True)
src = ROOT / "projects/20261129-chery-geleximco/evidence/docs"
for f in ("2026090701305.pdf", "2026090701305.txt"):
    if not (DOCS / f).exists():
        shutil.copy(src / f, DOCS / f)
IR_TXT, IR_URL = DOCS / "2026090701305.txt", "https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0907/2026090701305.pdf"
IR = "HKEXnews — Chery Automobile 2026 Interim Report (07/09/2026)"
CH = "Chery Automobile (奇瑞汽车)"

items = extract(IR_TXT.read_text(encoding="utf-8"))
r = ratios(items, days=182, interim=True)
LABEL = {"revenue": "Doanh thu", "gross_profit": "Lợi nhuận gộp", "other_income": "Thu nhập khác và lãi",
         "profit_before_tax": "Lợi nhuận trước thuế", "net_income": "Lợi nhuận kỳ", "cost_of_sales": "Giá vốn",
         "rnd": "Chi phí R&D", "trade_payables": "Phải trả người bán và hối phiếu", "current_assets": "Tài sản ngắn hạn",
         "current_liabilities": "Nợ ngắn hạn", "non_current_liabilities": "Nợ dài hạn", "equity": "Vốn chủ sở hữu",
         "cash": "Tiền và tương đương tiền", "time_deposits": "Tiền gửi có kỳ hạn", "inventories": "Hàng tồn kho",
         "borrowings_current": "Vay ngắn hạn", "borrowings_non_current": "Vay dài hạn"}
PL = {"revenue", "gross_profit", "other_income", "profit_before_tax", "net_income", "cost_of_sales", "rnd"}
ic = {}
for k, vi in LABEL.items():
    it = items.get(k)
    if not it:
        continue
    per, cmp_ = ("6T/2026", "6T/2025") if k in PL else ("30/06/2026", "31/12/2025")
    ic[k] = b.doc(IR_TXT, IR_URL, IR, CH, f"{vi} {per}: {it['cur']:,.0f} triệu NDT ({cmp_}: {it['prev']:,.0f})".replace(",", "."),
                  it["line"], tier="A", language="en", value=str(it["cur"]), unit="triệu NDT", period=per, confidence="high",
                  topic="co.financials")
base = ic.get("revenue")
pb = b.doc(IR_TXT, IR_URL, IR, CH, "Đến 30/06/2026 Chery vận hành 12 cơ sở sản xuất lớn trên thế giới, trong đó 3 cơ sở ở nước ngoài",
           "As at 30 June 2026, Chery operated 12 major production bases worldwide, including 3 overseas bases", tier="A",
           language="en", value="12", unit="cơ sở", period="30/06/2026", confidence="high", topic="co.international")
g = lambda k: items[k]["cur"]  # noqa: E731
gp = lambda k: items[k]["prev"]  # noqa: E731
a_trend = b.analysis(CH, f"Nửa đầu 2026: doanh thu tăng {g('revenue') / gp('revenue') - 1:.1%}, biên gộp lên {r['cur']['gross_margin']:.1%} (cùng kỳ {gp('gross_profit') / gp('revenue'):.1%}), nhưng lợi nhuận kỳ giảm {1 - g('net_income') / gp('net_income'):.1%} vì thu nhập khác giảm và R&D tăng".replace(".", ","),
                     ";".join(ic[k] for k in ("revenue", "gross_profit", "net_income", "other_income", "rnd")), conf="high")
flags = {f["code"]: f for f in redflags(r)}
FT = {"FR4": f"Nợ phải trả gấp {r['cur']['liabilities_to_equity']:.1f} lần vốn chủ (30/06/2026), chủ yếu phải trả người bán; vay có lãi chỉ {r['cur']['debt_to_equity']:.2f} lần vốn chủ",
      "FR5": f"Thu nhập khác và lãi chiếm {r['cur']['other_income_to_pbt']:.0%} lợi nhuận trước thuế 6T/2026 (cả năm 2025: 49%)",
      "FR6": f"Số ngày phải trả người bán khoảng {r['cur']['dpo_days']:.0f} ngày (quy đổi theo kỳ 182 ngày), tăng so với khoảng 155 ngày năm 2025 — phụ thuộc vốn nhà cung cấp ngày càng lớn"}
flag_claims = []
for code, txt in FT.items():
    if flags[code]["result"] == "FOUND":
        flag_claims.append(b.analysis(CH, f"🚩 {code} {flags[code]['desc']}: {txt}".replace(".", ","),
                                      ";".join(ic[k] for k in flags[code]["items"] if k in ic), conf="high",
                                      notes="aiic.financials, báo cáo giữa niên độ: days=182, interim=True (FR2, FR3 không kết luận do kỳ so sánh lệch)."))
a_cash = b.analysis(CH, f"Điểm mạnh: tiền và tiền gửi vượt vay có lãi khoảng {r['cur']['net_cash']:,.0f}".replace(",", ".")
                    + f" triệu NDT (30/06/2026); R&D {r['cur']['rnd_to_revenue']:.1%} doanh thu".replace(".", ","),
                    ";".join(ic[k] for k in ("cash", "time_deposits", "borrowings_current", "borrowings_non_current", "rnd", "revenue") if k in ic),
                    conf="high")
a_disc = b.analysis(CH, "Dự án Việt Nam (GEL-O&J) không được công bố riêng trong báo cáo năm 2025 — thông tin về cam kết vốn của Chery ở Việt Nam phải lấy từ phía Việt Nam (GCN đầu tư, liên doanh)",
                    "C-0001;C-0002;C-0009", conf="high")
a_scr = b.analysis(CH, "Không có kết quả trên OFAC, UN, EU, UK cho Chery Automobile, Omoda Jaecoo, 奇瑞汽车/奇瑞汽車 (có đối chứng dương); 4 kết quả OFAC của chuỗi 'GEL-O&J' đã được rà soát là dương tính giả",
                   "C-0034;C-0035;C-0036;C-0037;C-0038;C-0039", conf="high")

RF = {
    "RF01": {"result": "NOT_CHECKED", "note": "Cổ đông lớn của Chery (có vốn nhà nước theo The Investor) chưa trích từ báo cáo năm."},
    "RF02": {"result": "NOT_CHECKED", "note": "Chưa tra cơ sở dữ liệu kiện tụng TQ (cần nguồn trả phí/đăng nhập)."},
    "RF03": {"result": "NOT_FOUND", "based_on": a_scr, "sources_checked": "OFAC (30/11/2026), UN, EU, UK (tệp gốc 26–29/11/2026), có đối chứng dương"},
    "RF04": {"result": "NOT_CHECKED", "note": "Ngoài phạm vi."},
    "RF05": {"result": "NOT_CHECKED", "note": "Ngoài phạm vi."},
    "RF06": {"result": "NOT_CHECKED", "note": "Tiến độ GEL-O&J đã phân tích ở hồ sơ 20261129-chery-geleximco (chậm khoảng 3 quý)."},
    "RF07": {"result": "FOUND", "based_on": "C-0021;C-0014"},
    "RF08": {"result": "NOT_CHECKED", "note": "Ngoài phạm vi."},
    "RF09": {"result": "NOT_CHECKED", "note": "Chưa rà soát truyền thông."},
    "RF10": {"result": "FOUND", "based_on": ";".join(flag_claims)},
}
assert not rf_validate(RF)
(HERE / "redflags.json").write_text(json.dumps(RF, ensure_ascii=False, indent=1), encoding="utf-8")
SC = {
    "P1": {"score": 3, "based_on": f"{a_cash};{a_trend};{';'.join(flag_claims)}",
           "rationale": "Tiền ròng lớn nhưng lợi nhuận 6T/2026 giảm, phụ thuộc thu nhập khác và vốn nhà cung cấp ngày càng lớn"},
    "P2": {"score": 4, "based_on": f"{pb};C-0018", "rationale": "12 cơ sở sản xuất, 3 ở nước ngoài; dòng Omoda & Jaecoo chuyên thị trường quốc tế"},
    "P3": {"score": None, "note": "Đã tra trừng phạt (sạch) nhưng chưa tra kiện tụng, tuân thủ"},
    "P4": {"score": 4, "based_on": "C-0014;C-0018", "rationale": "Hơn một nửa doanh thu 2025 ngoài TQ"},
    "P5": {"score": 3, "based_on": f"{a_cash}", "rationale": "R&D 4,7% doanh thu 6T/2026; chưa đánh giá sâu công nghệ"},
    "P6": {"score": 4, "based_on": f"C-0010;C-0011;{a_disc}", "rationale": "Niêm yết HKEX, BCTC kiểm toán; nhưng không công bố riêng dự án Việt Nam"},
    "P7": {"score": None, "note": "Chưa phân tích rủi ro chính sách thương mại, thuế quan với xe Trung Quốc"},
}
res = score(SC)
assert not res["errors"], res["errors"]
(HERE / "scoring.json").write_text(json.dumps(SC, ensure_ascii=False, indent=1), encoding="utf-8")
b.analysis(CH, f"Điểm đối tác Chery (cập nhật 11/2026): {res['weighted']:.2f}/5 trên {res['coverage']:.0%} trọng số có dữ liệu".replace(".", ","),
           ";".join(sorted({x for v in SC.values() if v.get('based_on') for x in v['based_on'].split(';')})), conf="medium",
           notes="Điểm là nhận định; kết luận cuối cùng thuộc chủ dự án.")
b.finish()
(HERE / "tables.md").write_text(rf_md(RF) + "\n\n" + sc_md(res), encoding="utf-8")
