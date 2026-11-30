"""Sổ bằng chứng — So sánh nhà đầu tư / đối tác: Chery, Geleximco, KBC, 佰信 (Baixin). 30/11/2026.

Chép claim từ 4 hồ sơ đã nghiệm thu (không thu thập mới), chấm điểm theo khung đối tác, lập khuyến nghị.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aiic.build import Builder  # noqa: E402
from aiic.compare import finalize_notes, import_claims  # noqa: E402
from aiic.scoring import score  # noqa: E402

b = Builder(HERE)
cache: dict = {}
KBC = import_claims(b.lg, "20261130-kbc", ["C-0001", "C-0003", "C-0004", "C-0005", "C-0012", "C-0014", "C-0015", "C-0016",
                                            "C-0017", "C-0020", "C-0021", "C-0022", "C-0025", "C-0029", "C-0031", "C-0032",
                                            "C-0033", "C-0035"], cache)
CH = import_claims(b.lg, "20261130-chery-dd", ["C-0010", "C-0011", "C-0013", "C-0014", "C-0018", "C-0040", "C-0044", "C-0057",
                                                "C-0058", "C-0060", "C-0061", "C-0062", "C-0063", "C-0064"], cache)
GX = import_claims(b.lg, "20261129-chery-geleximco", ["C-0001", "C-0003", "C-0013", "C-0014", "C-0021", "C-0038", "C-0040",
                                                       "C-0041", "C-0042", "C-0044", "C-0048", "C-0049", "C-0069", "C-0073",
                                                       "C-0076"], cache)
BX = import_claims(b.lg, "20261130-baixin", ["C-0001", "C-0007", "C-0009", "C-0010", "C-0015", "C-0016", "C-0023", "C-0026",
                                              "C-0027", "C-0028"], cache)
finalize_notes(b.lg, cache)
b.n = len(open(b.lg, encoding="utf-8").read().strip().splitlines()) - 1

j = ";".join
E_CH, E_GX, E_KBC, E_BX = ("Chery Automobile (奇瑞汽车)", "Tập đoàn Geleximco", "KBC — Tổng Công ty Phát triển Đô thị Kinh Bắc",
                           "佰信集团 (Baixin) / Bayshine Vietnam")

# --- Chấm điểm theo khung đối tác (config/scoring/partner.yaml) ---
NA_P3 = "Mới tra danh sách trừng phạt; chưa tra kiện tụng, vi phạm, thuế"
NA_P7 = "Chưa phân tích rủi ro chính sách"
inputs = {
    E_CH: {"P1": {"score": 3, "based_on": j([CH["C-0062"], CH["C-0058"], CH["C-0060"], CH["C-0061"]]),
                  "rationale": "Tiền ròng lớn; lợi nhuận 6T/2026 giảm, phụ thuộc thu nhập khác và vốn nhà cung cấp"},
           "P2": {"score": 4, "based_on": j([CH["C-0057"], GX["C-0001"]]),
                  "rationale": "12 cơ sở sản xuất (3 ở nước ngoài); nhà máy GEL-O&J đã khánh thành"},
           "P3": {"score": None, "note": NA_P3},
           "P4": {"score": 4, "based_on": j([CH["C-0014"], CH["C-0018"]]), "rationale": "Hơn một nửa doanh thu 2025 ngoài Trung Quốc"},
           "P5": {"score": 3, "based_on": CH["C-0062"], "rationale": "R&D 4,7% doanh thu"},
           "P6": {"score": 4, "based_on": j([CH["C-0010"], CH["C-0011"], CH["C-0063"]]),
                  "rationale": "Niêm yết HKEX, BCTC kiểm toán; không công bố riêng dự án Việt Nam"},
           "P7": {"score": None, "note": NA_P7 + " (thuế quan với xe Trung Quốc)"}},
    E_GX: {"P1": {"score": None, "note": "Chỉ có lợi nhuận 2022 và tổng tài sản không rõ kỳ — không đủ để chấm"},
           "P2": {"score": 4, "based_on": j([GX["C-0021"], GX["C-0001"]]),
                  "rationale": "Chủ đầu tư KCN Hưng Phú (200 ha); liên doanh nhà máy ô tô đã khánh thành"},
           "P3": {"score": None, "note": NA_P3},
           "P4": {"score": 4, "based_on": j([GX["C-0048"], GX["C-0014"]]),
                  "rationale": "Vừa có KCN vừa có liên doanh với nhà sản xuất nước ngoài"},
           "P5": {"score": None, "note": "Không áp dụng (vai trò đối tác hạ tầng và liên doanh)"},
           "P6": {"score": 2, "based_on": GX["C-0049"], "rationale": "Thông tin tài chính công khai mỏng và cũ"},
           "P7": {"score": None, "note": NA_P7}},
    E_KBC: {"P1": {"score": 2, "based_on": j([KBC["C-0031"], KBC["C-0032"], KBC["C-0021"]]),
                   "rationale": "Vốn chủ lớn nhưng nợ ròng/EBITDA 7 lần, dòng tiền tự do âm mạnh"},
            "P2": {"score": 4, "based_on": j([KBC["C-0003"], KBC["C-0004"]]),
                   "rationale": "Quỹ đất KCN hơn 6.400 ha; bàn giao khoảng 123 ha năm 2025"},
            "P3": {"score": None, "note": NA_P3},
            "P4": {"score": 3, "based_on": KBC["C-0005"], "rationale": "Đã có công ty con tại Quảng Trị nhưng chưa có dự án cụ thể"},
            "P5": {"score": None, "note": "Không áp dụng (nhà phát triển hạ tầng)"},
            "P6": {"score": 3, "based_on": j([KBC["C-0029"], KBC["C-0033"]]),
                   "rationale": "Niêm yết HOSE nhưng 3 con số lợi nhuận khác nhau; 6 năm liền không đạt kế hoạch"},
            "P7": {"score": None, "note": NA_P7}},
    E_BX: {"P1": {"score": None, "note": "Không tìm thấy dữ liệu tài chính"},
           "P2": {"score": 2, "based_on": j([BX["C-0007"], BX["C-0001"]]),
                  "rationale": "Dịch vụ thương mại 13 năm; chi nhánh Việt Nam mới từ 06/2025"},
           "P3": {"score": None, "note": NA_P3},
           "P4": {"score": 3, "based_on": j([BX["C-0010"], BX["C-0016"]]),
                  "rationale": "Đã liên kết với KCN Tân Đô, UNILAND (Long An) để đưa DN Trung Quốc vào"},
           "P5": {"score": None, "note": "Không áp dụng (doanh nghiệp dịch vụ)"},
           "P6": {"score": 1, "based_on": BX["C-0027"], "rationale": "Chỉ có nguồn hạng C (bài PR, tự công bố)"},
           "P7": {"score": None, "note": NA_P7}},
}
SC = {}
for ent, inp in inputs.items():
    r = score(inp)
    if r["errors"]:
        raise SystemExit(f"{ent}: {r['errors']}")
    basis = j(sorted({x for v in inp.values() if v.get("based_on") for x in v["based_on"].split(";")}))
    cid = b.analysis(ent, f"Điểm đối tác {r['weighted']:.2f}/5 trên {r['coverage']:.0%} trọng số có dữ liệu".replace(".", ","),
                     basis, conf="medium" if r["coverage"] >= 0.6 else "low", topic="partner.score",
                     notes="Khung config/scoring/partner.yaml; tiêu chí thiếu dữ liệu bị loại khỏi mẫu số.")
    SC[ent] = {"claim": cid, "weighted": r["weighted"], "coverage": r["coverage"], "inputs": inp}
(HERE / "scoring.json").write_text(json.dumps(SC, ensure_ascii=False, indent=1), encoding="utf-8")

# --- Khuyến nghị theo đối tượng (cho 3 mục đích: xúc tiến đầu tư, tư vấn DN nước ngoài, đối tác) ---
R = {}
R["CH"] = b.analysis(E_CH, "Chery: nhà đầu tư sản xuất mạnh nhất về tài chính và năng lực triển khai trong 4 đối tượng — ưu tiên xúc tiến; "
                     "khi đàm phán cần cam kết tiến độ (GĐ1 GEL-O&J chậm khoảng 3 quý) và điều khoản thanh toán cho nhà cung cấp nội địa (Chery trả người bán khoảng 220 ngày)",
                     j([SC[E_CH]["claim"], GX["C-0044"], CH["C-0061"]]), conf="medium", topic="partner.recommendation")
R["GX"] = b.analysis(E_GX, "Geleximco: đối tác nội địa phù hợp cho mô hình 'KCN + liên doanh sản xuất' — trước khi hợp tác cần BCTC kiểm toán gần nhất "
                     "và cơ cấu sở hữu liên doanh, vì dữ liệu tài chính công khai chỉ đến 2022",
                     j([SC[E_GX]["claim"], GX["C-0048"], GX["C-0049"]]), conf="medium", topic="partner.recommendation")
R["KBC"] = b.analysis(E_KBC, "KBC: nhà phát triển KCN có quỹ đất lớn nhưng đang dùng đòn bẩy cao — nếu đề xuất dự án KCN tại Quảng Trị, "
                      "tỉnh nên yêu cầu chứng minh vốn chủ sở hữu tham gia dự án, tiến độ góp vốn và phương án tài chính; chiết khấu kế hoạch lợi nhuận",
                      j([SC[E_KBC]["claim"], KBC["C-0031"], KBC["C-0032"], KBC["C-0033"], KBC["C-0005"]]), conf="medium",
                      topic="partner.recommendation")
R["BX"] = b.analysis(E_BX, "佰信 (Baixin): dùng làm kênh tiếp cận DN Trung Quốc vừa và nhỏ (môi giới), không tính là nhà đầu tư FDI; "
                     "chỉ ký thỏa thuận hợp tác sau khi xác minh pháp nhân Bayshine (Việt Nam) trên Cổng ĐKDN",
                     j([SC[E_BX]["claim"], BX["C-0028"], BX["C-0027"], BX["C-0015"]]), conf="medium", topic="partner.recommendation")
R["ALL"] = b.analysis("So sánh 4 đối tượng", "Điểm đối tác chỉ so được giữa các đối tượng cùng vai trò và có độ phủ dữ liệu tương đương: "
                      "Chery (75%) có độ phủ cao nhất; Geleximco và Baixin dưới 50% nên điểm chỉ mang tính tham khảo",
                      j(SC[e]["claim"] for e in SC), conf="high", topic="partner.score")
(HERE / "recs.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
b.finish()
print(json.dumps({e: (round(v["weighted"], 2), f"{v['coverage']:.0%}", v["claim"]) for e, v in SC.items()}, ensure_ascii=False))
print(json.dumps(R), json.dumps({"KBC": KBC, "CH": CH, "GX": GX, "BX": BX}))
