"""P2-03 (mở rộng) Sàng lọc danh sách trừng phạt UN / EU / UK từ tệp gốc chính thức.

- `download(cache_dir)`: tải tệp gốc, lưu kèm SHA-256, ngày tạo danh sách, thời điểm truy cập.
- `load(cache_dir)`: đọc tên + bí danh của mọi đối tượng.
- `screen(query, records)`: so khớp tên đã chuẩn hóa (bỏ dấu, hoa thường, hậu tố pháp lý);
  với tên chữ Hán: khớp chuỗi trực tiếp. Trả về danh sách kết quả kèm điểm để người rà soát.

OFAC (Mỹ) tra qua trang chính thức bằng aiic.redflags.ofac_search.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import unicodedata
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
from pathlib import Path

from .ledger import now_iso

SOURCES = {
    "UN": {"url": "https://scsanctions.un.org/resources/xml/en/consolidated.xml", "file": "un.xml",
           "title": "UN Security Council Consolidated List"},
    "EU": {"url": "https://webgate.ec.europa.eu/fsd/fsf/public/files/xmlFullSanctionsList_1_1/content?token=dG9rZW4tMjAxNw",
           "file": "eu.xml", "title": "EU Consolidated Financial Sanctions List"},
    "UK": {"url": "https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.xml", "file": "uk.xml",
           "title": "UK Sanctions List (FCDO)"},
}
LEGAL = {"co", "ltd", "limited", "llc", "jsc", "inc", "corp", "corporation", "company", "group", "plc", "sa", "de", "cv",
         "cong", "ty", "tnhh", "cp", "co phan", "tap", "doan", "the", "and", "of"}
CJK = re.compile(r"[一-鿿]")


def download(cache_dir: str | Path) -> dict:
    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    meta = {}
    for key, s in SOURCES.items():
        out = cache / s["file"]
        r = subprocess.run(["curl", "-sS", "-L", "-m", "300", "-A", "Mozilla/5.0", "-o", str(out), s["url"]],
                           capture_output=True, text=True)
        ok = r.returncode == 0 and out.exists() and out.stat().st_size > 10000
        head = out.read_text(encoding="utf-8", errors="ignore")[:600] if ok else ""
        m = re.search(r'(?:dateGenerated|generationDate)="([^"]+)"|<DateGenerated>([^<]+)<', head)
        meta[key] = {"ok": ok, "url": s["url"], "title": s["title"], "accessed_at": now_iso(),
                     "generated": (m.group(1) or m.group(2)) if m else None,
                     "sha256": hashlib.sha256(out.read_bytes()).hexdigest() if ok else None,
                     "bytes": out.stat().st_size if ok else 0}
    (cache / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1]


def _load_un(path: Path) -> list[dict]:
    out = []
    for kind in ("INDIVIDUAL", "ENTITY"):
        for el in ET.parse(path).getroot().iter(kind):
            parts = [el.findtext(t) or "" for t in ("FIRST_NAME", "SECOND_NAME", "THIRD_NAME", "FOURTH_NAME")]
            ref = el.findtext("REFERENCE_NUMBER") or el.findtext("DATAID")
            prog = el.findtext("UN_LIST_TYPE") or ""
            names = [" ".join(p for p in parts if p).strip()]
            names += [a.findtext("ALIAS_NAME") or "" for a in el.iter(f"{kind}_ALIAS")]
            nonlatin = el.findtext("NAME_ORIGINAL_SCRIPT")
            if nonlatin:
                names.append(nonlatin)
            for n in filter(None, names):
                out.append({"list": "UN", "id": ref, "name": n, "type": kind.lower(), "programme": prog})
    return out


def _load_eu(path: Path) -> list[dict]:
    out = []
    for _, el in ET.iterparse(path, events=("end",)):
        if _strip_ns(el.tag) != "sanctionEntity":
            continue
        ref = el.get("euReferenceNumber") or el.get("logicalId")
        prog = ""
        for ch in el:
            t = _strip_ns(ch.tag)
            if t == "regulation":
                prog = ch.get("programme") or prog
            if t == "nameAlias" and ch.get("wholeName"):
                out.append({"list": "EU", "id": ref, "name": ch.get("wholeName"), "type": "", "programme": prog})
        el.clear()
    return out


def _load_uk(path: Path) -> list[dict]:
    out = []
    for _, el in ET.iterparse(path, events=("end",)):
        if _strip_ns(el.tag) != "Designation":
            continue
        uid = el.findtext("UniqueID")
        prog = el.findtext("RegimeName") or ""
        typ = el.findtext("IndividualEntityShip") or ""
        for n in el.iter("Name"):
            full = " ".join(filter(None, (n.findtext(f"Name{i}") for i in (1, 2, 3, 4, 5, 6)))).strip()
            if full:
                out.append({"list": "UK", "id": uid, "name": full, "type": typ, "programme": prog})
        for n in el.iter("NonLatinName"):
            v = n.findtext("NameNonLatinScript")
            if v:
                out.append({"list": "UK", "id": uid, "name": v, "type": typ, "programme": prog})
        el.clear()
    return out


def load(cache_dir: str | Path) -> list[dict]:
    cache = Path(cache_dir)
    recs = []
    for key, fn in (("UN", _load_un), ("EU", _load_eu), ("UK", _load_uk)):
        p = cache / SOURCES[key]["file"]
        if p.exists():
            recs += fn(p)
    for r in recs:
        r["norm"] = normalize(r["name"])
        r["tokens"] = set(tokens(r["norm"]))
    return recs


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return re.sub(r"[^0-9a-z一-鿿]+", " ", s).strip()


def tokens(norm: str) -> list[str]:
    return [t for t in norm.split() if t not in LEGAL and len(t) >= 2]


def screen(query: str, records: list[dict], threshold: float = 0.88) -> list[dict]:
    q = normalize(query)
    hits = []
    if CJK.search(q):
        qc = q.replace(" ", "")
        for r in records:
            if CJK.search(r["norm"]) and (qc in r["norm"].replace(" ", "") or r["norm"].replace(" ", "") in qc):
                hits.append({**_pub(r), "score": 1.0, "why": "khớp chuỗi chữ Hán"})
        return hits
    qt = set(tokens(q))
    if not qt:
        return []
    for r in records:
        if not (qt & r["tokens"]):
            continue
        cov = len(qt & r["tokens"]) / len(qt)                  # tỷ lệ từ của truy vấn có trong tên
        prec = len(qt & r["tokens"]) / max(len(r["tokens"]), 1)  # tỷ lệ từ của tên có trong truy vấn
        ratio = SequenceMatcher(None, " ".join(sorted(qt)), " ".join(sorted(r["tokens"]))).ratio()
        score = max(ratio, (cov + prec) / 2)
        why = f"phủ từ {cov:.0%}/{prec:.0%}, tương đồng {ratio:.2f}"
        if len(qt) >= 2 and cov == 1.0 and score < threshold:
            # Ưu tiên không bỏ sót: mọi từ của truy vấn đều có trong tên → luôn đưa ra cho người rà soát
            score, why = threshold, "chứa đủ mọi từ của truy vấn — " + why
        if score >= threshold:
            hits.append({**_pub(r), "score": round(score, 3), "why": why})
    return sorted(hits, key=lambda h: -h["score"])


def _pub(r: dict) -> dict:
    return {k: r[k] for k in ("list", "id", "name", "type", "programme")}
