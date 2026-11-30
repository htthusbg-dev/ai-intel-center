import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiic.ledger import Claim, validate_row, write_ledger, validate_ledger  # noqa: E402

NOW = "2026-11-29T10:00:00+07:00"


def fact(**kw):
    base = dict(claim_id="C-1", entity="X", statement="Vốn đầu tư", value="319",
                unit="triệu USD", period="2025-2029", source_url="https://example.gov.vn/a",
                source_tier="A", accessed_at=NOW, status="VERIFIED")
    base.update(kw)
    return Claim(**base)


def test_valid_tier_a_fact():
    assert validate_row(fact()) == []


def test_fact_without_source_is_rejected():
    errs = validate_row(fact(source_url=""))
    assert any("source_url" in e for e in errs)


def test_number_without_period_is_rejected():
    assert any("period" in e for e in validate_row(fact(period="")))


def test_verified_from_single_b_source_is_rejected():
    assert any("VERIFIED" in e for e in validate_row(fact(source_tier="B")))


def test_verified_from_two_b_sources_ok():
    assert validate_row(fact(source_tier="B", corroborated_by="C-2")) == []


def test_analysis_needs_basis():
    c = Claim(claim_id="C-9", entity="X", statement="Nhận định", status="ANALYSIS")
    assert any("based_on" in e for e in validate_row(c))
    c.based_on = "C-1"
    assert validate_row(c) == []


def test_ledger_roundtrip_and_dangling_reference(tmp_path):
    p = tmp_path / "ledger.csv"
    write_ledger(p, [fact(), Claim(claim_id="C-9", entity="X", statement="n",
                                    status="ANALYSIS", based_on="C-404")])
    rep = validate_ledger(p)
    assert "C-1" not in rep
    assert any("C-404" in e for e in rep["C-9"])


def test_websearch_summary_cannot_be_verified():
    assert any("tìm kiếm" in e for e in validate_row(fact(collected_via="websearch")))


def test_corroboration_is_two_way(tmp_path):
    from aiic.ledger import propagate_corroboration, read_ledger
    p = tmp_path / "l.csv"
    a = fact(claim_id="C-1", source_tier="B", status="UNVERIFIED", collected_via="capture")
    b = fact(claim_id="C-2", source_tier="B", status="VERIFIED", corroborated_by="C-1", collected_via="capture")
    s = fact(claim_id="C-3", source_tier="B", status="UNVERIFIED", collected_via="websearch")
    v = fact(claim_id="C-4", source_tier="B", status="VERIFIED", corroborated_by="C-3", collected_via="capture")
    write_ledger(p, [a, b, s, v])
    assert propagate_corroboration(p) == 1
    st = {c.claim_id: c.status for c in read_ledger(p)}
    assert st["C-1"] == "VERIFIED" and st["C-3"] == "UNVERIFIED"


def test_verify_quote_unicode_normalization(tmp_path):
    from aiic.evidence import verify_quote
    p = tmp_path / "page.txt"
    p.write_text("tính đến hết tháng 11", encoding="utf-8")   # dạng tổ hợp
    assert verify_quote(p, "tính đến hết tháng 11")                       # dạng dựng sẵn
    assert not verify_quote(p, "tính đến hết tháng 12")
