"""SK-12 qa-gate: kiểm tra báo cáo trước khi xuất.

Quy ước viết `report.md`:
- Mỗi dòng/ô bảng nêu dữ kiện phải gắn mã claim: `[C-0001]` hoặc `[C-0001; C-0002]`.
- Dòng nhận định phân tích bắt đầu bằng `💡` và phải dẫn claim căn cứ.
- Dòng chỉ mang tính điều hướng/metadata có thể đánh dấu `<!-- qa:skip -->`.

Dùng:  python -m aiic.qa projects/<mã việc>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .ledger import read_ledger, validate_ledger

TAG = re.compile(r"\[(C-\d{4}(?:\s*;\s*C-\d{4})*)\]")
NUM = re.compile(r"\d")
# Mã định danh nội bộ (RF04, P2-02, FR5, AG-10, Q1, SK-12) không phải số liệu
CODE = re.compile(r"\b(?:RF|FR|P|AG|SK|Q|PR)\d{1,2}(?:-\d{1,2})?\b")


def cited_ids(line: str) -> list[str]:
    ids: list[str] = []
    for m in TAG.finditer(line):
        ids += [x.strip() for x in m.group(1).split(";")]
    return ids


def run_qa(pdir: str | Path) -> dict:
    pdir = Path(pdir)
    report = (pdir / "report.md").read_text(encoding="utf-8")
    claims = {c.claim_id: c for c in read_ledger(pdir / "ledger.csv")}
    issues: list[dict] = []

    for cid, errs in validate_ledger(pdir / "ledger.csv").items():
        issues.append({"type": "ledger", "where": cid, "msg": "; ".join(errs)})

    used: set[str] = set()
    in_code = False
    for i, raw in enumerate(report.splitlines(), 1):
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line or line.startswith("#") or "qa:skip" in line:
            continue
        if re.fullmatch(r"\|?[\s:\-|]+\|?", line):  # dòng kẻ bảng
            continue
        ids = cited_ids(line)
        used.update(ids)
        for cid in ids:
            if cid not in claims:
                issues.append({"type": "dangling", "where": f"dòng {i}", "msg": f"{cid} không có trong sổ"})
        is_analysis_line = line.lstrip("-*> ").startswith("💡") or (line.startswith("|") and "💡" in line)
        if is_analysis_line and not ids:
            issues.append({"type": "analysis-no-basis", "where": f"dòng {i}",
                           "msg": "Nhận định 💡 không dẫn claim căn cứ"})
        if any(claims.get(c) and claims[c].status == "ANALYSIS" for c in ids) and not is_analysis_line:
            issues.append({"type": "analysis-unlabelled", "where": f"dòng {i}",
                           "msg": "Dẫn claim ANALYSIS nhưng dòng không gắn nhãn 💡"})
        text_wo_tags = CODE.sub("", TAG.sub("", line))
        is_table_header = line.startswith("|") and i < len(report.splitlines()) and \
            re.fullmatch(r"\|?[\s:\-|]+\|?", report.splitlines()[i].strip() if i < len(report.splitlines()) else "")
        if NUM.search(text_wo_tags) and not ids and not is_table_header:
            issues.append({"type": "orphan-number", "where": f"dòng {i}",
                           "msg": f"Có số liệu nhưng không dẫn nguồn: {line[:90]}"})

    conflicts = [c.claim_id for c in claims.values() if "MÂU THUẪN" in c.notes.upper()]
    for cid in conflicts:
        if cid not in used:
            issues.append({"type": "conflict-hidden", "where": cid,
                           "msg": "Claim có mâu thuẫn nguồn nhưng không được nêu trong báo cáo"})

    stats = {
        "claims_total": len(claims),
        "claims_cited": len(used & set(claims)),
        "verified": sum(c.status == "VERIFIED" for c in claims.values()),
        "unverified": sum(c.status == "UNVERIFIED" for c in claims.values()),
        "analysis": sum(c.status == "ANALYSIS" for c in claims.values()),
        "tier_A": sum(c.source_tier == "A" for c in claims.values()),
        "with_evidence": sum(bool(c.evidence_path) for c in claims.values()),
    }
    result = {"passed": not issues, "issues": issues, "stats": stats}
    _write_report(pdir, result)
    return result


def _write_report(pdir: Path, r: dict) -> None:
    s = r["stats"]
    lines = [f"# Báo cáo QA — {pdir.name}", "",
             f"**Kết quả:** {'✅ ĐẠT' if r['passed'] else '❌ KHÔNG ĐẠT'} — {len(r['issues'])} vấn đề", "",
             "## Thống kê sổ bằng chứng", "",
             f"- Tổng claim: {s['claims_total']} (được dẫn trong báo cáo: {s['claims_cited']})",
             f"- ✅ Đã xác minh: {s['verified']} · ⚠️ Chưa xác minh: {s['unverified']} · 💡 Nhận định: {s['analysis']}",
             f"- Nguồn hạng A: {s['tier_A']} · Có tệp bằng chứng: {s['with_evidence']}", ""]
    if r["issues"]:
        lines += ["## Vấn đề", "", "| Loại | Vị trí | Mô tả |", "|---|---|---|"]
        lines += [f"| {x['type']} | {x['where']} | {x['msg'].replace('|', '/')} |" for x in r["issues"]]
    (pdir / "qa_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (pdir / "qa_result.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    res = run_qa(sys.argv[1])
    print(Path(sys.argv[1], "qa_report.md").read_text(encoding="utf-8"))
    sys.exit(0 if res["passed"] else 1)
