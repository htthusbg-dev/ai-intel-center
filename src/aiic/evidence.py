"""SK-04 evidence-capture: lưu bằng chứng cho claim.

Hai cách:
1. `save_text_evidence` — lưu nguyên văn trích dẫn (đọc qua WebSearch / web-fetch) kèm URL,
   thời điểm, công cụ thu thập và mã SHA-256. Luôn dùng được.
2. `capture_page` — chụp ảnh + lưu HTML/PDF bằng Playwright. Chỉ hoạt động khi tên miền
   được mở trong cấu hình mạng (cần chủ dự án duyệt). Thất bại → trả về None, không giả lập.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

from .ledger import now_iso


def _safe(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", name)[:80]


def save_text_evidence(evidence_dir: str | Path, key: str, url: str, quote: str,
                       tool: str = "web-fetch", title: str = "") -> Path:
    evidence_dir = Path(evidence_dir)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    body = quote.strip()
    rec = {
        "url": url,
        "title": title,
        "accessed_at": now_iso(),
        "collected_via": tool,
        "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "quote": body,
        "note": "Trích dẫn nguyên văn do công cụ đọc trang trả về; chưa phải ảnh chụp trang gốc.",
    }
    p = evidence_dir / f"{_safe(key)}.json"
    p.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    return p


_NODE_SNIPPET = r"""
const { chromium } = require('playwright');
(async () => {
  const [url, png, html] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await p.screenshot({ path: png, fullPage: true });
  require('fs').writeFileSync(html, await p.content());
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
"""


def capture_page(evidence_dir: str | Path, key: str, url: str) -> dict | None:
    evidence_dir = Path(evidence_dir)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    png = evidence_dir / f"{_safe(key)}.png"
    html = evidence_dir / f"{_safe(key)}.html"
    r = subprocess.run(["node", "-e", _NODE_SNIPPET, url, str(png), str(html)],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0 or not png.exists():
        return None
    return {"png": str(png), "html": str(html), "accessed_at": now_iso(),
            "sha256": hashlib.sha256(html.read_bytes()).hexdigest()}
