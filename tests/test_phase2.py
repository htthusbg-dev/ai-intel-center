import pytest

from aiic.financials import extract, ratios, redflags
from aiic.market import triangulate
from aiic.scoring import score
from aiic.redflags import validate, load_checklist
from aiic.ledger import add_claim
from aiic.intake import create_project
from aiic.profile import build, to_markdown

STATEMENT = """--- page 2 ---
CONSOLIDATED STATEMENT OF PROFIT OR LOSS
REVENUE 4 1,000 800
Cost of sales (700) (560)
Gross profit 300 240
Other income and gains 4 50 10
Research and development expenses (40) (30)
PROFIT BEFORE TAX 5 100 80
PROFIT FOR THE YEAR 80 60
--- page 4 ---
CONSOLIDATED STATEMENT OF FINANCIAL POSITION
NON-CURRENT ASSETS
Equity investments designated at fair value through
other comprehensive income 5 5
Total non-current assets 500 450
CURRENT ASSETS
Inventories 11 200 100
Trade receivables 12 150 100
Cash and cash equivalents 90 80
Total current assets 600 500
CURRENT LIABILITIES
Trade and bills payables 13 400 300
Interest-bearing bank loans and other borrowings 15 50 60
Total current liabilities 700 450
NON-CURRENT LIABILITIES
Interest-bearing bank loans and other borrowings 15 20 –
Total non-current liabilities 100 80
Net assets 300 420
"""


def test_financial_extraction_section_aware():
    it = extract(STATEMENT)
    assert it["revenue"]["cur"] == 1000 and it["cost_of_sales"]["cur"] == -700
    assert it["borrowings_current"]["cur"] == 50 and it["borrowings_non_current"]["prev"] == 0
    assert it["non_current_assets"]["cur"] == 500          # không bị dòng "Equity investments" làm lệch phần
    assert it["equity"]["cur"] == 300
    assert all(v is not None for k, v in it.items() if k not in ("finance_costs", "time_deposits"))


def test_ratios_and_redflags():
    r = ratios(extract(STATEMENT))
    assert r["cur"]["gross_margin"] == pytest.approx(0.3)
    assert r["cur"]["current_ratio"] == pytest.approx(600 / 700)
    flags = {f["code"]: f["result"] for f in redflags(r)}
    assert flags["FR1"] == "FOUND"          # 600/700 < 1
    assert flags["FR3"] == "FOUND"          # tồn kho +100% so với doanh thu +25%
    assert flags["FR5"] == "FOUND"          # 50/100 = 50% thu nhập khác
    assert flags["FR7"] == "NOT_FOUND"      # năm trước 500/450 > 1


def test_missing_items_are_not_checked_not_guessed():
    r = ratios(extract("--- page 1 ---\nCONSOLIDATED STATEMENT OF PROFIT OR LOSS\nREVENUE 100 90\n"))
    flags = {f["code"]: f["result"] for f in redflags(r)}
    assert flags["FR1"] == "NOT_CHECKED" and flags["FR6"] == "NOT_CHECKED"


def test_triangulation_flags_divergence_and_scope():
    t = triangulate([{"claim_id": "C-1", "value": 100, "unit": "tỷ USD", "period": "2025", "scope": "xe du lịch"},
                     {"claim_id": "C-2", "value": 150, "unit": "tỷ USD", "period": "2025", "scope": "toàn thị trường"}])
    assert not t["consistent"] and any("phạm vi" in i for i in t["issues"]) and any("Chênh lệch" in i for i in t["issues"])
    ok = triangulate([{"claim_id": "C-1", "value": 100, "unit": "u", "period": "2025"},
                      {"claim_id": "C-2", "value": 110, "unit": "u", "period": "2025"}])
    assert ok["consistent"]


def test_scoring_excludes_missing_and_requires_basis():
    res = score({"P1": {"score": 4, "based_on": "C-1"}, "P2": {"score": 2, "based_on": "C-2"},
                 "P3": {"score": None, "note": "chưa tra"}, "P4": {"score": 5}})
    assert any("P4" in e and "based_on" in e for e in res["errors"])
    assert any("P5" in e for e in res["errors"])           # thiếu hẳn → phải có note
    assert res["coverage"] < 1 and 2 <= res["weighted"] <= 5


def test_redflag_rules():
    ids = [i["id"] for i in load_checklist()]
    results = {i: {"result": "NOT_CHECKED", "note": "ngoài phạm vi"} for i in ids}
    assert validate(results) == []
    results[ids[0]] = {"result": "NOT_FOUND"}               # thiếu nguồn đã tra
    results[ids[1]] = {"result": "FOUND"}                   # thiếu claim
    assert len(validate(results)) == 2


def test_profile_coverage(tmp_path):
    p = create_project("KCN test", "k", root=tmp_path)
    add_claim(p / "ledger.csv", entity="KCN X", statement="Chủ đầu tư là CTCP Y", source_url="https://a.gov.vn",
              source_tier="A", status="VERIFIED", topic="kcn.developer")
    prof = build(p, "kcn")
    assert 0 < prof["coverage"] < 1 and "Tỷ lệ lấp đầy (kèm thời điểm)" in prof["missing"]
    md = to_markdown(prof)
    assert "[C-0001]" in md and "Không tìm thấy dữ liệu" in md


def test_parse_ofac_rows():
    from aiic.redflags import parse_ofac_rows
    body = ("Lookup Results: 2 Found\nName\tAddress\tType\tProgram(s)\tList\tScore \n"
            "KONGRA-GEL\t \tEntity\tFTO; SDGT\tSDN\t100\nDISPERSORA GAEL, S.A.\tX\tEntity\tSDNTK\tSDN\t93\n* note\n")
    rows = parse_ofac_rows(body)
    assert [r["name"] for r in rows] == ["KONGRA-GEL", "DISPERSORA GAEL, S.A."] and rows[1]["score"] == "93"


def test_business_cards_vision_transcripts():
    """P3-03: ≥ 90% trường đúng trên 10 danh thiếp mẫu (VI/简/繁/EN), văn bản do Claude đọc từ ảnh."""
    import json
    from pathlib import Path
    from aiic.card import parse
    d = Path(__file__).parent / "fixtures" / "cards"
    T = json.loads((d / "truth.json").read_text(encoding="utf-8"))
    V = json.loads((d / "vision_transcripts.json").read_text(encoding="utf-8"))
    tot = ok = 0
    for i, t in enumerate(T, 1):
        p = parse(V[f"card{i:02d}"])
        checks = [p["name"] == t["name"], t["title"] in p["titles"], t["company"] in p["companies"],
                  any(t["phone"] in x for x in p["phones"]), t["email"] in p["emails"],
                  any(t["web"] in w for w in p["websites"])] + ([t["tax"] in p["tax_code_vn"]] if t["tax"] else [])
        tot += len(checks)
        ok += sum(checks)
        assert p["source_tier"] == "C"
    assert ok / tot >= 0.9, f"{ok}/{tot}"


def test_card_tax_code_not_phone():
    from aiic.card import parse
    p = parse("Công ty TNHH A\nTel: 0903456702\nMST: 0109990001")
    assert p["phones"] == ["0903456702"] and p["tax_code_vn"] == ["0109990001"]


def test_legal_names_from_filing():
    from aiic.china import legal_names_from_filing
    r = legal_names_from_filing("Hong Kong Exchanges ...\nChery Automobile Co., Ltd.\n奇瑞汽車股份有限公司\n(Stock Code: 9973)")
    assert r == {"legal_en": "Chery Automobile Co., Ltd.", "legal_zh_hant": "奇瑞汽車股份有限公司",
                 "legal_zh_hans": "奇瑞汽车股份有限公司"}


def test_sanctions_matching_logic():
    from aiic.sanctions import normalize, tokens, screen
    recs = [{"list": "EU", "id": "1", "name": n, "type": "", "programme": "X"} for n in
            ["Saddam Hussein Al-Tikriti", "KONGRA-GEL", "Bank Melli Iran", "中国某某公司"]]
    for r in recs:
        r["norm"] = normalize(r["name"])
        r["tokens"] = set(tokens(r["norm"]))
    assert [h["name"] for h in screen("Saddam Hussein", recs)] == ["Saddam Hussein Al-Tikriti"]   # không bỏ sót
    assert screen("Geleximco", recs) == []
    assert screen("Công ty Cổ phần Ngân hàng Melli", recs) == []                                   # 1/2 từ khóa → không đủ
    assert len(screen("中国某某公司", recs)) == 1


def test_kb_reuse_and_staleness(tmp_path):
    from datetime import datetime, timedelta, timezone
    from aiic.kb import ingest, reuse, stale
    from aiic.ledger import read_ledger, validate_ledger
    db = tmp_path / "kb.sqlite"
    old = create_project("Dự án cũ", "old", root=tmp_path)
    lg = old / "ledger.csv"
    add_claim(lg, entity="Công ty X", statement="Công ty X niêm yết mã ABC", source_url="https://a.gov/x", source_tier="A",
              status="VERIFIED", accessed_at="2026-01-01T09:00:00+07:00")
    add_claim(lg, entity="Công ty X", statement="Doanh thu Công ty X 100 tỷ", value="100", unit="tỷ đồng", period="2025",
              source_url="https://a.gov/y", source_tier="A", status="VERIFIED", accessed_at="2026-01-01T09:00:00+07:00")
    add_claim(lg, entity="Công ty X", statement="Báo B xác nhận", source_url="https://b.vn/z", source_tier="B",
              status="VERIFIED", corroborated_by="C-0001", accessed_at="2026-11-01T09:00:00+07:00")
    add_claim(lg, entity="Công ty X", statement="Nhận định", status="ANALYSIS", based_on="C-0001")
    ingest(old, db)
    now = datetime(2026, 11, 30, tzinfo=timezone(timedelta(hours=7)))
    assert len(stale(db, now)) == 1                                  # chỉ số liệu doanh thu (>180 ngày)
    new = create_project("Dự án mới", "new", root=tmp_path)
    st = reuse("Công ty X", new, db, now)
    assert st == {"copied": 3, "stale": 1, "downgraded": 1, "skipped": 0}   # không chép nhận định
    c = {x.statement: x for x in read_ledger(new / "ledger.csv")}
    assert c["Công ty X niêm yết mã ABC"].status == "VERIFIED"       # hạng A, còn hạn
    assert c["Doanh thu Công ty X 100 tỷ"].status == "UNVERIFIED" and "QUÁ HẠN" in c["Doanh thu Công ty X 100 tỷ"].notes
    assert c["Báo B xác nhận"].status == "UNVERIFIED"                 # đối chứng không đi kèm
    assert validate_ledger(new / "ledger.csv") == {}
    assert reuse("Công ty X", new, db, now)["copied"] == 0            # chạy lại không nhân bản


def test_interim_statement_headers():
    t = ("--- page 30 ---\nINTERIM CONDENSED CONSOLIDATED STATEMENT OF PROFIT OR LOSS\nREVENUE 4 143,280 141,602\n"
         "Cost of sales (120,236) (123,183)\nGross profit 23,044 18,419\nPROFIT FOR THE PERIOD 9,000 8,000\n")
    it = extract(t)
    assert it["revenue"]["cur"] == 143280 and it["net_income"]["cur"] == 9000


def test_interim_days_and_growth_guard():
    t = ("--- page 1 ---\nINTERIM CONDENSED CONSOLIDATED STATEMENT OF PROFIT OR LOSS\nREVENUE 4 1,000 900\nCost of sales (730) (700)\n"
         "--- page 2 ---\nCURRENT ASSETS\nInventories 11 400 100\nTotal current assets 600 500\nCURRENT LIABILITIES\n"
         "Trade and bills payables 13 365 300\nTotal current liabilities 500 450\n")
    r = ratios(extract(t), days=182, interim=True)
    assert abs(r["cur"]["dpo_days"] - 182 * 365 / 730) < 0.01                       # 91 ngày, không phải 182
    assert {f["code"]: f["result"] for f in redflags(r)}["FR3"] == "NOT_CHECKED"   # kỳ lệch → không kết luận
