"""P2-06 Chấm điểm đối tác theo khung trọng số (config/scoring/partner.yaml).

Đầu vào: {P1: {"score": 1-5, "based_on": "C-0001;C-0002", "rationale": "..."} | {"score": None, "note": "..."}}
Tiêu chí thiếu dữ liệu bị loại khỏi mẫu số và báo độ phủ — không cho điểm mặc định.
"""
from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_framework(name: str = "partner") -> list[dict]:
    return yaml.safe_load((ROOT / "config" / "scoring" / f"{name}.yaml").read_text(encoding="utf-8"))["criteria"]


def score(inputs: dict, framework: str = "partner") -> dict:
    crit = load_framework(framework)
    errs, used_w, total = [], 0.0, 0.0
    for c in crit:
        x = inputs.get(c["id"], {})
        s = x.get("score")
        if s is None:
            if not x.get("note"):
                errs.append(f"{c['id']}: thiếu điểm phải ghi lý do (note)")
            continue
        if not (1 <= s <= 5):
            errs.append(f"{c['id']}: điểm phải từ 1 đến 5")
        if not x.get("based_on"):
            errs.append(f"{c['id']}: điểm phải dẫn claim căn cứ (based_on)")
        used_w += c["weight"]
        total += c["weight"] * s
    all_w = sum(c["weight"] for c in crit)
    return {"weighted": total / used_w if used_w else None, "coverage": used_w / all_w if all_w else 0,
            "errors": errs, "criteria": crit, "inputs": inputs}


def to_markdown(res: dict) -> str:
    out = ["| Tiêu chí | Trọng số | Điểm (1–5) | Lý do | Căn cứ |", "|---|---|---|---|---|"]
    for c in res["criteria"]:
        x = res["inputs"].get(c["id"], {})
        if x.get("score") is None:
            out.append(f"| {c['name']} | {c['weight']:.0%} | Không đủ dữ liệu | {x.get('note', '')} | — <!-- qa:skip --> |")
        else:
            out.append(f"| {c['name']} | {c['weight']:.0%} | 💡 {x['score']} | {x.get('rationale', '')} | [{x['based_on']}] |")
    return "\n".join(out)
