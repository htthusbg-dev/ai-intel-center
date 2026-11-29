"""SK-11 knowledge-base: chỉ mục SQLite cho thực thể, claim, nguồn qua các nhiệm vụ.

python -m aiic.kb ingest projects/<mã>
python -m aiic.kb search "<từ khóa>"
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from .ledger import read_ledger

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "knowledge" / "kb.sqlite"


def connect(db: Path = DB) -> sqlite3.Connection:
    db.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db)
    con.execute("""CREATE TABLE IF NOT EXISTS claims (
        project TEXT, claim_id TEXT, entity TEXT, statement TEXT, value TEXT, unit TEXT, period TEXT,
        source_url TEXT, source_tier TEXT, accessed_at TEXT, status TEXT, notes TEXT,
        PRIMARY KEY (project, claim_id))""")
    con.execute("CREATE TABLE IF NOT EXISTS projects (project TEXT PRIMARY KEY, path TEXT, ingested_at TEXT)")
    return con


def ingest(pdir: str | Path, db: Path = DB) -> int:
    pdir = Path(pdir)
    con = connect(db)
    claims = read_ledger(pdir / "ledger.csv")
    con.execute("DELETE FROM claims WHERE project=?", (pdir.name,))
    con.executemany("INSERT INTO claims VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    [(pdir.name, c.claim_id, c.entity, c.statement, c.value, c.unit, c.period, c.source_url,
                      c.source_tier, c.accessed_at, c.status, c.notes) for c in claims])
    con.execute("INSERT OR REPLACE INTO projects VALUES (?,?,datetime('now'))", (pdir.name, str(pdir)))
    con.commit()
    return len(claims)


def search(term: str, db: Path = DB) -> list[tuple]:
    con = connect(db)
    like = f"%{term}%"
    return con.execute("""SELECT project, claim_id, status, entity, statement, period, accessed_at, source_url
                          FROM claims WHERE entity LIKE ? OR statement LIKE ? ORDER BY accessed_at DESC""",
                       (like, like)).fetchall()


if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "ingest":
        print(f"Đã lưu {ingest(arg)} claim")
    else:
        for row in search(arg):
            print(" | ".join(str(x) for x in row))
