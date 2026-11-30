"""SK-10 report-export: report.md + ledger.csv → DOCX, XLSX, PDF, PPTX.

Chỉ xuất bản chính thức khi QA đạt (SK-12). `--draft` xuất bản nháp có đóng dấu.

Dùng:  python -m aiic.export projects/<mã việc> [--draft] [--formats docx,xlsx,pdf,pptx]
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.util import Inches, Pt as PPt

from . import design
from .ledger import read_ledger
from .qa import TAG, run_qa

ICON = {"VERIFIED": "✅", "UNVERIFIED": "⚠️", "ANALYSIS": "💡"}
STATUS_VI = {"VERIFIED": "Đã xác minh", "UNVERIFIED": "Chưa xác minh", "ANALYSIS": "Nhận định phân tích"}
LATIN_FONT, CJK_FONT = "Arial", "WenQuanYi Zen Hei"
DRAFT_MARK = "BẢN NHÁP — CHƯA QUA KIỂM SOÁT CHẤT LƯỢNG"


def _render_tags(text: str, claims: dict) -> str:
    def rep(m):
        parts = []
        for cid in [x.strip() for x in m.group(1).split(";")]:
            c = claims.get(cid)
            parts.append(f"{cid.replace('C-', 'C')}{ICON.get(c.status, '') if c else '?'}")
        return "[" + ", ".join(parts) + "]"
    return TAG.sub(rep, text).replace("<!-- qa:skip -->", "").rstrip()


def _parse_md(md: str):
    """Trả về list block: (kind, payload). kind ∈ h1,h2,h3,p,li,table,quote"""
    blocks, table = [], []
    for raw in md.splitlines():
        line = raw.rstrip()
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                table.append(cells)
            continue
        if table:
            blocks.append(("table", table))
            table = []
        if not line.strip():
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            blocks.append((f"h{len(m.group(1))}", m.group(2)))
        elif re.match(r"^\s*[-*]\s+", line):
            level = (len(line) - len(line.lstrip())) // 2
            blocks.append(("li", (level, re.sub(r"^\s*[-*]\s+", "", line))))
        elif line.startswith(">"):
            blocks.append(("quote", line.lstrip("> ")))
        else:
            blocks.append(("p", line))
    if table:
        blocks.append(("table", table))
    return blocks


def _add_runs(par, text: str, size=None):
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not part:
            continue
        r = par.add_run(part)
        r.bold = i % 2 == 1
        r.font.name = LATIN_FONT
        r._element.rPr.rFonts.set(qn("w:eastAsia"), CJK_FONT)
        if size:
            r.font.size = Pt(size)


def _strip_md(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"\1", text)


def to_docx(pdir: Path, blocks, claims, out: Path, draft: bool, title: str):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = LATIN_FONT, Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), CJK_FONT)
    if draft:
        p = doc.add_paragraph()
        r = p.add_run(DRAFT_MARK)
        r.bold, r.font.color.rgb = True, RGBColor(0xC0, 0x00, 0x00)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for kind, payload in blocks:
        if kind in ("h1", "h2", "h3"):
            h = doc.add_heading(level=int(kind[1]))
            _add_runs(h, _render_tags(payload, claims))
        elif kind == "li":
            level, text = payload
            p = doc.add_paragraph(style="List Bullet 2" if level else "List Bullet")
            _add_runs(p, _render_tags(text, claims))
        elif kind == "quote":
            p = doc.add_paragraph(style="Intense Quote")
            _add_runs(p, _render_tags(payload, claims))
        elif kind == "table":
            rows = payload
            ncol = max(len(r) for r in rows)
            t = doc.add_table(rows=len(rows), cols=ncol)
            t.style = "Light Grid Accent 1"
            for i, row in enumerate(rows):
                for j in range(ncol):
                    cell = t.cell(i, j)
                    cell.text = ""
                    _add_runs(cell.paragraphs[0], _render_tags(row[j] if j < len(row) else "", claims), size=9)
            doc.add_paragraph()
        else:
            _add_runs(doc.add_paragraph(), _render_tags(payload, claims))

    doc.add_heading("Chú giải trạng thái thông tin", level=2)
    for s in ("VERIFIED", "UNVERIFIED", "ANALYSIS"):
        doc.add_paragraph(f"{ICON[s]} {STATUS_VI[s]}", style="List Bullet")
    doc.add_paragraph("Hạng nguồn: A = cơ quan nhà nước/sở giao dịch/công bố chính thức; "
                      "B = báo chí uy tín/tổ chức quốc tế; C = nguồn khác.")
    doc.add_heading("Danh mục nguồn và bằng chứng", level=2)
    cols = ["Mã", "TT", "Hạng", "Nội dung", "Nguồn", "Truy cập"]
    t = doc.add_table(rows=1, cols=len(cols))
    t.style = "Light Grid Accent 1"
    for j, c in enumerate(cols):
        t.cell(0, j).text = c
    for c in claims.values():
        r = t.add_row().cells
        vals = [c.claim_id, ICON[c.status], c.source_tier or "—", c.statement,
                f"{c.source_title}\n{c.source_url}" if c.source_url else f"Căn cứ: {c.based_on}",
                c.accessed_at[:16].replace("T", " ")]
        for j, v in enumerate(vals):
            r[j].text = ""
            _add_runs(r[j].paragraphs[0], v, size=8)
    sec = doc.sections[0]
    footer = sec.footer.paragraphs[0]
    footer.text = f"{title} — {'BẢN NHÁP' if draft else 'Đã qua QA'} — AI Business & Investment Intelligence Center"
    doc.save(out)


def to_xlsx(pdir: Path, claims, qa: dict, out: Path, draft: bool, title: str):
    wb = Workbook()
    ws = wb.active
    ws.title = "Tổng quan"
    s = qa["stats"]
    rows = [("Báo cáo", title), ("Mã việc", pdir.name),
            ("Trạng thái", DRAFT_MARK if draft else "Đã qua QA"),
            ("Tổng claim", s["claims_total"]), ("Đã xác minh", s["verified"]),
            ("Chưa xác minh", s["unverified"]), ("Nhận định", s["analysis"]),
            ("Nguồn hạng A", s["tier_A"]), ("Có tệp bằng chứng", s["with_evidence"])]
    for r in rows:
        ws.append(r)
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 22, 60
    for c in ws["A"]:
        c.font = Font(bold=True)

    head = ["claim_id", "Trạng thái", "Thực thể", "Nội dung", "Giá trị", "Đơn vị", "Kỳ",
            "Hạng", "Tiêu đề nguồn", "URL", "Ngôn ngữ", "Truy cập", "Bằng chứng", "Thu thập qua",
            "Căn cứ", "Đối chứng", "Độ tin cậy", "Ghi chú"]
    ws2 = wb.create_sheet("Sổ bằng chứng")
    ws2.append(head)
    fills = {"VERIFIED": "E2F0D9", "UNVERIFIED": "FFF2CC", "ANALYSIS": "DDEBF7"}
    for c in claims.values():
        ws2.append([c.claim_id, f"{ICON[c.status]} {STATUS_VI[c.status]}", c.entity, c.statement,
                    c.value, c.unit, c.period, c.source_tier, c.source_title, c.source_url,
                    c.language, c.accessed_at, c.evidence_path, c.collected_via, c.based_on, c.corroborated_by,
                    c.confidence, c.notes])
        for cell in ws2[ws2.max_row]:
            cell.fill = PatternFill("solid", fgColor=fills[c.status])
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    widths = [9, 18, 18, 50, 12, 12, 12, 6, 30, 40, 8, 20, 25, 12, 12, 12, 10, 40]
    for i, w in enumerate(widths, 1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    for cell in ws2[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    ws2.freeze_panes = "B2"
    ws2.auto_filter.ref = ws2.dimensions

    ws3 = wb.create_sheet("Nguồn")
    ws3.append(["URL", "Tiêu đề", "Hạng", "Số claim"])
    src: dict[str, list] = {}
    for c in claims.values():
        if c.source_url:
            src.setdefault(c.source_url, [c.source_title, c.source_tier, 0])[2] += 1
    for url, (t, tier, n) in sorted(src.items(), key=lambda x: x[1][1]):
        ws3.append([url, t, tier, n])
    ws3.column_dimensions["A"].width, ws3.column_dimensions["B"].width = 70, 50
    for cell in ws3[1]:
        cell.font = Font(bold=True)

    ws4 = wb.create_sheet("QA")
    ws4.append(["Kết quả", "ĐẠT" if qa["passed"] else "KHÔNG ĐẠT"])
    ws4.append(["Loại", "Vị trí", "Mô tả"])
    for x in qa["issues"]:
        ws4.append([x["type"], x["where"], x["msg"]])
    wb.save(out)


def to_pdf(docx_path: Path, outdir: Path) -> Path | None:
    soffice = shutil.which("soffice")
    if not soffice:
        return None
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(docx_path)],
                   capture_output=True, timeout=180)
    pdf = outdir / (docx_path.stem + ".pdf")
    return pdf if pdf.exists() else None


def to_pptx(blocks, claims, qa: dict, out: Path, draft: bool, title: str):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    def slide(head: str, bullets: list[str]):
        s = prs.slides.add_slide(prs.slide_layouts[5])
        s.shapes.title.text = head
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.4), Inches(12.1), Inches(1.0)
        t.text_frame.paragraphs[0].font.size = PPt(28)
        box = s.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(12.1), Inches(5.6)).text_frame
        box.word_wrap = True
        for i, b in enumerate(bullets[:8]):
            p = box.paragraphs[0] if i == 0 else box.add_paragraph()
            p.text = "• " + b
            p.font.size = PPt(15)
        if draft:
            mark = s.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(12), Inches(0.4)).text_frame
            mark.text = DRAFT_MARK
            mark.paragraphs[0].font.size = PPt(10)
        return s

    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = title
    for ph, top, h in ((s.shapes.title, 2.0, 1.6), (s.placeholders[1], 3.8, 1.6)):
        ph.left, ph.top, ph.width, ph.height = Inches(0.8), Inches(top), Inches(11.7), Inches(h)
    st = qa["stats"]
    s.placeholders[1].text = (f"AI Business & Investment Intelligence Center\n"
                              f"{st['claims_total']} claim · ✅ {st['verified']} · ⚠️ {st['unverified']} · 💡 {st['analysis']}"
                              + (f"\n{DRAFT_MARK}" if draft else ""))
    sections: list[tuple[str, list[str]]] = []
    for kind, payload in blocks:
        if kind == "h2":
            sections.append((_strip_md(payload), []))
        elif sections and kind in ("li", "p", "quote"):
            text = payload[1] if kind == "li" else payload
            if kind == "li" and payload[0] > 0:
                continue
            sections[-1][1].append(_strip_md(_render_tags(text, claims)))
        elif sections and kind == "table":
            for row in payload[1:]:
                sections[-1][1].append(_strip_md(_render_tags(" — ".join(x for x in row if x), claims)))
    for head, bullets in sections:
        if bullets:
            slide(head, bullets)
    slide("Chú giải & nguồn", ["✅ Đã xác minh · ⚠️ Chưa xác minh · 💡 Nhận định phân tích",
                              "Danh mục nguồn đầy đủ: xem phụ lục DOCX/PDF và sheet 'Sổ bằng chứng' trong XLSX"])
    prs.save(out)


def export(pdir: str | Path, formats=("docx", "xlsx", "pdf", "pptx"), draft: bool = False) -> dict:
    pdir = Path(pdir)
    qa = run_qa(pdir)
    if not qa["passed"] and not draft:
        raise SystemExit(f"QA KHÔNG ĐẠT ({len(qa['issues'])} vấn đề) — xem {pdir/'qa_report.md'}. "
                         "Sửa lỗi hoặc dùng --draft để xuất bản nháp.")
    md = (pdir / "report.md").read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", md, re.M)
    title = _strip_md(m.group(1)) if m else pdir.name
    claims = {c.claim_id: c for c in read_ledger(pdir / "ledger.csv")}
    blocks = _parse_md(md)
    outdir = pdir / "output"
    outdir.mkdir(exist_ok=True)
    base = outdir / (pdir.name + ("-DRAFT" if draft else ""))
    res = {}
    if "docx" in formats or "pdf" in formats:
        design.build_docx(base.with_suffix(".docx"), blocks, claims, design.meta_for(pdir, title, qa["stats"]),
                          lambda t: _render_tags(t, claims), draft, DRAFT_MARK)
        res["docx"] = base.with_suffix(".docx")
    if "pdf" in formats:
        res["pdf"] = to_pdf(res["docx"], outdir)
    if "xlsx" in formats:
        to_xlsx(pdir, claims, qa, base.with_suffix(".xlsx"), draft, title)
        res["xlsx"] = base.with_suffix(".xlsx")
    if "pptx" in formats:
        design.build_pptx(base.with_suffix(".pptx"), blocks, claims, design.meta_for(pdir, title, qa["stats"]),
                          lambda t: _render_tags(t, claims), draft, DRAFT_MARK)
        res["pptx"] = base.with_suffix(".pptx")
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--formats", default="docx,xlsx,pdf,pptx")
    a = ap.parse_args(argv)
    for k, v in export(a.project, tuple(a.formats.split(",")), a.draft).items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    sys.exit(main())
