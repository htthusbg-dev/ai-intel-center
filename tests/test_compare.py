"""Chép claim giữa các hồ sơ: phụ thuộc đệ quy, xác nhận chéo hai chiều, đổi mã trong ghi chú."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from aiic import compare  # noqa: E402
from aiic.ledger import add_claim, read_ledger, update_claim  # noqa: E402

SRC = dict(source_url="https://example.vn/a", source_title="A", source_tier="B", language="vi", collected_via="capture")


def test_import_with_mutual_corroboration_and_analysis(tmp_path, monkeypatch):
    proj = tmp_path / "projects" / "p1"
    proj.mkdir(parents=True)
    src = proj / "ledger.csv"
    add_claim(src, entity="X", statement="số 1", **SRC)                                   # C-0001
    add_claim(src, entity="X", statement="số 1 (báo khác)", status="VERIFIED", corroborated_by="C-0001", **SRC)  # C-0002
    update_claim(src, "C-0001", status="VERIFIED", corroborated_by="C-0002", notes="MÂU THUẪN với C-0003")
    add_claim(src, entity="X", statement="số khác", **SRC)                                # C-0003
    add_claim(src, entity="X", statement="nhận định", status="ANALYSIS", based_on="C-0002")  # C-0004
    monkeypatch.setattr(compare, "ROOT", tmp_path)

    dst = tmp_path / "dst.csv"
    add_claim(dst, entity="Y", statement="có sẵn", **SRC)                                 # C-0001 ở đích
    cache: dict = {}
    m = compare.import_claims(dst, "p1", ["C-0004"], cache)
    compare.finalize_notes(dst, cache)
    out = {c.claim_id: c for c in read_ledger(dst)}
    a = out[m["C-0004"]]
    assert a.status == "ANALYSIS" and a.based_on == cache["p1"]["C-0002"]
    c1, c2 = out[cache["p1"]["C-0001"]], out[cache["p1"]["C-0002"]]
    assert c1.corroborated_by == c2.claim_id and c2.corroborated_by == c1.claim_id
    assert "C-0003 (hồ sơ p1)" in c1.notes and c1.notes.startswith("Chép từ p1 C-0001.")
    assert len(out) == 4  # 1 có sẵn + C-0004, C-0002, C-0001
