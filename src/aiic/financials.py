"""P2-01 Phân tích tài chính: trích khoản mục từ văn bản BCTC (IFRS/HKFRS, bản PDF đã chuyển text),
tính chỉ số và kiểm tra cờ đỏ kế toán bằng quy tắc cố định.

Nguyên tắc: mỗi khoản mục trích ra giữ nguyên dòng gốc (`line`) để lưu làm trích dẫn và kiểm tra
nguyên văn (aiic.evidence.verify_quote). Không trích được → None, không ước lượng.
"""
from __future__ import annotations

import re

NUM = r"\(?-?[\d,]+(?:\.\d+)?\)?|–|-"
LINE = re.compile(rf"^(?P<label>[A-Za-z][A-Za-z ,’'()/&\-]+?)\s+(?:(?P<note>\d{{1,2}})\s+)?(?P<cur>{NUM})\s+(?P<prev>{NUM})(?:\s+(?P<chg>{NUM}))?\s*$")
SECTIONS = {
    "NON-CURRENT ASSETS": "nca", "CURRENT ASSETS": "ca", "CURRENT LIABILITIES": "cl",
    "NON-CURRENT LIABILITIES": "ncl", "EQUITY": "eq",
    "CONSOLIDATED STATEMENT OF PROFIT OR LOSS": "pl", "FINANCIAL HIGHLIGHTS": "hl",
    "CONSOLIDATED STATEMENT OF COMPREHENSIVE INCOME": "oci",
    "INTERIM CONDENSED CONSOLIDATED STATEMENT OF PROFIT OR LOSS": "pl",
    "INTERIM CONDENSED CONSOLIDATED STATEMENT OF COMPREHENSIVE INCOME": "oci",
}

# key: (section, regex nhãn)
IFRS_MAP = {
    "revenue": ("pl", r"^REVENUE$"),
    "cost_of_sales": ("pl", r"^Cost of sales$"),
    "gross_profit": ("pl", r"^Gross profit$"),
    "other_income": ("pl", r"^Other income and gains$"),
    "rnd": ("pl", r"^Research and development expenses$"),
    "finance_costs": ("pl", r"^Finance costs$"),
    "profit_before_tax": ("pl", r"^PROFIT BEFORE TAX$"),
    "net_income": ("pl", r"^PROFIT FOR THE (YEAR|PERIOD)$"),
    "inventories": ("ca", r"^Inventories$"),
    "trade_receivables": ("ca", r"^Trade receivables$"),
    "cash": ("ca", r"^Cash and cash equivalents$"),
    "time_deposits": ("ca", r"^Time deposits$"),
    "current_assets": ("ca", r"^Total current assets$"),
    "non_current_assets": ("nca", r"^Total non-current assets$"),
    "trade_payables": ("cl", r"^Trade and bills payables$"),
    "borrowings_current": ("cl", r"^Interest-bearing bank loans and other borrowings$"),
    "current_liabilities": ("cl", r"^Total current liabilities$"),
    "borrowings_non_current": ("ncl", r"^Interest-bearing bank loans and other borrowings$"),
    "non_current_liabilities": ("ncl", r"^Total non-current liabilities$"),
    "equity": ("ncl", r"^Net assets$"),
}


def _num(s: str | None) -> float | None:
    if s is None:
        return None
    s = s.strip()
    if s in ("–", "-"):
        return 0.0
    neg = s.startswith("(") and s.endswith(")")
    v = float(s.strip("()").replace(",", ""))
    return -v if neg else v


def parse_lines(text: str) -> list[dict]:
    out, section, page = [], None, None
    for raw in text.splitlines():
        line = raw.strip()
        m = re.match(r"^--- page (\d+) ---$", line)
        if m:
            page = int(m.group(1))
            continue
        for head, code in SECTIONS.items():
            exact_only = head in ("EQUITY", "CURRENT ASSETS", "NON-CURRENT ASSETS", "CURRENT LIABILITIES", "NON-CURRENT LIABILITIES")
            if line.upper() == head or (not exact_only and line.upper().startswith(head)):
                section = code
        m = LINE.match(line)
        if m:
            out.append({"page": page, "section": section, "label": m.group("label").strip(),
                        "cur": _num(m.group("cur")), "prev": _num(m.group("prev")), "line": line})
    return out


def extract(text: str, mapping: dict = IFRS_MAP) -> dict:
    rows = parse_lines(text)
    items = {}
    for key, (sec, pat) in mapping.items():
        hit = next((r for r in rows if r["section"] == sec and re.search(pat, r["label"])), None)
        items[key] = hit
    return items


def _g(items, k, col="cur"):
    r = items.get(k)
    return None if r is None else r[col]


def ratios(items: dict, days: int = 365, interim: bool = False) -> dict:
    """Chỉ số cho kỳ hiện tại (cur) và kỳ so sánh (prev). Thiếu dữ liệu → None.

    days: độ dài kỳ kết quả kinh doanh (365 cho năm, 182 cho 6 tháng) — dùng cho DSO/DPO/DIO.
    interim: báo cáo giữa niên độ có cột so sánh của bảng cân đối (cuối năm trước) KHÁC kỳ với kết quả
    kinh doanh (cùng kỳ năm trước) → không tính tăng trưởng các khoản mục cân đối so với doanh thu."""
    def div(a, b):
        return None if a is None or b in (None, 0) else a / b

    res = {}
    for col in ("cur", "prev"):
        g = lambda k: _g(items, k, col)  # noqa: E731
        debt = None if g("borrowings_current") is None else g("borrowings_current") + (g("borrowings_non_current") or 0)
        liab = None if g("current_liabilities") is None else g("current_liabilities") + (g("non_current_liabilities") or 0)
        res[col] = {
            "gross_margin": div(g("gross_profit"), g("revenue")),
            "net_margin": div(g("net_income"), g("revenue")),
            "current_ratio": div(g("current_assets"), g("current_liabilities")),
            "liabilities_to_equity": div(liab, g("equity")),
            "debt_to_equity": div(debt, g("equity")),
            "net_cash": None if g("cash") is None or debt is None else g("cash") + (g("time_deposits") or 0) - debt,
            "dso_days": None if div(g("trade_receivables"), g("revenue")) is None else days * div(g("trade_receivables"), g("revenue")),
            "dpo_days": None if div(g("trade_payables"), -g("cost_of_sales") if g("cost_of_sales") else None) is None
                        else days * div(g("trade_payables"), abs(g("cost_of_sales"))),
            "dio_days": None if g("cost_of_sales") in (None, 0) or g("inventories") is None
                        else days * g("inventories") / abs(g("cost_of_sales")),
            "rnd_to_revenue": div(abs(g("rnd")) if g("rnd") is not None else None, g("revenue")),
            "other_income_to_pbt": div(g("other_income"), g("profit_before_tax")),
        }
    def growth(k):
        c, p = _g(items, k), _g(items, k, "prev")
        return None if c is None or p in (None, 0) else c / p - 1
    res["growth"] = {k: growth(k) for k in ("revenue", "net_income", "trade_receivables", "inventories", "trade_payables")}
    if interim:
        for k in ("trade_receivables", "inventories", "trade_payables"):
            res["growth"][k] = None
    res["days"], res["interim"] = days, interim
    return res


# Quy tắc cờ đỏ: (mã, mô tả, hàm kiểm tra → True/False/None, các khoản mục căn cứ)
RULES = [
    ("FR1", "Hệ số thanh toán hiện hành < 1,0",
     lambda r: None if r["cur"]["current_ratio"] is None else r["cur"]["current_ratio"] < 1.0,
     ["current_assets", "current_liabilities"]),
    ("FR2", "Phải thu tăng nhanh hơn doanh thu > 20 điểm %",
     lambda r: None if None in (r["growth"]["trade_receivables"], r["growth"]["revenue"])
     else r["growth"]["trade_receivables"] - r["growth"]["revenue"] > 0.20,
     ["trade_receivables", "revenue"]),
    ("FR3", "Tồn kho tăng nhanh hơn doanh thu > 20 điểm %",
     lambda r: None if None in (r["growth"]["inventories"], r["growth"]["revenue"])
     else r["growth"]["inventories"] - r["growth"]["revenue"] > 0.20,
     ["inventories", "revenue"]),
    ("FR4", "Nợ phải trả / vốn chủ > 3 lần",
     lambda r: None if r["cur"]["liabilities_to_equity"] is None else r["cur"]["liabilities_to_equity"] > 3,
     ["current_liabilities", "non_current_liabilities", "equity"]),
    ("FR5", "Thu nhập khác chiếm > 30% lợi nhuận trước thuế (chất lượng lợi nhuận)",
     lambda r: None if r["cur"]["other_income_to_pbt"] is None else r["cur"]["other_income_to_pbt"] > 0.30,
     ["other_income", "profit_before_tax"]),
    ("FR6", "Số ngày phải trả người bán > 120 ngày (dựa vào vốn của nhà cung cấp)",
     lambda r: None if r["cur"]["dpo_days"] is None else r["cur"]["dpo_days"] > 120,
     ["trade_payables", "cost_of_sales"]),
    ("FR7", "Vốn lưu động ròng âm ở kỳ so sánh",
     lambda r: None if r["prev"]["current_ratio"] is None else r["prev"]["current_ratio"] < 1.0,
     ["current_assets", "current_liabilities"]),
]


def redflags(r: dict) -> list[dict]:
    out = []
    for code, desc, fn, keys in RULES:
        try:
            res = fn(r)
        except (TypeError, KeyError):
            res = None
        out.append({"code": code, "desc": desc,
                    "result": "NOT_CHECKED" if res is None else ("FOUND" if res else "NOT_FOUND"), "items": keys})
    return out
