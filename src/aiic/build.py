"""Bộ dựng sổ bằng chứng dùng chung cho mọi nhiệm vụ (rút từ ca thử Chery × Geleximco).

    from aiic.build import Builder
    b = Builder("projects/<mã>")
    b.add_page("P01", url, title, stem)            # trang đã chụp: evidence/pages/<stem>.txt
    c1 = b.page("P01", entity, statement, quote, tier="B", value=..., unit=..., period=...)
    c2 = b.doc(path_txt, url, title, entity, statement, quote, tier="A")
    c3 = b.search(entity, statement, url, title, tier, summary, ...)
    a1 = b.analysis(entity, statement, "C-0001;C-0002")
    b.finish()

Quy tắc giữ nguyên: trích dẫn phải có nguyên văn trong văn bản đã lưu (verify_quote), tóm tắt tìm kiếm không bao giờ
VERIFIED, đối chứng chéo hai chiều được áp dụng ở finish().
"""
from __future__ import annotations

import shutil
from pathlib import Path

from .evidence import capture_page, save_text_evidence, verify_quote
from .ledger import add_claim, propagate_corroboration, write_ledger


class Builder:
    def __init__(self, pdir: str | Path, reset: bool = True):
        self.dir = Path(pdir)
        self.lg = self.dir / "ledger.csv"
        self.ev = self.dir / "evidence"
        (self.ev / "pages").mkdir(parents=True, exist_ok=True)
        if reset:
            write_ledger(self.lg, [])
            for sub in ("quotes", "search"):
                shutil.rmtree(self.ev / sub, ignore_errors=True)
        self.pages: dict[str, tuple[str, str, str]] = {}
        self.n = 0

    # ---- nguồn
    def add_page(self, pid: str, url: str, title: str, stem: str, capture: bool = True, wait_ms: int = 0):
        txt = self.ev / "pages" / f"{stem}.txt"
        if capture and not txt.exists():
            if not capture_page(self.ev / "pages", stem, url, wait_ms=wait_ms):
                raise SystemExit(f"Không chụp được trang {pid}: {url}")
        self.pages[pid] = (url, title, stem)

    def _base(self, **kw) -> str:
        self.n += 1
        return add_claim(self.lg, **kw).claim_id

    def page(self, pid, entity, statement, quote, tier="B", status="UNVERIFIED", corr="", language="vi", **kw):
        url, title, stem = self.pages[pid]
        txt = self.ev / "pages" / f"{stem}.txt"
        if not verify_quote(txt, quote):
            raise SystemExit(f"Trích dẫn KHÔNG có trong trang {pid}: {quote[:90]}")
        q = save_text_evidence(self.ev / "quotes", f"{pid}-{self.n + 1:04d}", url, quote, tool="playwright-capture", title=title)
        return self._base(entity=entity, statement=statement, source_url=url, source_title=title, source_tier=tier,
                          evidence_path=f"evidence/pages/{stem}.png; {q.relative_to(self.dir)}", collected_via="capture",
                          status=status, corroborated_by=corr, language=language, **kw)

    def doc(self, txt_path, url, title, entity, statement, quote, tier="A", status=None, language="vi", corr="", **kw):
        txt_path = Path(txt_path)
        if not verify_quote(txt_path, quote):
            raise SystemExit(f"Trích dẫn KHÔNG có trong tài liệu {txt_path.name}: {quote[:90]}")
        q = save_text_evidence(self.ev / "quotes", f"DOC-{self.n + 1:04d}", url, quote, tool="document", title=title)
        pdf = txt_path.with_suffix(".pdf")
        evp = f"{pdf.relative_to(self.dir) if pdf.exists() and self.dir in pdf.parents else txt_path.name}; {q.relative_to(self.dir)}"
        return self._base(entity=entity, statement=statement, source_url=url, source_title=title, source_tier=tier,
                          evidence_path=evp, collected_via="document",
                          status=status or ("VERIFIED" if tier == "A" else "UNVERIFIED"),
                          corroborated_by=corr, language=language, **kw)

    def search(self, entity, statement, url, title, tier, summary, language="vi", **kw):
        q = save_text_evidence(self.ev / "search", f"S-{self.n + 1:04d}", url, summary, tool="websearch", title=title)
        return self._base(entity=entity, statement=statement, source_url=url, source_title=title, source_tier=tier,
                          evidence_path=str(q.relative_to(self.dir)), collected_via="websearch", status="UNVERIFIED",
                          language=language, **kw)

    def analysis(self, entity, statement, based_on, conf="medium", notes="", topic=""):
        return self._base(entity=entity, statement=statement, status="ANALYSIS", based_on=based_on, confidence=conf,
                          notes=notes, topic=topic)

    def finish(self) -> int:
        up = propagate_corroboration(self.lg)
        print(f"Đối chứng hai chiều: nâng {up} claim; tổng {self.n} claim → {self.lg}")
        return self.n
