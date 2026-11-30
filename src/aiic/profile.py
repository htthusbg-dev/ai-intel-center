"""Hồ sơ chuẩn (P2-02/04/05): gom claim theo `topic` vào khung trường cố định, đo độ phủ.

Dùng:  python -m aiic.profile projects/<mã> kcn [--entity "KCN Hưng Phú"]
In ra bảng Markdown (dán vào report.md) và độ phủ trường bắt buộc.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from .ledger import read_ledger

ROOT = Path(__file__).resolve().parents[2]
ICON = {"VERIFIED": "✅", "UNVERIFIED": "⚠️", "ANALYSIS": "💡"}
RANK = {"VERIFIED": 0, "UNVERIFIED": 1, "ANALYSIS": 2}


def load_schema(name: str) -> dict:
    return yaml.safe_load((ROOT / "config" / "profiles" / f"{name}.yaml").read_text(encoding="utf-8"))


def build(pdir: str | Path, schema: str, entity: str | None = None) -> dict:
    sch = load_schema(schema)
    claims = [c for c in read_ledger(Path(pdir) / "ledger.csv") if c.topic]
    if entity:
        claims = [c for c in claims if c.entity == entity]
    rows = []
    for f in sch["fields"]:
        hits = sorted([c for c in claims if f["key"] in c.topic.split(";")], key=lambda c: (RANK[c.status], len(c.topic.split(";"))))
        rows.append({**f, "claims": hits})
    req = [r for r in rows if r["required"]]
    covered = [r for r in req if r["claims"]]
    verified = [r for r in req if any(c.status == "VERIFIED" for c in r["claims"])]
    return {"name": sch["name"], "rows": rows,
            "coverage": len(covered) / len(req) if req else 1.0,
            "verified_coverage": len(verified) / len(req) if req else 1.0,
            "missing": [r["label"] for r in req if not r["claims"]]}


def to_markdown(p: dict) -> str:
    out = ["| Trường | Nội dung | Nguồn |", "|---|---|---|"]
    for r in p["rows"]:
        label = r["label"] + (" *" if r["required"] else "")
        if r["claims"]:
            best = r["claims"][0]
            ids = "; ".join(c.claim_id for c in r["claims"][:3])
            mark = "💡 " if any(c.status == "ANALYSIS" for c in r["claims"][:3]) else ""
            out.append(f"| {label} | {mark}{best.statement} | [{ids}] |")
        else:
            out.append(f"| {label} | Không tìm thấy dữ liệu | — <!-- qa:skip --> |")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("schema")
    ap.add_argument("--entity")
    a = ap.parse_args(argv)
    p = build(a.project, a.schema, a.entity)
    print(to_markdown(p))
    print(f"\nĐộ phủ trường bắt buộc: {p['coverage']:.0%} (đã xác minh: {p['verified_coverage']:.0%})")
    if p["missing"]:
        print("Thiếu:", ", ".join(p["missing"]))


if __name__ == "__main__":
    sys.exit(main())
