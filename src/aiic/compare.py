"""So sánh nhiều đối tượng: chép claim từ các hồ sơ đã nghiệm thu sang hồ sơ so sánh.

Claim được chép nguyên nguồn, ngày truy cập, trạng thái; evidence_path trỏ về thư mục hồ sơ gốc.
Claim nhận định (ANALYSIS) được chép kèm toàn bộ claim căn cứ (đệ quy) và đánh số lại tham chiếu.
Sau khi chép xong, gọi finalize_notes() để đổi mã claim trong ghi chú sang mã mới.
"""
from __future__ import annotations

import re
from pathlib import Path

from .ledger import add_claim, read_ledger, write_ledger

ROOT = Path(__file__).resolve().parents[2]
ID = re.compile(r"C-\d{4}")
TAG = re.compile(r"^\[Chép từ (\S+) (C-\d{4})\] ?")


def _refs(s: str) -> list[str]:
    return [x.strip() for x in (s or "").replace(",", ";").split(";") if x.strip().startswith("C-")]


def import_claims(dst_ledger: str | Path, src_project: str, ids: list[str], cache: dict) -> dict[str, str]:
    """Chép các claim `ids` (kèm phụ thuộc) từ projects/<src_project>/ledger.csv. Trả về {id cũ: id mới}."""
    src = {c.claim_id: c for c in read_ledger(ROOT / "projects" / src_project / "ledger.csv")}
    mapping = cache.setdefault(src_project, {})

    if "_next" not in cache:
        dst = Path(dst_ledger)
        have = read_ledger(dst) if dst.exists() else []
        cache["_next"] = max([int(c.claim_id[2:]) for c in have] or [0]) + 1

    def copy(cid: str) -> str:
        if cid in mapping:  # đã cấp mã (kể cả đang chép dở — xác nhận chéo hai chiều)
            return mapping[cid]
        if cid not in src:
            raise KeyError(f"{src_project}: không có {cid}")
        c = src[cid]
        mapping[cid] = f"C-{cache['_next']:04d}"
        cache["_next"] += 1
        for d in _refs(c.based_on) + _refs(c.corroborated_by):
            copy(d)
        remap = lambda s: ";".join(mapping[x] for x in _refs(s))  # noqa: E731
        ev = "; ".join(f"projects/{src_project}/{p.strip()}" for p in c.evidence_path.split(";") if p.strip())
        kw = {k: v for k, v in c.__dict__.items() if k != "claim_id"}
        kw.update(claim_id=mapping[cid], based_on=remap(c.based_on), corroborated_by=remap(c.corroborated_by),
                  evidence_path=ev, notes=f"[Chép từ {src_project} {cid}] {c.notes}".strip())
        add_claim(dst_ledger, **kw)
        return mapping[cid]

    for i in ids:
        copy(i)
    return {i: mapping[i] for i in ids}


def finalize_notes(dst_ledger: str | Path, cache: dict) -> None:
    """Đổi mã claim trong ghi chú sang mã mới; mã chưa chép ghi rõ là mã của hồ sơ gốc."""
    claims = read_ledger(dst_ledger)
    claims.sort(key=lambda c: c.claim_id)
    for c in claims:
        m = TAG.match(c.notes)
        if not m:
            continue
        proj, rest = m.group(1), c.notes[m.end():]
        mp = cache.get(proj, {})
        rest = ID.sub(lambda x: mp.get(x.group(0), f"{x.group(0)} (hồ sơ {proj})"), rest)
        c.notes = f"Chép từ {proj} {m.group(2)}." + (f" {rest}" if rest else "")
    write_ledger(dst_ledger, claims)
