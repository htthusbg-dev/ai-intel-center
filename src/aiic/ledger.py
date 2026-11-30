"""Sổ bằng chứng (Claim Ledger) — lõi của nguyên tắc "không có nguồn, không có số liệu".

Mỗi dòng là một claim. Hàm `validate_row` áp dụng Hiến chương mục 2.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field, asdict, fields
from datetime import datetime
from pathlib import Path

TIERS = {"A", "B", "C"}
STATUSES = {"VERIFIED", "UNVERIFIED", "ANALYSIS"}
CONFIDENCE = {"high", "medium", "low"}


@dataclass
class Claim:
    claim_id: str                 # ví dụ C-0001
    entity: str                   # thực thể liên quan (pháp nhân, KCN, ngành...)
    statement: str                # nội dung thông tin
    value: str = ""               # giá trị (nếu là số liệu)
    unit: str = ""                # đơn vị (USD, ha, xe/năm...)
    period: str = ""              # kỳ dữ liệu (2025, Q3/2026...)
    source_url: str = ""          # URL nguồn (trống chỉ khi ANALYSIS)
    source_title: str = ""
    source_tier: str = ""         # A/B/C (trống chỉ khi ANALYSIS)
    language: str = ""            # vi / zh-Hans / zh-Hant / en
    accessed_at: str = ""         # ISO 8601, ví dụ 2026-11-29T10:30:00+07:00
    evidence_path: str = ""       # đường dẫn ảnh chụp/PDF trong evidence/
    collected_via: str = ""       # websearch / web-fetch / capture / document / manual
    status: str = "UNVERIFIED"    # VERIFIED / UNVERIFIED / ANALYSIS
    confidence: str = "low"       # high / medium / low
    based_on: str = ""            # claim_id căn cứ (bắt buộc với ANALYSIS), cách nhau bởi ;
    corroborated_by: str = ""     # claim_id cùng nội dung từ nguồn khác
    notes: str = ""               # mâu thuẫn, lưu ý
    topic: str = ""               # mã trường hồ sơ chuẩn, ví dụ kcn.area, fdi.capital (config/profiles/*.yaml)

    @classmethod
    def columns(cls) -> list[str]:
        return [f.name for f in fields(cls)]


def validate_row(c: Claim) -> list[str]:
    """Trả về danh sách lỗi; rỗng nghĩa là hợp lệ."""
    errs: list[str] = []
    if not c.claim_id or not c.statement:
        errs.append("thiếu claim_id hoặc statement")
    if c.status not in STATUSES:
        errs.append(f"status không hợp lệ: {c.status!r}")
    if c.confidence and c.confidence not in CONFIDENCE:
        errs.append(f"confidence không hợp lệ: {c.confidence!r}")

    if c.status == "ANALYSIS":
        if not c.based_on:
            errs.append("ANALYSIS phải có based_on (claim_id căn cứ)")
        return errs

    # Dữ kiện (VERIFIED/UNVERIFIED) bắt buộc có nguồn
    if not c.source_url.startswith(("http://", "https://")):
        errs.append("thiếu source_url hợp lệ")
    if c.source_tier not in TIERS:
        errs.append(f"source_tier không hợp lệ: {c.source_tier!r}")
    try:
        datetime.fromisoformat(c.accessed_at)
    except ValueError:
        errs.append(f"accessed_at không đúng ISO 8601: {c.accessed_at!r}")
    if c.value and not c.period:
        errs.append("số liệu phải ghi kỳ dữ liệu (period)")
    if c.status == "VERIFIED" and c.collected_via == "websearch":
        errs.append("VERIFIED không được dựa trên tóm tắt của công cụ tìm kiếm; phải đọc trang/tài liệu gốc")
    if c.status == "VERIFIED" and c.source_tier != "A" and not c.corroborated_by:
        errs.append("VERIFIED cần nguồn hạng A, hoặc corroborated_by với nguồn B độc lập")
    return errs


def read_ledger(path: str | Path) -> list[Claim]:
    with open(path, newline="", encoding="utf-8") as f:
        return [Claim(**{k: (v or "") for k, v in row.items() if k in Claim.columns()})
                for row in csv.DictReader(f)]


def write_ledger(path: str | Path, claims: list[Claim]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=Claim.columns())
        w.writeheader()
        for c in claims:
            w.writerow(asdict(c))


def validate_ledger(path: str | Path) -> dict[str, list[str]]:
    """Kiểm tra toàn bộ sổ; trả về {claim_id: [lỗi]} cho các dòng lỗi."""
    claims = read_ledger(path)
    report: dict[str, list[str]] = {}
    ids = [c.claim_id for c in claims]
    for c in claims:
        errs = validate_row(c)
        if ids.count(c.claim_id) > 1:
            errs.append("claim_id bị trùng")
        for ref in filter(None, (c.based_on + ";" + c.corroborated_by).split(";")):
            if ref.strip() not in ids:
                errs.append(f"tham chiếu tới claim không tồn tại: {ref.strip()}")
        if errs:
            report[c.claim_id or "<trống>"] = errs
    return report


def now_iso() -> str:
    from datetime import timedelta, timezone
    return datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds")


def add_claim(path: str | Path, **kw) -> Claim:
    """Thêm claim với ID tự tăng; từ chối nếu vi phạm quy tắc."""
    path = Path(path)
    claims = read_ledger(path) if path.exists() else []
    n = max([int(c.claim_id.split("-")[1]) for c in claims if c.claim_id.startswith("C-")] or [0]) + 1
    kw.setdefault("claim_id", f"C-{n:04d}")
    if kw.get("status", "UNVERIFIED") != "ANALYSIS":
        kw.setdefault("accessed_at", now_iso())
    c = Claim(**kw)
    errs = validate_row(c)
    if errs:
        raise ValueError(f"Claim không hợp lệ: {'; '.join(errs)}")
    claims.append(c)
    write_ledger(path, claims)
    return c


def update_claim(path: str | Path, claim_id: str, **changes) -> Claim:
    claims = read_ledger(path)
    for c in claims:
        if c.claim_id == claim_id:
            for k, v in changes.items():
                setattr(c, k, v)
            errs = validate_row(c)
            if errs:
                raise ValueError(f"{claim_id}: {'; '.join(errs)}")
            write_ledger(path, claims)
            return c
    raise KeyError(claim_id)


if __name__ == "__main__":
    import sys
    rep = validate_ledger(sys.argv[1])
    for cid, errs in rep.items():
        print(cid, "→", "; ".join(errs))
    print("OK" if not rep else f"{len(rep)} dòng lỗi")
    sys.exit(1 if rep else 0)


def propagate_corroboration(path: str | Path) -> int:
    """Đối chứng là quan hệ hai chiều: nếu claim X (VERIFIED, đọc trực tiếp) được đối chứng bởi Y,
    thì Y cũng được nâng VERIFIED khi Y đọc trực tiếp (không phải tóm tắt tìm kiếm) và có hạng A/B."""
    claims = read_ledger(path)
    by_id = {c.claim_id: c for c in claims}
    changed = 0
    for c in claims:
        if c.status != "VERIFIED":
            continue
        for ref in filter(None, (r.strip() for r in c.corroborated_by.split(";"))):
            y = by_id.get(ref)
            if y and y.status == "UNVERIFIED" and y.collected_via not in ("websearch", "") and y.source_tier in ("A", "B"):
                y.status = "VERIFIED"
                y.corroborated_by = ";".join(filter(None, [y.corroborated_by, c.claim_id]))
                changed += 1
    write_ledger(path, claims)
    return changed
