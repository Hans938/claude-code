#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build PDF from ANTA markdown report using ReportLab (pure-Python, no native deps).
Output: ANTA_Sports_2020.HK_Valuation_Report_2026-12-29.pdf (same folder)
"""
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, NextPageTemplate, PageBreak,
    PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

BASE = Path(__file__).parent
MD_PATH = BASE / "ANTA_Sports_2020.HK_Valuation_Report_2026-12-29.md"
PDF_PATH = BASE / "ANTA_Sports_2020.HK_Valuation_Report_2026-12-29.pdf"

PAGE_W, PAGE_H = A4
MARGIN = 42  # pt (~15mm)
USABLE_W = PAGE_W - 2 * MARGIN  # 511pt

# ---------------------------------------------------------------- fonts
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("DejaVuSans", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuSansMono", str(FONT_DIR / "DejaVuSansMono.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuSansMono-Bold", str(FONT_DIR / "DejaVuSansMono-Bold.ttf")))
pdfmetrics.registerFontFamily(
    "DejaVuSans",
    normal="DejaVuSans",
    bold="DejaVuSans-Bold",
    italic="DejaVuSans",
    boldItalic="DejaVuSans-Bold",
)
pdfmetrics.registerFontFamily(
    "DejaVuSansMono",
    normal="DejaVuSansMono",
    bold="DejaVuSansMono-Bold",
    italic="DejaVuSansMono",
    boldItalic="DejaVuSansMono-Bold",
)

NAVY = colors.HexColor("#0F2A44")
NAVY2 = colors.HexColor("#14324F")
ACCENT = colors.HexColor("#C8102E")
GREY_DARK = colors.HexColor("#222222")
GREY_MID = colors.HexColor("#5A6B7C")
GRID = colors.HexColor("#B8C4CF")
ROW_ALT = colors.HexColor("#EEF2F5")
BOX_BG = colors.HexColor("#E9EEF3")
CODE_BG = colors.HexColor("#F2F3F5")

# ---------------------------------------------------------------- styles
ss = getSampleStyleSheet()

def S(name, **kw):
    base = kw.pop("parent", ss["Normal"])
    kw.setdefault("fontName", "DejaVuSans")
    return ParagraphStyle(name, parent=base, **kw)

cover_title = S("CoverTitle", fontName="DejaVuSans-Bold", fontSize=25, leading=31,
                textColor=NAVY, alignment=TA_LEFT, spaceAfter=6)
cover_sub = S("CoverSub", fontSize=12.5, leading=17, textColor=GREY_MID,
              alignment=TA_LEFT, spaceAfter=4)
cover_kicker = S("CoverKicker", fontName="DejaVuSans-Bold", fontSize=8.5, leading=11,
                 textColor=colors.white, alignment=TA_LEFT)
meta_label = S("MetaLabel", fontName="DejaVuSans-Bold", fontSize=9, leading=12, textColor=NAVY)
meta_value = S("MetaValue", fontSize=9, leading=12, textColor=GREY_DARK)
val_head = S("ValHead", fontName="DejaVuSans-Bold", fontSize=8.5, leading=11,
             textColor=colors.white, alignment=TA_CENTER)
val_big = S("ValBig", fontName="DejaVuSans-Bold", fontSize=13, leading=16,
            textColor=NAVY, alignment=TA_CENTER)
val_big_base = S("ValBigBase", fontName="DejaVuSans-Bold", fontSize=15, leading=18,
                 textColor=NAVY, alignment=TA_CENTER)
val_pct = S("ValPct", fontSize=8.5, leading=11, textColor=GREY_MID, alignment=TA_CENTER)
cover_note = S("CoverNote", fontSize=8.5, leading=12.5, textColor=GREY_DARK, alignment=TA_LEFT)
cover_small = S("CoverSmall", fontSize=8, leading=11.5, textColor=GREY_MID, alignment=TA_LEFT)

h1 = S("H1", fontName="DejaVuSans-Bold", fontSize=14, leading=18, textColor=NAVY,
       spaceBefore=16, spaceAfter=8, keepWithNext=1)
h2 = S("H2", fontName="DejaVuSans-Bold", fontSize=11.5, leading=15, textColor=NAVY2,
       spaceBefore=12, spaceAfter=6, keepWithNext=1)
h3 = S("H3", fontName="DejaVuSans-Bold", fontSize=10.5, leading=14, textColor=NAVY2,
       spaceBefore=10, spaceAfter=5, keepWithNext=1)

# Variants used when a heading is directly followed by a table: keepWithNext=0
# lets the table split across pages instead of pushing heading+table wholesale.
h1_nk = ParagraphStyle("H1NoKeep", parent=h1, keepWithNext=0)
h2_nk = ParagraphStyle("H2NoKeep", parent=h2, keepWithNext=0)
# Contents page heading — deliberately NOT named "H1" so it does not add itself to the TOC.
contents_title = ParagraphStyle("ContentsTitle", parent=h1, keepWithNext=1)

body = S("Body", fontSize=9.5, leading=14.0, textColor=GREY_DARK,
         alignment=TA_JUSTIFY, spaceAfter=5)
body_left = S("BodyLeft", parent=body, alignment=TA_LEFT)
bullet_style = S("Bullet", parent=body, alignment=TA_LEFT, leftIndent=18,
                 firstLineIndent=0, spaceAfter=3, bulletIndent=6)
code_style = ParagraphStyle(
    "CodeBlock", parent=ss["Code"], fontName="DejaVuSansMono", fontSize=8.2,
    leading=11.5, textColor=GREY_DARK, leftIndent=0, spaceAfter=0,
)
cell_style = S("Cell", fontSize=8.5, leading=11.5, textColor=GREY_DARK, alignment=TA_LEFT)
cell_small = S("CellSmall", parent=cell_style, fontSize=7.6, leading=10.2)
cell_head = S("CellHead", fontName="DejaVuSans-Bold", fontSize=8.5, leading=11.5,
              textColor=colors.white, alignment=TA_LEFT)
cell_head_small = S("CellHeadSmall", parent=cell_head, fontSize=7.6, leading=10.2)

toc_level0 = ParagraphStyle("TOC0", fontName="DejaVuSans-Bold", fontSize=9.5, leading=12,
                            textColor=NAVY, leftIndent=6, firstLineIndent=0,
                            spaceBefore=0, spaceAfter=1.5)
toc_level1 = ParagraphStyle("TOC1", fontName="DejaVuSans", fontSize=8.5, leading=10.5,
                            textColor=GREY_DARK, leftIndent=18, firstLineIndent=0,
                            spaceBefore=0, spaceAfter=1)

# ---------------------------------------------------------------- inline md -> reportlab markup
def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def inline(text):
    # protect code spans
    codes = []
    def stash(m):
        codes.append(m.group(1))
        return f"\x00{len(codes)-1}\x00"
    text = re.sub(r"`([^`]+)`", stash, text)
    text = esc(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    for i, code in enumerate(codes):
        text = text.replace(f"\x00{i}\x00",
                            f'<font face="DejaVuSansMono" size="8.5">{esc(code)}</font>')
    return text

def plain(text):
    t = re.sub(r"`([^`]+)`", r"\1", text)
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", t)
    return t.strip()

NUMERIC_RE = re.compile(r"^[\-\(\[]?[HK\$€\d,\.\+\%×x≈±\s\)\]]+$", re.IGNORECASE)

def is_numeric_cell(text):
    p = plain(text)
    return bool(p) and any(ch.isdigit() for ch in p) and bool(NUMERIC_RE.match(p)) and len(p) <= 32

def para(text, style=body):
    return Paragraph(inline(text.strip()), style)

# ---------------------------------------------------------------- tables
def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]

def is_separator_row(line):
    cells = split_row(line)
    return all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c) and cells

def make_table(rows):
    """rows: list of list[str] raw markdown cells (including header at [0])."""
    header, body_rows = rows[0], rows[1:]
    ncols = max(len(r) for r in rows)
    # pad
    for r in rows:
        while len(r) < ncols:
            r.append("")
    small = ncols >= 5
    hs = cell_head_small if small else cell_head
    cs = cell_small if small else cell_style

    def cell_para(text, style):
        st = ParagraphStyle(f"_c{id(text)%9973}_{style.name}_{abs(hash(text))%9973}",
                            parent=style)
        if style.name.startswith("CellHead"):
            st.alignment = TA_LEFT
        elif is_numeric_cell(text):
            st.alignment = TA_RIGHT
        else:
            st.alignment = TA_LEFT
        return Paragraph(inline(text) if text else " ", st)

    data = [[cell_para(c, hs) for c in header]]
    for r in body_rows:
        data.append([cell_para(c, cs) for c in r])

    # column widths from plain-text max length (softened)
    maxlen = []
    for j in range(ncols):
        m = max((len(plain(r[j])) for r in rows), default=8)
        maxlen.append(max(m, 6))
    weights = [m ** 0.7 for m in maxlen]
    total_w = sum(weights)
    widths = [USABLE_W * w / total_w for w in weights]
    # enforce minimum
    min_w = 38
    widths = [max(w, min_w) for w in widths]
    scale = USABLE_W / sum(widths)
    widths = [w * scale for w in widths]

    t = Table(data, colWidths=widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY2),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ROW_ALT]),
    ]
    t.setStyle(TableStyle(style_cmds))
    return t

def make_code_block(code_text):
    pre = Preformatted(code_text.rstrip("\n"), code_style)
    t = Table([[pre]], colWidths=[USABLE_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t

# ---------------------------------------------------------------- cover + header/footer
def cover_canvas(canvas, doc):
    canvas.saveState()
    canvas.setFont("DejaVuSans", 7.5)
    canvas.setFillColor(GREY_MID)
    canvas.drawCentredString(PAGE_W / 2, 28,
                             "Research reference only \u2014 not investment advice  \u00b7  Valuation base date: 29 December 2026")
    canvas.restoreState()

def body_canvas(canvas, doc):
    canvas.saveState()
    # header
    canvas.setFont("DejaVuSans-Bold", 7.5)
    canvas.setFillColor(NAVY)
    canvas.drawString(MARGIN, PAGE_H - 34, "ANTA Sports Products Limited (2020.HK)")
    canvas.setFont("DejaVuSans", 7.5)
    canvas.setFillColor(GREY_MID)
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 34, "Valuation Report  \u2014  29 Dec 2026")
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, PAGE_H - 40, PAGE_W - MARGIN, PAGE_H - 40)
    # footer
    canvas.setFont("DejaVuSans", 7.5)
    canvas.drawString(MARGIN, 30, "Core-Business Relative Valuation & Amer / Puma SOTP")
    canvas.drawRightString(PAGE_W - MARGIN, 30, f"Page {doc.page}")
    canvas.setStrokeColor(GRID)
    canvas.line(MARGIN, 40, PAGE_W - MARGIN, 40)
    canvas.restoreState()

class ReportDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style_name = getattr(flowable.style, "name", "")
            if style_name in ("H1", "H1NoKeep"):
                text = flowable.getPlainText()
                self.notify("TOCEntry", (0, text, self.page))
            elif style_name in ("H2", "H2NoKeep"):
                text = flowable.getPlainText()
                self.notify("TOCEntry", (1, text, self.page))

# ---------------------------------------------------------------- build story
def build_cover():
    story = []
    # kicker bar
    kicker = Table([[Paragraph("EQUITY RESEARCH &nbsp;\u00b7&nbsp; VALUATION REPORT", cover_kicker)]],
                   colWidths=[USABLE_W])
    kicker.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(kicker)
    story.append(Spacer(1, 22))
    story.append(Paragraph("ANTA Sports Products Limited (HKEX: 2020.HK)", cover_title))
    story.append(Paragraph("Core-Business Relative Valuation and<br/>Amer Sports / Puma Sum-of-the-Parts", cover_sub))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=2.2, color=ACCENT, spaceAfter=14, spaceBefore=4))

    meta_rows = [
        ("Valuation base date", "29 December 2026"),
        ("Presentation currency", "Hong Kong dollars (HKD)"),
        ("Reporting currencies", "ANTA \u2014 RMB/CNY &nbsp;\u00b7&nbsp; Amer Sports \u2014 USD &nbsp;\u00b7&nbsp; Puma SE \u2014 EUR"),
        ("Status", "Research reference only. Not investment advice, not a solicitation, and not a price target."),
    ]
    meta_data = [[Paragraph(f"<b>{k}</b>", meta_label), Paragraph(v, meta_value)] for k, v in meta_rows]
    meta = Table(meta_data, colWidths=[150, USABLE_W - 150])
    meta.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, GRID),
    ]))
    story.append(meta)
    story.append(Spacer(1, 20))

    # valuation summary box
    def vc(text, style):
        return Paragraph(text, style)
    val_data = [
        [vc("BEAR CASE", val_head), vc("BASE CASE", val_head),
         vc("BULL CASE", val_head), vc("CLOSE \u00b7 28 DEC 2026", val_head)],
        [vc("HK$54.85", val_big), vc("HK$82.32", val_big_base),
         vc("HK$113.69", val_big), vc("HK$78.70", val_big)],
        [vc("-30.3%", val_pct), vc("<b>+4.6%</b>", val_pct),
         vc("+44.5%", val_pct), vc("\u2014", val_pct)],
    ]
    col_w = USABLE_W / 4.0
    val = Table(val_data, colWidths=[col_w] * 4)
    val.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY2),
        ("BACKGROUND", (1, 1), (1, 2), BOX_BG),
        ("BOX", (0, 0), (-1, -1), 0.7, NAVY2),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 7),
        ("TOPPADDING", (0, 1), (-1, 1), 9),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 2),
        ("TOPPADDING", (0, 2), (-1, 2), 2),
        ("BOTTOMPADDING", (0, 2), (-1, 2), 9),
    ]))
    story.append(val)
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Per share (HKD), after holding-company discount (bear 20% / base 10% / bull 5%). "
        "Base case without discount: <b>HK$91.47</b> (+16.2%). "
        "DCF cross-check on the core business only: <b>HK$106.87/share</b>. "
        "Market-implied core multiple: <b>10.3x</b> LTM core earnings. &nbsp;[E]",
        cover_note))
    story.append(Spacer(1, 18))

    story.append(Paragraph("Approach in brief", S("CoverH", parent=h2, spaceBefore=0)))
    story.append(Paragraph(
        "ANTA consolidates its operating brands but equity-accounts Amer Sports (37.63%) and Puma (29.06%). "
        "This report therefore strips associate income and one-off gains out of earnings, values the core business "
        "on normalised earnings against Li Ning / Xtep / 361 Degrees, and adds the listed Amer and Puma stakes at "
        "market value plus pro-forma net cash (1H2026 net cash less the Puma consideration), less minority interests. "
        "&ldquo;Approach A&rdquo; avoids double-counting associate earnings and stake value.", cover_note))
    story.append(Spacer(1, 14))
    story.append(Paragraph(
        "Evidence tags used throughout: &nbsp;<b>[F]</b> financial fact from company filings &nbsp;\u00b7&nbsp; "
        "<b>[C]</b> market data (exchange close / quoted rate) &nbsp;\u00b7&nbsp; <b>[E]</b> estimate or modelling assumption. "
        "Unverified prices, consensus and forecasts are not presented as facts.", cover_small))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.6, color=GRID, spaceAfter=8, spaceBefore=6))
    story.append(Paragraph(
        "Supporting files: <font face=\"DejaVuSansMono\" size=\"7.5\">anta_valuation_model.py</font> \u00b7 "
        "<font face=\"DejaVuSansMono\" size=\"7.5\">anta_model_output.json / .csv</font> \u00b7 <font face=\"DejaVuSansMono\" size=\"7.5\">source-extracts/</font>",
        cover_small))
    return story

def build_body(md_lines):
    story = []
    i = 0
    n = len(md_lines)
    para_buf = []

    def flush_para():
        nonlocal para_buf
        if para_buf:
            text = " ".join(x.strip() for x in para_buf).strip()
            if text:
                story.append(para(text, body))
            para_buf = []

    while i < n:
        line = md_lines[i]
        stripped = line.strip()

        # fenced code
        if stripped.startswith("```"):
            flush_para()
            i += 1
            code_lines = []
            while i < n and not md_lines[i].strip().startswith("```"):
                code_lines.append(md_lines[i].rstrip("\n"))
                i += 1
            i += 1  # closing fence
            story.append(make_code_block("\n".join(code_lines)))
            story.append(Spacer(1, 6))
            continue

        # tables
        if stripped.startswith("|"):
            flush_para()
            rows = []
            while i < n and md_lines[i].strip().startswith("|"):
                rows.append(split_row(md_lines[i]))
                i += 1
            # drop separator row (second row if present)
            if len(rows) >= 2 and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in rows[1] if c):
                rows = [rows[0]] + rows[2:]
            if rows:
                story.append(make_table(rows))
                story.append(Spacer(1, 6))
            continue

        if not stripped:
            flush_para()
            i += 1
            continue

        if stripped == "---":
            flush_para()
            story.append(HRFlowable(width="100%", thickness=0.6, color=GRID,
                                    spaceBefore=6, spaceAfter=8))
            i += 1
            continue

        # headings
        m_h1 = re.match(r"^##\s+(.*)$", stripped)
        m_h2 = re.match(r"^###\s+(.*)$", stripped)
        m_h0 = re.match(r"^#\s+(.*)$", stripped)
        if m_h2 or m_h1 or m_h0:
            flush_para()
            # peek ahead: if next non-blank line is a table, use the no-keep style
            nxt = i + 1
            while nxt < n and not md_lines[nxt].strip():
                nxt += 1
            next_is_table = nxt < n and md_lines[nxt].strip().startswith("|")
            if m_h2:
                story.append(Paragraph(inline(m_h2.group(1).strip()), h2_nk if next_is_table else h2))
            elif m_h1:
                story.append(Paragraph(inline(m_h1.group(1).strip()), h1_nk if next_is_table else h1))
            else:
                story.append(Paragraph(inline(m_h0.group(1).strip()), h1_nk if next_is_table else h1))
            i += 1
            continue

        # bullets
        m_b = re.match(r"^[-*]\s+(.*)$", stripped)
        if m_b:
            flush_para()
            story.append(Paragraph(inline(m_b.group(1).strip()), bullet_style, bulletText="\u2022"))
            i += 1
            continue

        # numbered list
        m_n = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m_n:
            flush_para()
            story.append(Paragraph(inline(m_n.group(2).strip()), bullet_style,
                                   bulletText=f"{m_n.group(1)}."))
            i += 1
            continue

        para_buf.append(line)
        i += 1

    flush_para()
    return story

def main():
    text = MD_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()
    # body starts at "## 0. How to read..."
    start = next((idx for idx, ln in enumerate(lines) if ln.strip().startswith("## 0.")), 0)
    body_lines = lines[start:]

    doc = ReportDoc(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=54, bottomMargin=54,
        title="ANTA Sports Products Limited (2020.HK) \u2014 Core-Business Relative Valuation and Amer Sports / Puma SOTP",
        author="Arena Agent Mode \u2014 Equity Research (research reference only)",
        subject="Valuation base date 29 December 2026; presentation currency HKD",
        keywords="ANTA, 2020.HK, valuation, SOTP, Amer Sports, Puma, Li Ning",
    )
    frame_cover = Frame(MARGIN, 54, USABLE_W, PAGE_H - 54 - 54, id="cover_frame")
    frame_body = Frame(MARGIN, 54, USABLE_W, PAGE_H - 54 - 54, id="body_frame")
    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[frame_cover], onPage=cover_canvas),
        PageTemplate(id="Body", frames=[frame_body], onPage=body_canvas),
    ])

    story = []
    story.extend(build_cover())
    story.append(NextPageTemplate("Body"))
    story.append(PageBreak())

    # TOC page
    story.append(Paragraph("Contents", contents_title))
    toc = TableOfContents()
    toc.levelStyles = [toc_level0, toc_level1]
    toc.dotsMinLevel = 0
    story.append(toc)
    story.append(PageBreak())

    story.extend(build_body(body_lines))

    doc.multiBuild(story)
    print(f"Wrote {PDF_PATH} ({PDF_PATH.stat().st_size/1024:.0f} KB)")

if __name__ == "__main__":
    main()
