"""SK-07 financial-ratios: tính chỉ số từ khoản mục có claim_id.

Đầu vào JSON: {"periods": {"2024": {"revenue": [1000, "C-0010"], "net_income": [80, "C-0011"], ...}, ...}}
Đầu ra: list chỉ số {period, ratio, value, formula, based_on}. Thiếu khoản mục → value=None.
"""
from __future__ import annotations

import json
import sys

RATIOS = {
    "net_margin": ("net_income", "revenue", "Lợi nhuận ròng / Doanh thu"),
    "roe": ("net_income", "equity", "Lợi nhuận ròng / Vốn chủ sở hữu"),
    "roa": ("net_income", "total_assets", "Lợi nhuận ròng / Tổng tài sản"),
    "debt_to_equity": ("total_liabilities", "equity", "Nợ phải trả / Vốn chủ sở hữu"),
    "current_ratio": ("current_assets", "current_liabilities", "Tài sản ngắn hạn / Nợ ngắn hạn"),
    "gross_margin": ("gross_profit", "revenue", "Lợi nhuận gộp / Doanh thu"),
}


def compute(data: dict) -> list[dict]:
    out = []
    periods = data["periods"]
    keys = sorted(periods)
    for p in keys:
        items = periods[p]
        for name, (num, den, formula) in RATIOS.items():
            if num in items and den in items and items[den][0]:
                out.append({"period": p, "ratio": name, "value": round(items[num][0] / items[den][0], 4),
                            "formula": formula, "based_on": f"{items[num][1]};{items[den][1]}"})
            else:
                out.append({"period": p, "ratio": name, "value": None, "formula": formula,
                            "based_on": "", "note": "Không đủ dữ liệu"})
    for a, b in zip(keys, keys[1:]):
        ra, rb = periods[a].get("revenue"), periods[b].get("revenue")
        if ra and rb and ra[0]:
            out.append({"period": b, "ratio": "revenue_growth", "value": round(rb[0] / ra[0] - 1, 4),
                        "formula": f"Doanh thu {b} / Doanh thu {a} - 1", "based_on": f"{ra[1]};{rb[1]}"})
    return out


if __name__ == "__main__":
    print(json.dumps(compute(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False, indent=2))
