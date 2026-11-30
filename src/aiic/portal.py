"""P4-03 Cổng giao việc (Artifact "AIIC Giao việc"): sinh dữ liệu danh mục hồ sơ từ dự án.

python -m aiic.portal catalog projects/<mã> > out.json   → ghi vào collection `catalog` bằng ArtifactData
Quy trình nhận việc: đọc collection `tasks` (status "Mới") → /research → cập nhật status/result_note/project_code.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from .ledger import read_ledger

PORTAL_URL = "https://claude.ai/artifact/D7gtVEagkEoU9o6Nq5yDb3"
TAG = re.compile(r"\s*\[C-\d{4}(?:;\s*C-\d{4})*\]")


def catalog_doc(pdir: str | Path) -> dict:
    pdir = Path(pdir)
    qa = json.loads((pdir / "qa_result.json").read_text(encoding="utf-8"))
    md = (pdir / "report.md").read_text(encoding="utf-8")
    title = re.search(r"^#\s+(.+)$", md, re.M).group(1)
    summ = []
    m = re.search(r"^## 1\..*?\n(.*?)(?=^## )", md, re.S | re.M)
    if m:
        for line in m.group(1).splitlines():
            if line.startswith("- "):
                summ.append(TAG.sub("", line[2:]).replace("**", "").strip())
    claims = read_ledger(pdir / "ledger.csv")
    ents = [e for e, _ in Counter(c.entity for c in claims if c.entity and c.entity != "Đối chứng dương").most_common(8)]
    out = sorted(p.suffix[1:].upper() for p in (pdir / "output").glob("*") if p.suffix in (".docx", ".pdf", ".xlsx", ".pptx"))
    s = qa["stats"]
    mtime = datetime.fromtimestamp((pdir / "qa_result.json").stat().st_mtime)
    return {"code": pdir.name, "title": title, "date": mtime.strftime("%d/%m/%Y"), "date_sort": mtime.strftime("%Y%m%d%H%M"),
            "qa": "ĐẠT" if qa["passed"] else "CHƯA ĐẠT",
            "stats": {"total": s["claims_total"], "verified": s["verified"], "unverified": s["unverified"],
                      "analysis": s["analysis"], "tierA": s["tier_A"]},
            "summary": summ[:6], "entities": ents, "formats": out, "repo_path": f"projects/{pdir.name}/output/"}


if __name__ == "__main__":
    if sys.argv[1] == "catalog":
        print(json.dumps(catalog_doc(sys.argv[2]), ensure_ascii=False, indent=1))
