"""SK-11 / P4-02 Kho tri thức: lưu claim của mọi nhiệm vụ, tìm lại, tái sử dụng có kiểm soát độ cũ.

python -m aiic.kb ingest projects/<mã>          # lưu/cập nhật một nhiệm vụ
python -m aiic.kb search "<từ khóa>"            # tìm claim cũ
python -m aiic.kb stale                         # liệt kê claim quá hạn
python -m aiic.kb reuse "<từ khóa>" projects/<mã mới>   # chép claim cũ sang nhiệm vụ mới

Quy tắc độ cũ (TTL):
- Sàng lọc trừng phạt (topic dd.sanctions): 30 ngày — danh sách thay đổi liên tục.
- Số liệu có giá trị (tài chính, thị trường, vốn, công suất…): 180 ngày.
- Thông tin định danh/pháp lý/sự kiện: 365 ngày.
Claim tái sử dụng KHÔNG giữ nguyên trạng thái một cách mù quáng: claim quá hạn → UNVERIFIED + ghi chú
"QUÁ HẠN"; claim VERIFIED nhờ đối chứng chéo (không phải nguồn hạng A) → UNVERIFIED vì đối chứng không đi kèm.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .ledger import Claim, read_ledger, write_ledger, validate_row

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "knowledge" / "kb.sqlite"
VN = timezone(timedelta(hours=7))


def connect(db: Path = DB) -> sqlite3.Connection:
    db.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db)
    cols = [r[1] for r in con.execute("PRAGMA table_info(claims)")]
    if cols and "data" not in cols:            # nâng cấp lược đồ cũ
        con.execute("DROP TABLE claims")
    con.execute("""CREATE TABLE IF NOT EXISTS claims (
        project TEXT, claim_id TEXT, entity TEXT, statement TEXT, topic TEXT, status TEXT,
        source_tier TEXT, accessed_at TEXT, data TEXT, PRIMARY KEY (project, claim_id))""")
    con.execute("CREATE TABLE IF NOT EXISTS projects (project TEXT PRIMARY KEY, path TEXT, ingested_at TEXT)")
    return con


def ingest(pdir: str | Path, db: Path = DB) -> int:
    pdir = Path(pdir)
    con = connect(db)
    claims = read_ledger(pdir / "ledger.csv")
    con.execute("DELETE FROM claims WHERE project=?", (pdir.name,))
    con.executemany("INSERT INTO claims VALUES (?,?,?,?,?,?,?,?,?)",
                    [(pdir.name, c.claim_id, c.entity, c.statement, c.topic, c.status, c.source_tier,
                      c.accessed_at, json.dumps(asdict(c), ensure_ascii=False)) for c in claims])
    con.execute("INSERT OR REPLACE INTO projects VALUES (?,?,datetime('now'))", (pdir.name, str(pdir)))
    con.commit()
    return len(claims)


def ttl_days(c: Claim) -> int:
    if "dd.sanctions" in c.topic:
        return 30
    if c.value and c.status != "ANALYSIS":
        return 180
    return 365


def age_days(c: Claim, now: datetime | None = None) -> float | None:
    if not c.accessed_at:
        return None
    now = now or datetime.now(VN)
    return (now - datetime.fromisoformat(c.accessed_at)).total_seconds() / 86400


def is_stale(c: Claim, now: datetime | None = None) -> bool:
    a = age_days(c, now)
    return a is not None and a > ttl_days(c)


def _claims(rows) -> list[tuple[str, Claim]]:
    return [(p, Claim(**json.loads(d))) for p, d in rows]


def search(term: str, db: Path = DB, include_analysis: bool = True) -> list[tuple[str, Claim]]:
    con = connect(db)
    like = f"%{term}%"
    rows = con.execute("SELECT project, data FROM claims WHERE entity LIKE ? OR statement LIKE ? ORDER BY accessed_at DESC",
                       (like, like)).fetchall()
    out = _claims(rows)
    return out if include_analysis else [(p, c) for p, c in out if c.status != "ANALYSIS"]


def stale(db: Path = DB, now: datetime | None = None) -> list[tuple[str, Claim]]:
    con = connect(db)
    return [(p, c) for p, c in _claims(con.execute("SELECT project, data FROM claims").fetchall()) if is_stale(c, now)]


def reuse(term: str, new_project: str | Path, db: Path = DB, now: datetime | None = None) -> dict:
    """Chép claim dữ kiện (không chép nhận định) liên quan tới `term` sang sổ của nhiệm vụ mới."""
    new_project = Path(new_project)
    lg = new_project / "ledger.csv"
    existing = read_ledger(lg) if lg.exists() else []
    n = max([int(c.claim_id.split("-")[1]) for c in existing] or [0])
    seen = {(c.source_url, c.statement) for c in existing}
    stats = {"copied": 0, "stale": 0, "downgraded": 0, "skipped": 0}
    for proj, c in search(term, db, include_analysis=False):
        if proj == new_project.name or (c.source_url, c.statement) in seen:
            stats["skipped"] += 1
            continue
        n += 1
        notes = [f"TÁI SỬ DỤNG từ {proj} {c.claim_id}"]
        status = c.status
        if is_stale(c, now):
            status, notes = "UNVERIFIED", notes + [f"QUÁ HẠN ({age_days(c, now):.0f} ngày > {ttl_days(c)}) — cần kiểm lại"]
            stats["stale"] += 1
        elif status == "VERIFIED" and c.source_tier != "A":
            status, notes = "UNVERIFIED", notes + ["Đã xác minh chéo ở nhiệm vụ gốc; đối chứng không được chép theo"]
            stats["downgraded"] += 1
        new = Claim(**{**asdict(c), "claim_id": f"C-{n:04d}", "status": status, "corroborated_by": "",
                       "based_on": "", "evidence_path": f"{proj}/{c.evidence_path}" if c.evidence_path else "",
                       "notes": "; ".join(notes + ([c.notes] if c.notes else []))})
        if validate_row(new):
            stats["skipped"] += 1
            n -= 1
            continue
        existing.append(new)
        seen.add((c.source_url, c.statement))
        stats["copied"] += 1
    write_ledger(lg, existing)
    return stats


def projects(db: Path = DB) -> list[dict]:
    con = connect(db)
    out = []
    for p, path, at in con.execute("SELECT project, path, ingested_at FROM projects ORDER BY project DESC"):
        st = dict(con.execute("SELECT status, COUNT(*) FROM claims WHERE project=? GROUP BY status", (p,)).fetchall())
        ents = [r[0] for r in con.execute("SELECT entity, COUNT(*) c FROM claims WHERE project=? GROUP BY entity ORDER BY c DESC LIMIT 6", (p,))]
        out.append({"project": p, "path": path, "ingested_at": at, "status": st, "entities": ents})
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "ingest":
        print(f"Đã lưu {ingest(sys.argv[2])} claim")
    elif cmd == "search":
        for p, c in search(sys.argv[2]):
            print(f"{p} | {c.claim_id} | {c.status} | {'QUÁ HẠN' if is_stale(c) else 'còn hạn'} | {c.statement[:90]}")
    elif cmd == "stale":
        for p, c in stale():
            print(f"{p} | {c.claim_id} | {age_days(c):.0f}/{ttl_days(c)} ngày | {c.statement[:90]}")
    elif cmd == "reuse":
        print(reuse(sys.argv[2], sys.argv[3]))
    elif cmd == "projects":
        print(json.dumps(projects(), ensure_ascii=False, indent=1))
