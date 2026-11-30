"""P4-01 Thiết kế bản xuất DOCX (→ PDF) và PPTX theo nhận diện AIIC.

Được gọi từ aiic.export; đầu vào là các block đã phân tích từ report.md và claim trong sổ.
"""
from __future__ import annotations

import re
from datetime import datetime

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt as PPt

NAVY, TEAL, GREY, LIGHT = "1F3864", "2E75B6", "595959", "EEF3FA"
ICON = {"VERIFIED": "✅", "UNVERIFIED": "⚠️", "ANALYSIS": "💡"}
STATUS_VI = {"VERIFIED": "Đã xác minh", "UNVERIFIED": "Chưa xác minh", "ANALYSIS": "Nhận định phân tích"}
LATIN, CJK = "Arial", "WenQuanYi Zen Hei"
BRAND = "AI BUSINESS & INVESTMENT INTELLIGENCE CENTER"


# ------------------------------------------------------------------ DOCX
def _shade(cell, hex_color):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def _clip(text: str, n: int) -> str:
    """Rút gọn theo ranh giới từ, thêm dấu … (dùng cho đầu trang một dòng)."""
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0].rstrip(" ,;:—–-")
    return cut + "…"


def _runs(par, text, size=None, bold=None, color=None):
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not part:
            continue
        r = par.add_run(part)
        r.bold = True if (i % 2 == 1) else bold
        r.font.name = LATIN
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), CJK)
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = RGBColor.from_string(color)


def _field(par, instr):
    r = par.add_run()
    for tag, txt in (("begin", None), (None, instr), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        r._element.append(el)


def _table(doc, rows, render, font=8.5, widths=None):
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.text = ""
            txt = render(row[j]) if j < len(row) else ""
            if i == 0:
                _shade(cell, NAVY)
                _runs(cell.paragraphs[0], txt, size=font, bold=True, color="FFFFFF")
            else:
                if i % 2 == 0:
                    _shade(cell, LIGHT)
                _runs(cell.paragraphs[0], txt, size=font)
            if widths and j < len(widths):
                cell.width = Cm(widths[j])
    doc.add_paragraph()
    return t


def build_docx(out, blocks, claims, meta, render, draft, draft_mark):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.0))
    sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name, st.font.size = LATIN, Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), CJK)
    for lvl, size in ((1, 18), (2, 14), (3, 12)):
        h = doc.styles[f"Heading {lvl}"]
        h.font.name, h.font.size, h.font.color.rgb = LATIN, Pt(size), RGBColor.from_string(NAVY if lvl < 3 else TEAL)
        h.element.rPr.rFonts.set(qn("w:eastAsia"), CJK)

    # --- Trang bìa
    band = doc.add_table(rows=1, cols=1)
    _shade(band.cell(0, 0), NAVY)
    p = band.cell(0, 0).paragraphs[0]
    _runs(p, BRAND, size=11, bold=True, color="FFFFFF")
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    _runs(p, meta["title"], size=24, bold=True, color=NAVY)
    p = doc.add_paragraph()
    _runs(p, "Báo cáo nghiên cứu", size=13, color=GREY)
    doc.add_paragraph()
    s = meta["stats"]
    info = [["Thông tin", "Nội dung"], ["Mã việc", meta["code"]], ["Ngày xuất bản", meta["date"]],
            ["Kiểm soát chất lượng", draft_mark if draft else "ĐẠT — đã qua QA tự động"],
            ["Sổ bằng chứng", f"{s['claims_total']} thông tin: ✅ {s['verified']} · ⚠️ {s['unverified']} · 💡 {s['analysis']}"],
            ["Nguồn hạng A", f"{s['tier_A']} thông tin"], ["Người giao việc / nghiệm thu", "Chủ dự án"]]
    _table(doc, info, lambda x: x, font=10, widths=[5, 12])
    p = doc.add_paragraph()
    _runs(p, "Chú giải: ✅ Đã xác minh (≥1 nguồn hạng A hoặc ≥2 nguồn B độc lập) · ⚠️ Chưa xác minh · 💡 Nhận định phân tích (có căn cứ). "
             "[C0001] là mã thông tin trong sổ bằng chứng, tra nguồn ở phụ lục.", size=9, color=GREY)
    p.add_run().add_break(WD_BREAK.PAGE)

    # --- Mục lục (tĩnh, lấy từ tiêu đề cấp 2)
    doc.add_heading("Mục lục", level=1)
    for kind, payload in blocks:
        if kind == "h2":
            p = doc.add_paragraph(style="List Bullet")
            _runs(p, re.sub(r"\*\*", "", payload), size=10.5)
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)

    # --- Đầu trang / chân trang
    hp = sec.header.paragraphs[0]
    _runs(hp, f"{BRAND}  |  {_clip(meta['title'], 60)}", size=8, color=GREY)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _runs(fp, ("BẢN NHÁP · " if draft else "") + "Tài liệu nội bộ · Trang ", size=8, color=GREY)
    _field(fp, "PAGE")
    _runs(fp, " / ", size=8, color=GREY)
    _field(fp, "NUMPAGES")

    # --- Nội dung
    for kind, payload in blocks:
        if kind == "h1":
            continue                    # tiêu đề đã ở trang bìa
        if kind in ("h2", "h3"):
            h = doc.add_heading(level=1 if kind == "h2" else 2)
            _runs(h, render(payload))
        elif kind == "li":
            level, text = payload
            p = doc.add_paragraph(style="List Bullet 2" if level else "List Bullet")
            _runs(p, render(text))
        elif kind == "quote":
            p = doc.add_paragraph()
            _runs(p, render(payload), size=9.5, color=GREY)
        elif kind == "table":
            _table(doc, payload, render)
        else:
            _runs(doc.add_paragraph(), render(payload))

    # --- Phụ lục nguồn
    doc.add_page_break()
    doc.add_heading("Phụ lục — Danh mục nguồn và bằng chứng", level=1)
    rows = [["Mã", "TT", "Hạng", "Nội dung", "Nguồn / căn cứ", "Truy cập"]]
    for c in claims.values():
        rows.append([c.claim_id, ICON[c.status], c.source_tier or "—", c.statement,
                     f"{c.source_title}\n{c.source_url}" if c.source_url else f"Căn cứ: {c.based_on}",
                     c.accessed_at[:16].replace("T", " ")])
    _table(doc, rows, lambda x: x, font=7, widths=[1.4, 0.9, 1.0, 6.5, 5.5, 2.0])
    doc.save(out)


# ------------------------------------------------------------------ PPTX
def _txt(tf, text, size, color="333333", bold=False, align=None):
    p = tf.paragraphs[0] if not tf.paragraphs[0].runs else tf.add_paragraph()
    r = p.add_run()
    r.text = text
    r.font.size, r.font.bold, r.font.name = PPt(size), bold, LATIN
    r.font.color.rgb = PRGB.from_string(color)
    rPr = r._r.get_or_add_rPr()
    ea = rPr.makeelement(qn("a:ea"), {"typeface": CJK})
    rPr.append(ea)
    if align:
        p.alignment = align
    return p


def _rect(slide, x, y, w, h, color):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = PRGB.from_string(color)
    s.line.fill.background()
    return s


def _short(title: str) -> str:
    t = re.sub(r"\s*\((?:P\d|phiên bản)[^)]*\)", "", title).strip()
    return t if len(t) <= 70 else t[:67].rstrip() + "…"


def _frame(prs, title, footer, n):
    title = _short(title)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, prs.slide_width, Inches(0.12), NAVY)
    tb = s.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.8)).text_frame
    tb.word_wrap = True
    _txt(tb, title, 26 if len(title) <= 50 else 21, NAVY, bold=True)
    _rect(s, Inches(0.5), Inches(1.1), Inches(1.2), Inches(0.06), TEAL)
    fb = s.shapes.add_textbox(Inches(0.5), Inches(7.05), Inches(12.3), Inches(0.35)).text_frame
    _txt(fb, f"{footer}   |   {n}", 9, "8C8C8C")
    return s


def build_pptx(out, blocks, claims, meta, render, draft, draft_mark):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    footer = BRAND + (" · BẢN NHÁP" if draft else "")
    count = [1]

    # Bìa
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _rect(s, 0, 0, prs.slide_width, prs.slide_height, NAVY)
    _rect(s, Inches(0.8), Inches(3.55), Inches(2.0), Inches(0.08), TEAL)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.5), Inches(0.5)).text_frame
    _txt(tb, BRAND, 13, "BDD7EE", bold=True)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(1.9)).text_frame
    tb.word_wrap = True
    tb.vertical_anchor = MSO_ANCHOR.BOTTOM
    _txt(tb, meta["title"], 34, "FFFFFF", bold=True)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(3.8), Inches(11.5), Inches(1.2)).text_frame
    _txt(tb, f"Mã việc {meta['code']}  ·  Xuất bản {meta['date']}", 14, "DDEBF7")
    _txt(tb, draft_mark if draft else "Đã qua kiểm soát chất lượng tự động", 14, "FFD966" if draft else "A9D18E")

    # Chỉ số
    st = meta["stats"]
    s = _frame(prs, "Tổng quan sổ bằng chứng", footer, 2)
    kpis = [("Tổng thông tin", st["claims_total"], NAVY), ("✅ Đã xác minh", st["verified"], "548235"),
            ("⚠️ Chưa xác minh", st["unverified"], "BF8F00"), ("💡 Nhận định", st["analysis"], TEAL),
            ("Nguồn hạng A", st["tier_A"], GREY)]
    for i, (lab, val, col) in enumerate(kpis):
        x = Inches(0.5 + i * 2.5)
        box = _rect(s, x, Inches(1.8), Inches(2.3), Inches(2.0), "F2F2F2")
        _rect(s, x, Inches(1.8), Inches(2.3), Inches(0.08), col)
        tf = box.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        _txt(tf, str(val), 40, col, bold=True, align=PP_ALIGN.CENTER)
        _txt(tf, lab, 13, "404040", align=PP_ALIGN.CENTER)
    tb = s.shapes.add_textbox(Inches(0.5), Inches(4.3), Inches(12.3), Inches(2.3)).text_frame
    tb.word_wrap = True
    _txt(tb, "✅ Đã xác minh: ≥1 nguồn hạng A (cơ quan nhà nước, sở giao dịch, BCTC kiểm toán) hoặc ≥2 nguồn hạng B độc lập.", 13)
    _txt(tb, "⚠️ Chưa xác minh: chỉ 1 nguồn B/C, hoặc nguồn mâu thuẫn. 💡 Nhận định: suy luận có dẫn căn cứ.", 13)
    _txt(tb, "Mã [C0001] dẫn về sổ bằng chứng: URL, thời điểm truy cập, ảnh chụp/tài liệu gốc (phụ lục DOCX/PDF, sheet XLSX).", 13)

    # Chương trình
    sections, cur = [], None
    for kind, payload in blocks:
        if kind == "h2":
            cur = {"title": re.sub(r"\*\*", "", payload), "items": []}
            sections.append(cur)
        elif cur is None:
            continue
        elif kind == "h3":
            cur["items"].append(("h3", re.sub(r"\*\*", "", payload)))
        elif kind == "li" and payload[0] == 0:
            cur["items"].append(("li", re.sub(r"\*\*", "", render(payload[1]))))
        elif kind in ("p", "quote"):
            cur["items"].append(("li", re.sub(r"\*\*", "", render(payload))))
        elif kind == "table":
            cur["items"].append(("table", [[re.sub(r"\*\*", "", render(c)) for c in r] for r in payload]))
    s = _frame(prs, "Nội dung", footer, 3)
    half = (len(sections) + 1) // 2 if len(sections) > 9 else len(sections)
    for col, chunk in enumerate((sections[:half], sections[half:])):
        if not chunk:
            continue
        tb = s.shapes.add_textbox(Inches(0.7 + col * 6.2), Inches(1.5), Inches(6.0), Inches(5.4)).text_frame
        tb.word_wrap = True
        for sec in chunk:
            _txt(tb, _short(sec["title"]), 15, "1F1F1F")
    count[0] = 3

    def new_slide(title):
        count[0] += 1
        return _frame(prs, title, footer, count[0])

    for sec in sections:
        buf = []

        def flush(title):
            if not buf:
                return
            s = new_slide(title)
            tb = s.shapes.add_textbox(Inches(0.6), Inches(1.4), Inches(12.1), Inches(5.5)).text_frame
            tb.word_wrap = True
            for kind, text in buf:
                if kind == "h3":
                    _txt(tb, text, 16, TEAL, bold=True)
                else:
                    size = 17 if len(text) < 140 else 15
                    _txt(tb, "• " + text, size, "262626")
            buf.clear()

        part = 0
        for kind, payload in sec["items"]:
            if kind == "table":
                sub = ""
                while buf and buf[-1][0] == "h3":           # tiêu đề mục con đi cùng bảng
                    sub = buf.pop()[1]
                flush(sec["title"] + (f" ({part + 1})" if part else ""))
                head, rows = payload[0], payload[1:]
                import math
                n_chunks = max(1, math.ceil(len(rows) / 8))
                size = max(1, math.ceil(len(rows) / n_chunks))
                for k in range(0, max(len(rows), 1), size):
                    chunk = rows[k:k + size]
                    base_t = sub or sec["title"]
                    s = new_slide(base_t + (" (tiếp)" if k else ""))
                    ncol = len(head)
                    gt = s.shapes.add_table(len(chunk) + 1, ncol, Inches(0.5), Inches(1.4), Inches(12.3),
                                            Inches(0.4 * (len(chunk) + 1))).table
                    fs = 12 if ncol <= 4 else 10
                    for j, h in enumerate(head):
                        c = gt.cell(0, j)
                        c.fill.solid()
                        c.fill.fore_color.rgb = PRGB.from_string(NAVY)
                        c.text_frame.text = ""
                        _txt(c.text_frame, h, fs, "FFFFFF", bold=True)
                    for i, row in enumerate(chunk, 1):
                        for j in range(ncol):
                            c = gt.cell(i, j)
                            c.fill.solid()
                            c.fill.fore_color.rgb = PRGB.from_string(LIGHT if i % 2 == 0 else "FFFFFF")
                            c.text_frame.text = ""
                            c.text_frame.word_wrap = True
                            val = row[j] if j < len(row) else ""
                            _txt(c.text_frame, val[:220], fs - (1 if len(val) > 120 else 0), "262626")
                part += 1
            else:
                buf.append((kind, payload))
                weight = sum(1 + len(t) // 120 for _, t in buf)
                if weight >= 6:
                    carry = [buf.pop()] if buf and buf[-1][0] == "h3" else []   # không để tiêu đề mục con ở cuối slide
                    flush(sec["title"] + (f" ({part + 1})" if part else ""))
                    buf.extend(carry)
                    part += 1
        flush(sec["title"] + (f" ({part + 1})" if part else ""))

    s = new_slide("Nguồn và phương pháp")
    tb = s.shapes.add_textbox(Inches(0.6), Inches(1.4), Inches(12.1), Inches(5.4)).text_frame
    tb.word_wrap = True
    for line in ["Mọi số liệu dẫn về sổ bằng chứng (ledger.csv) với URL, thời điểm truy cập, hạng nguồn và tệp bằng chứng.",
                 "Trích dẫn được kiểm tra nguyên văn với trang/tài liệu đã lưu; tóm tắt của công cụ tìm kiếm không bao giờ được coi là đã xác minh.",
                 "Báo cáo chỉ xuất bản chính thức khi kiểm soát chất lượng tự động đạt (không có số liệu thiếu nguồn, mâu thuẫn được trình bày đầy đủ).",
                 "Danh mục nguồn đầy đủ: phụ lục bản DOCX/PDF và sheet 'Sổ bằng chứng' trong bản XLSX.",
                 "Kết luận cuối cùng thuộc về chủ dự án."]:
        _txt(tb, "• " + line, 15, "262626")
    prs.save(out)


def meta_for(pdir, title, qa_stats):
    return {"title": title, "code": pdir.name, "date": datetime.now().strftime("%d/%m/%Y"), "stats": qa_stats}
