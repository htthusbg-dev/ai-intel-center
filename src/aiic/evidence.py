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
  const [url, png, html, waitMs] = process.argv.slice(-4);
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36' });
  await p.goto(url, { waitUntil: Number(waitMs) > 0 ? 'networkidle' : 'domcontentloaded', timeout: 60000 }).catch(() => {});
  if (Number(waitMs) > 0) await p.waitForTimeout(Number(waitMs));
  await p.screenshot({ path: png, fullPage: true });
  require('fs').writeFileSync(html, await p.content());
  require('fs').writeFileSync(html.replace(/\.html$/, '.txt'), await p.evaluate(() => document.body.innerText));
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
"""


def capture_page(evidence_dir: str | Path, key: str, url: str, wait_ms: int = 0) -> dict | None:
    """wait_ms > 0: chờ mạng nhàn rỗi + thêm wait_ms (trang tải dữ liệu bằng JavaScript)."""
    evidence_dir = Path(evidence_dir)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    png = evidence_dir / f"{_safe(key)}.png"
    html = evidence_dir / f"{_safe(key)}.html"
    r = subprocess.run(["node", "-e", _NODE_SNIPPET, url, str(png), str(html), str(wait_ms)],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not png.exists():
        return None
    return {"png": str(png), "html": str(html), "txt": str(html.with_suffix(".txt")), "accessed_at": now_iso(),
            "sha256": hashlib.sha256(html.read_bytes()).hexdigest()}


def _norm(s: str) -> str:
    import unicodedata
    # NFC: web tiếng Việt hay dùng dấu tổ hợp (ê + ◌́) thay vì ký tự dựng sẵn (ế)
    return " ".join(unicodedata.normalize("NFC", s).split()).lower()


def verify_quote(txt_path: str | Path, quote: str) -> bool:
    """Trích dẫn có thực sự xuất hiện (nguyên văn, bỏ qua khoảng trắng/hoa thường) trong văn bản đã lưu?"""
    return _norm(quote) in _norm(Path(txt_path).read_text(encoding="utf-8"))
