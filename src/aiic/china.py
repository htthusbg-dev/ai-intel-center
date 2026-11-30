"""P3-02 Nghiên cứu doanh nghiệp Trung Quốc/Hồng Kông: định danh qua HKEXnews, tra công bố thông tin, tải tài liệu gốc.

Chỉ dùng truy vấn đọc (GET) tới nguồn hạng A (HKEXnews). Tên doanh nghiệp được trả về cả tiếng Anh
và chữ Hán phồn thể; giản thể suy ra bằng OpenCC.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.parse
from pathlib import Path

import opencc
import requests

from .ledger import now_iso

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
HKEX = "https://www1.hkexnews.hk"
_T2S = opencc.OpenCC("t2s")


def _jsonp(text: str) -> dict:
    m = re.search(r"\((\{.*\})\)\s*;?\s*$", text, re.S)
    return json.loads(m.group(1)) if m else {}


def hkex_lookup(query: str, lang: str = "EN") -> list[dict]:
    """Tra mã/tên ngắn trên HKEXnews → [{stockId, code, name}]. lang: EN | ZH."""
    url = (f"{HKEX}/search/prefix.do?callback=cb&lang={lang}&type=A&market=SEHK&name="
           + urllib.parse.quote(query))
    r = requests.get(url, headers=UA, timeout=30)
    r.raise_for_status()
    return _jsonp(r.text).get("stockInfo", [])


def resolve(query: str) -> dict | None:
    """Định danh doanh nghiệp niêm yết HK: trả mã, tên tiếng Anh, tên phồn thể và giản thể.
    Chỉ trả kết quả khi khớp duy nhất (tránh chọn nhầm khi có nhiều mã, ví dụ cổ phiếu RMB counter)."""
    hits = [h for h in hkex_lookup(query, "EN") if not h["name"].endswith("-R")]
    if not hits and re.search(r"[一-鿿]", query):
        hits = hkex_lookup(query, "ZH")
    if not hits:
        return None
    exact = [h for h in hits if query.upper() in (h["name"].upper(), h["code"], h["code"].lstrip("0"))]
    if len(hits) > 1 and len(exact) != 1:
        return {"ambiguous": True, "candidates": hits}
    h = (exact or hits)[0]
    zh = next((x["name"] for x in hkex_lookup(h["code"], "ZH") if x["code"] == h["code"]), None)
    return {"ambiguous": False, "stockId": h["stockId"], "code": h["code"], "name_en": h["name"],
            "name_zh_hant": zh, "name_zh_hans": _T2S.convert(zh) if zh else None,
            "source": f"{HKEX}/search/prefix.do", "accessed_at": now_iso()}


def hkex_filings(stock_id: int, from_date: str, to_date: str, title: str = "", rows: int = 100) -> list[dict]:
    """Danh sách công bố thông tin (YYYYMMDD). Trả về [{date, title, long_text, url}]."""
    q = {"sortDir": 0, "sortByOptions": "DateTime", "category": 0, "market": "SEHK", "stockId": stock_id,
         "documentType": -1, "fromDate": from_date, "toDate": to_date, "title": title, "searchType": 0,
         "t1code": -2, "t2Gcode": -2, "t2code": -2, "rowRange": rows, "lang": "E"}
    r = requests.get(f"{HKEX}/search/titleSearchServlet.do?" + urllib.parse.urlencode(q), headers=UA, timeout=60)
    r.raise_for_status()
    data = json.loads(json.loads(r.text).get("result") or "[]")
    return [{"date": d["DATE_TIME"], "title": d["TITLE"], "long_text": d["LONG_TEXT"],
             "url": HKEX + d["FILE_LINK"], "size": d.get("FILE_INFO")} for d in data]


def download(url: str, dest_dir: str | Path) -> dict:
    """Tải tài liệu gốc (chỉ GET), lưu kèm SHA-256 và thời điểm truy cập."""
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, headers=UA, timeout=120)
    r.raise_for_status()
    p = dest / url.rsplit("/", 1)[-1]
    p.write_bytes(r.content)
    return {"path": str(p), "url": url, "sha256": hashlib.sha256(r.content).hexdigest(),
            "bytes": len(r.content), "accessed_at": now_iso()}


def pdf_text(path: str | Path, max_pages: int | None = None) -> str:
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        pages = pdf.pages[:max_pages] if max_pages else pdf.pages
        return "\n\n".join(f"--- page {i} ---\n{p.extract_text() or ''}" for i, p in enumerate(pages, 1))


def legal_names_from_filing(text: str) -> dict:
    """Lấy tên pháp nhân đầy đủ (EN + chữ Hán) từ phần đầu tài liệu công bố HKEX."""
    head = "\n".join(text.splitlines()[:40])
    en = re.search(r"^([A-Z][A-Za-z0-9&.,()' \-]+?(?:Co\.,? ?Ltd\.?|Company Limited|Limited|Inc\.|Corporation))\s*$", head, re.M)
    zh = re.search(r"^([一-鿿（）()]+(?:股份有限公司|有限公司|集團|集团))\s*$", head, re.M)
    return {"legal_en": en.group(1).strip() if en else None,
            "legal_zh_hant": zh.group(1) if zh else None,
            "legal_zh_hans": _T2S.convert(zh.group(1)) if zh else None}
