"""P2-02 Ngành & thị trường: đối chiếu (triangulate) nhiều ước tính cho cùng một chỉ tiêu.

Đầu vào: list {claim_id, value, unit, period, scope}. Cảnh báo khi khác đơn vị/kỳ/phạm vi hoặc chênh lệch lớn.
"""
from __future__ import annotations


def triangulate(estimates: list[dict], max_spread: float = 0.25) -> dict:
    issues = []
    if len({e["unit"] for e in estimates}) > 1:
        issues.append("Khác đơn vị — phải quy đổi trước khi so sánh")
    if len({e["period"] for e in estimates}) > 1:
        issues.append("Khác kỳ dữ liệu")
    if len({e.get("scope", "") for e in estimates}) > 1:
        issues.append("Khác phạm vi định nghĩa thị trường")
    vals = [float(e["value"]) for e in estimates]
    lo, hi = min(vals), max(vals)
    mid = sorted(vals)[len(vals) // 2]
    spread = (hi - lo) / mid if mid else None
    if spread is not None and spread > max_spread:
        issues.append(f"Chênh lệch {spread:.0%} > ngưỡng {max_spread:.0%}")
    n_sources = len({e["claim_id"] for e in estimates})
    return {"low": lo, "high": hi, "median": mid, "spread": spread, "n": n_sources, "issues": issues,
            "consistent": not issues and n_sources >= 2,
            "based_on": ";".join(e["claim_id"] for e in estimates)}
