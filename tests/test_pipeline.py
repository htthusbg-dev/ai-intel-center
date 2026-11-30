import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiic.intake import classify_domains, detect_input_types, create_project  # noqa: E402
from aiic.ledger import add_claim  # noqa: E402
from aiic.qa import run_qa  # noqa: E402
from aiic.export import export  # noqa: E402


# --- P1-01: nhận diện yêu cầu (tiêu chí ≥ 9/10) ---
CASES = [
    ("Nghiên cứu Công ty CP Vinamilk", "company"),
    ("https://www.geleximco.vn", None),
    ("Phân tích báo cáo tài chính Hòa Phát 2025", "finance"),
    ("Thẩm định nhà đầu tư Foxconn", "investor_dd"),
    ("Khu công nghiệp VSIP Bắc Ninh", "industrial_park"),
    ("Dòng vốn FDI vào Hưng Yên", "fdi"),
    ("Đánh giá đối tác liên doanh với Geleximco", "partner"),
    ("奇瑞汽车股份有限公司", "china"),
    ("Thị trường ô tô điện Việt Nam", "industry"),
    ("Tập đoàn Chery khai trương nhà máy với Geleximco", "china"),
]


def test_domain_classification_accuracy():
    ok = 0
    for text, expected in CASES:
        if expected is None:
            ok += "website" in detect_input_types(text)
        else:
            ok += expected in classify_domains(text)
    assert ok >= 9, ok


def test_detects_tax_code_and_cjk():
    assert any("mã số thuế" in t for t in detect_input_types("MST 0100100079"))
    assert "tên tiếng Trung" in detect_input_types("奇瑞")


# --- P1-04: QA phải bắt được ≥4/5 lỗi cài sẵn ---
def _project(tmp_path):
    p = create_project("Test company", "t", root=tmp_path)
    lg = p / "ledger.csv"
    add_claim(lg, entity="X", statement="Vốn 319 triệu USD", value="319", unit="triệu USD", period="2025",
              source_url="https://a.gov.vn/x", source_tier="A", status="VERIFIED", confidence="high")
    add_claim(lg, entity="X", statement="Vốn 800 triệu USD", value="800", unit="triệu USD", period="2024",
              source_url="https://news.vn/y", source_tier="B", status="UNVERIFIED",
              notes="MÂU THUẪN với C-0001")
    add_claim(lg, entity="X", statement="Quy mô vừa", status="ANALYSIS", based_on="C-0001")
    return p


def test_clean_report_passes(tmp_path):
    p = _project(tmp_path)
    (p / "report.md").write_text(
        "# Báo cáo X\n\n## Tóm tắt\n- Vốn đầu tư 319 triệu USD [C-0001]\n"
        "- Tin cũ nêu 800 triệu USD [C-0002]\n- 💡 Dự án quy mô vừa [C-0003]\n", encoding="utf-8")
    r = run_qa(p)
    assert r["passed"], r["issues"]
    out = export(p)
    for k in ("docx", "xlsx", "pptx"):
        assert out[k].exists() and out[k].stat().st_size > 0


def test_planted_errors_are_caught(tmp_path):
    p = _project(tmp_path)
    (p / "report.md").write_text(
        "# Báo cáo X\n\n## Tóm tắt\n"
        "- Vốn đầu tư 319 triệu USD [C-0001]\n"
        "- Công suất 120.000 xe/năm\n"              # lỗi 1: số không nguồn
        "- Diện tích 38 ha [C-0099]\n"              # lỗi 2: claim không tồn tại
        "- 💡 Đây là dự án chiến lược\n"            # lỗi 3: nhận định không căn cứ
        "- Dự án quy mô vừa [C-0003]\n",            # lỗi 4: claim ANALYSIS không gắn 💡
        encoding="utf-8")                           # lỗi 5: giấu mâu thuẫn C-0002
    r = run_qa(p)
    types = {x["type"] for x in r["issues"]}
    caught = len(types & {"orphan-number", "dangling", "analysis-no-basis",
                          "analysis-unlabelled", "conflict-hidden"})
    assert not r["passed"] and caught >= 4, types


def test_export_blocked_when_qa_fails(tmp_path):
    p = _project(tmp_path)
    (p / "report.md").write_text("# X\n- Doanh thu 5 tỷ\n", encoding="utf-8")
    try:
        export(p, formats=("docx",))
        assert False, "phải bị chặn"
    except SystemExit:
        pass
    assert export(p, formats=("docx",), draft=True)["docx"].exists()


def test_internal_codes_are_not_numbers(tmp_path):
    p = _project(tmp_path)
    (p / "report.md").write_text("# X\n- Mục RF04 và P2-02 chưa tra\n- Vốn 319 triệu USD [C-0001]\n"
                                 "- Tin cũ 800 [C-0002]\n- 💡 vừa [C-0003]\n- Doanh thu 5 tỷ\n", encoding="utf-8")
    r = run_qa(p)
    assert [x["type"] for x in r["issues"]] == ["orphan-number"] and "5 tỷ" in r["issues"][0]["msg"]
