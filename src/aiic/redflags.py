"""P2-03 Thẩm định nhà đầu tư: checklist cờ đỏ (config/scoring/redflags.yaml) + tra danh sách trừng phạt OFAC.

Kết quả mỗi mục: FOUND (kèm claim) / NOT_FOUND (liệt kê nguồn đã tra) / NOT_CHECKED (lý do).
Không bao giờ kết luận "không có rủi ro" khi còn mục NOT_CHECKED.
"""
from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

import yaml

from .ledger import now_iso

ROOT = Path(__file__).resolve().parents[2]
RESULTS = {"FOUND", "NOT_FOUND", "NOT_CHECKED"}

_OFAC_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [name, minScore, png, txtPath] = process.argv.slice(-4);
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36' });
  await p.goto('https://sanctionssearch.ofac.treas.gov/', { waitUntil: 'domcontentloaded', timeout: 45000 });
  await p.evaluate(v => { for (const id of ['ctl00_MainContent_Slider1', 'ctl00_MainContent_Slider1_Boundcontrol']) { const e = document.getElementById(id); if (e) e.value = v; } }, minScore);
  await p.fill('#ctl00_MainContent_txtLastName', name);
  await p.click('#ctl00_MainContent_btnSearch');
  await p.waitForTimeout(6000);
  require('fs').writeFileSync(txtPath, await p.evaluate(() => document.body.innerText));
  await p.screenshot({ path: png, fullPage: true });
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
"""


def ofac_search(name: str, evidence_dir: str | Path, min_score: int = 90) -> dict | None:
    """Tra tên trên OFAC Sanctions List Search (sanctionssearch.ofac.treas.gov). Trả None nếu không tra được."""
    ev = Path(evidence_dir)
    ev.mkdir(parents=True, exist_ok=True)
    key = re.sub(r"[^A-Za-z0-9]+", "_", name)[:40]
    png, txt = ev / f"OFAC-{key}.png", ev / f"OFAC-{key}.txt"
    r = subprocess.run(["node", "-e", _OFAC_JS, name, str(min_score), str(png), str(txt)],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not txt.exists():
        return None
    body = txt.read_text(encoding="utf-8")
    m = re.search(r"Lookup Results:\s*(\d+)\s*Found", body)
    if not m:
        return None
    return {"name": name, "hits": int(m.group(1)), "min_score": min_score, "quote": m.group(0),
            "rows": parse_ofac_rows(body),
            "png": str(png), "txt": str(txt), "accessed_at": now_iso(),
            "sha256": hashlib.sha256(body.encode()).hexdigest(),
            "url": "https://sanctionssearch.ofac.treas.gov/"}


def parse_ofac_rows(body: str) -> list[dict]:
    """Tách bảng kết quả OFAC thành danh sách {name, address, type, programs, list, score}."""
    rows, on = [], False
    for line in body.splitlines():
        if line.startswith("Name\tAddress"):
            on = True
            continue
        if on:
            if not line.strip() or line.startswith("*"):
                break
            parts = [x.strip() for x in line.split("\t")]
            if len(parts) >= 6:
                rows.append(dict(zip(["name", "address", "type", "programs", "list", "score"], parts[:6])))
    return rows


def load_checklist() -> list[dict]:
    return yaml.safe_load((ROOT / "config" / "scoring" / "redflags.yaml").read_text(encoding="utf-8"))["items"]


def validate(results: dict) -> list[str]:
    """results: {RF01: {result, based_on, sources_checked, note}} — kiểm tra đúng quy tắc ghi nhận."""
    errs = []
    for item in load_checklist():
        r = results.get(item["id"])
        if r is None:
            errs.append(f"{item['id']}: thiếu kết quả (phải ghi NOT_CHECKED nếu chưa tra)")
            continue
        if r.get("result") not in RESULTS:
            errs.append(f"{item['id']}: kết quả không hợp lệ {r.get('result')!r}")
        if r.get("result") == "FOUND" and not r.get("based_on"):
            errs.append(f"{item['id']}: FOUND phải dẫn claim")
        if r.get("result") == "NOT_FOUND" and not r.get("sources_checked"):
            errs.append(f"{item['id']}: NOT_FOUND phải liệt kê nguồn đã tra")
        if r.get("result") == "NOT_CHECKED" and not r.get("note"):
            errs.append(f"{item['id']}: NOT_CHECKED phải nêu lý do")
    return errs


def to_markdown(results: dict) -> str:
    label = {"FOUND": "🚩 CÓ PHÁT HIỆN", "NOT_FOUND": "Không phát hiện (trong phạm vi nguồn đã tra)",
             "NOT_CHECKED": "CHƯA TRA"}
    out = ["| Mã | Hạng mục | Kết quả | Căn cứ / nguồn đã tra |", "|---|---|---|---|"]
    for item in load_checklist():
        r = results[item["id"]]
        basis = f"💡 [{r['based_on']}]" if r.get("based_on") else ""   # phân loại cờ đỏ là nhận định có căn cứ
        extra = r.get("sources_checked") or r.get("note") or ""
        cell = f"{basis} {extra}".strip()
        skip = "" if basis else " <!-- qa:skip -->"   # dòng CHƯA TRA không khẳng định dữ kiện nào
        out.append(f"| {item['id']} | {item['name']} | {label[r['result']]} | {cell}{skip} |")
    n = {k: sum(r["result"] == k for r in results.values()) for k in RESULTS}
    concl = ("Còn hạng mục CHƯA TRA → không được kết luận 'không có rủi ro'." if n["NOT_CHECKED"]
             else "Đã tra đủ các hạng mục trong checklist.")
    return "\n".join(out) + f"\n\nTổng hợp: {n['FOUND']} có phát hiện · {n['NOT_FOUND']} không phát hiện · {n['NOT_CHECKED']} chưa tra. {concl} <!-- qa:skip -->"
