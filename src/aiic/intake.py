"""SK-01 research-intake: nhận diện loại đầu vào + loại nghiệp vụ, tạo thư mục nhiệm vụ.

Dùng:  python -m aiic.intake "<yêu cầu>" [--slug ten-ngan]
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VN_TZ = timezone(timedelta(hours=7))

# 8 loại nghiệp vụ (mục II của đề bài) → agent phụ trách
DOMAINS = {
    "company": ("Nghiên cứu doanh nghiệp", "AG-02",
                ["công ty", "doanh nghiệp", "tập đoàn", "company", "group", "公司", "集团", "集團", "corp", "jsc", "ltd"]),
    "industry": ("Nghiên cứu ngành & thị trường", "AG-03",
                 ["ngành", "thị trường", "lĩnh vực", "industry", "market", "sector", "行业", "行業", "市场", "市場"]),
    "finance": ("Phân tích tài chính", "AG-04",
                ["tài chính", "bctc", "báo cáo tài chính", "doanh thu", "lợi nhuận", "financial", "revenue", "财务", "財務", "年报", "年報"]),
    "investor_dd": ("Thẩm định nhà đầu tư", "AG-05",
                    ["nhà đầu tư", "thẩm định", "due diligence", "investor", "投资者", "投資者", "尽调", "盡調"]),
    "industrial_park": ("Nghiên cứu khu công nghiệp", "AG-06",
                        ["khu công nghiệp", "kcn", "khu kinh tế", "industrial park", "industrial zone", "工业园", "工業園", "产业园", "產業園"]),
    "fdi": ("FDI & xúc tiến đầu tư", "AG-07",
            ["fdi", "đầu tư nước ngoài", "xúc tiến", "nhà máy", "dự án", "foreign investment", "factory", "plant", "外资", "外資", "投资", "投資", "工厂", "工廠"]),
    "partner": ("Đánh giá đối tác & cơ hội hợp tác", "AG-08",
                ["đối tác", "hợp tác", "liên doanh", "partner", "joint venture", "jv", "合作", "合资", "合資"]),
    "china": ("Nghiên cứu chuyên sâu DN Trung Quốc", "AG-09",
              ["trung quốc", "china", "chinese", "中国", "中國", "大陆", "hồng kông", "hong kong", "đài loan", "taiwan",
               "chery", "奇瑞", "byd", "geely", "huawei"]),
}

CJK = re.compile(r"[一-鿿]")


def detect_input_types(text: str) -> list[str]:
    t = text.strip()
    types = []
    if re.search(r"https?://|www\.|\.[a-z]{2,3}(\.vn|\.cn)?\b/?", t, re.I):
        types.append("website")
    if re.search(r"\.(png|jpe?g|webp|heic|pdf)\b", t, re.I):
        types.append("image/document (danh thiếp?)")
    if re.search(r"\b\d{10}(-\d{3})?\b", t):
        types.append("mã số thuế/mã số doanh nghiệp VN")
    if re.search(r"\b[0-9A-Z]{18}\b", t):
        types.append("统一社会信用代码 (mã tín dụng xã hội TQ)")
    if CJK.search(t):
        types.append("tên tiếng Trung")
    if not types:
        types.append("tên doanh nghiệp / ngành (văn bản)")
    return types


def classify_domains(text: str) -> list[str]:
    low = text.lower()
    hits = [k for k, (_, _, kws) in DOMAINS.items() if any(kw in low for kw in kws)]
    if CJK.search(text) and "china" not in hits:
        hits.append("china")
    return hits or ["company"]


def slugify(text: str, maxlen: int = 40) -> str:
    s = unicodedata.normalize("NFKD", text.replace("đ", "d").replace("Đ", "D"))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:maxlen].strip("-") or "task"


def create_project(request: str, slug: str | None = None, root: Path = ROOT) -> Path:
    now = datetime.now(VN_TZ)
    code = f"{now:%Y%m%d}-{slug or slugify(request)}"
    pdir = root / "projects" / code
    for sub in ("evidence", "output"):
        (pdir / sub).mkdir(parents=True, exist_ok=True)
    doms = classify_domains(request)
    types = detect_input_types(request)
    agents = ["AG-01 Intake & Entity Resolver"] + [f"{DOMAINS[d][1]} — {DOMAINS[d][0]}" for d in doms] + \
             ["AG-10 Fact-Checker", "AG-11 QA Reviewer", "AG-12 Report Writer"]
    brief = f"""# Phiếu giao việc — {code}

- **Mã việc:** {code}
- **Ngày giao:** {now:%Y-%m-%d %H:%M} (GMT+7)
- **Yêu cầu gốc:** {request}
- **Loại đầu vào:** {", ".join(types)}
- **Loại nghiệp vụ nhận diện:** {", ".join(DOMAINS[d][0] for d in doms)}
- **Agent dự kiến:**
""" + "".join(f"  - {a}\n" for a in agents) + """
- **Ngôn ngữ nghiên cứu:** VI / EN""" + (" / 简体 / 繁體" if "china" in doms else "") + """
- **Ngôn ngữ báo cáo:** Tiếng Việt (kèm tên gốc)
- **Định dạng đầu ra:** DOCX, XLSX, PDF, PPTX
- **Giới hạn:** chỉ nguồn công khai; không trả phí; không gửi dữ liệu ra ngoài; mở tên miền mới phải xin ý kiến.

## Phạm vi (Master Agent điền/điều chỉnh, chủ dự án xác nhận)
- [ ] ...
"""
    if not (pdir / "brief.md").exists():
        (pdir / "brief.md").write_text(brief, encoding="utf-8")
    if not (pdir / "ledger.csv").exists():
        from .ledger import write_ledger
        write_ledger(pdir / "ledger.csv", [])
    return pdir


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("request")
    ap.add_argument("--slug")
    a = ap.parse_args(argv)
    p = create_project(a.request, a.slug)
    print(p)
    print((p / "brief.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
