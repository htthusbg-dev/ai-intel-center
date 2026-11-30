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
