#!/usr/bin/env python3
"""Build FIN3004 final revision notes PDF.
Part A: question + complete worked solution + bottom answer line.
Part B: question + quick explanation + answer.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, KeepTogether)
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT, FONT_B, MONO = "DejaVuSans", "DejaVuSans-Bold", "DejaVuSansMono"
PAGE_W, PAGE_H = A4
LM, RM, TM, BM = 16*mm, 16*mm, 18*mm, 16*mm
FRAME_W = PAGE_W - LM - RM

INK = colors.HexColor("#17202a")
GREY = colors.HexColor("#58636e")
RULE = colors.HexColor("#c9d1d9")
ACCENT = colors.HexColor("#0b5d6b")
ACCENT_L = colors.HexColor("#e6f0f1")
STEP_BG = colors.HexColor("#f6fafb")
WARN = colors.HexColor("#8a3b12")
WARN_L = colors.HexColor("#fdf2e9")
GREEN = colors.HexColor("#1f5c3a")
GREEN_L = colors.HexColor("#eaf3ee")

D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont(FONT, D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont(FONT_B, D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont(MONO, D + "DejaVuSansMono.ttf"))
for f in (FONT, FONT_B, MONO):
    addMapping(f, 0, 0, f)
    addMapping(f, 1, 0, FONT_B)


def st(name, **kw):
    base = dict(fontName=FONT, fontSize=8.7, leading=12.1, textColor=INK,
                spaceBefore=0, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)


S = {
    "title":   st("title", fontName=FONT_B, fontSize=19, leading=23, textColor=ACCENT),
    "sub":     st("sub", fontName=FONT_B, fontSize=9.4, leading=13, textColor=GREY),
    "h1":      st("h1", fontName=FONT_B, fontSize=11.6, leading=15, textColor=colors.white),
    "body":    st("body"),
    "small":   st("small", fontSize=7.9, leading=10.9, textColor=GREY),
    "meta":    st("meta", fontName=FONT_B, fontSize=7.5, leading=10, textColor=ACCENT),
    "qtext":   st("qtext", fontSize=8.6, leading=11.9),
    "opt":     st("opt", fontSize=8.5, leading=11.6),
    "ans":     st("ans", fontName=FONT_B, fontSize=8.7, leading=11.9),
    "stept":   st("stept", fontName=FONT_B, fontSize=8.2, leading=11.2, textColor=ACCENT),
    "calc":    st("calc", fontName=MONO, fontSize=7.7, leading=10.7),
    "snote":   st("snote", fontSize=7.7, leading=10.6, textColor=GREY),
}


def P(t, s="body"):
    return Paragraph(t, S[s])


def band(text):
    t = Table([[Paragraph(text, S["h1"])]], colWidths=[FRAME_W], rowHeights=[19])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def callout(flows, bg, border, width=FRAME_W, pad=6, side=0.6):
    t = Table([[flows]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), side, border),
        ("LEFTPADDING", (0, 0), (-1, -1), pad), ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), pad - 1), ("BOTTOMPADDING", (0, 0), (-1, -1), pad - 1)]))
    return t


def vstack(rows, widths):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def opt_block(options):
    longest = max(len(o) for o in options)
    cells = [P(f"<b>{'ABCD'[i]}</b>&nbsp;&nbsp;{o}", "opt") for i, o in enumerate(options)]
    if longest <= 46:
        rows = [cells[i:i + 2] for i in range(0, len(cells), 2)]
        for r in rows:
            while len(r) < 2:
                r.append("")
        t = Table(rows, colWidths=[(FRAME_W - 44) / 2] * 2)
        t.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        return t
    return vstack([[c] for c in cells], [FRAME_W - 44])


def step_block(items, width):
    """items: list of (title, [calculation lines], optional note)."""
    rows = []
    for item in items:
        title, lines = item[0], item[1]
        note = item[2] if len(item) > 2 else None
        rows.append([Paragraph(title, S["stept"])])
        rows.append([Spacer(1, 1.5)])
        for ln in lines:
            rows.append([Paragraph(ln, S["calc"])])
        if note:
            rows.append([Spacer(1, 1.5)])
            rows.append([Paragraph(note, S["snote"])])
        rows.append([Spacer(1, 4.5)])
    rows.pop()
    t = Table([[r[0]] for r in rows], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), STEP_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 1.6, colors.HexColor("#9dc3c9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 5.5), ("BOTTOMPADDING", (0, -1), (-1, -1), 5.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def qcard(qid, topic, stem, options=None, steps=None, answer=None, note=None,
          note_label="Warning", keep_head=True):
    """keep_head: bind the question header to the first part of the body so a card
    never begins at the foot of a page with only its header showing."""
    inner_w = FRAME_W - 16
    rows = [[Paragraph(f"Q{qid} &nbsp;|&nbsp; {topic}", S["meta"])]]
    rows += [[f] for f in stem]
    if options:
        rows += [[Spacer(1, 2.5)], [opt_block(options)]]
    out = [vstack(rows, [inner_w])]
    if steps:
        out += [Spacer(1, 5), step_block(steps, inner_w)]
    if note:
        out += [Spacer(1, 4.5),
                callout([Paragraph(f"<b>{note_label}.</b> {note}", S["small"])],
                        WARN_L, WARN, width=inner_w, pad=5)]
    if answer:
        out += [Spacer(1, 4.5),
                callout([Paragraph(a, S["ans"]) for a in answer], ACCENT_L, ACCENT,
                        width=inner_w, pad=5)]
    card = Table([[x] for x in out], colWidths=[FRAME_W])
    card.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.7, RULE),
        ("LINEBEFORE", (0, 0), (0, -1), 2.4, ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 5.5), ("BOTTOMPADDING", (0, -1), (-1, -1), 5.5),
        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return card


def datatable(header, rows, widths, font=7.8):
    data = [[Paragraph(str(h), st("th", fontName=FONT_B, fontSize=font,
                                  leading=font + 2.6, textColor=colors.white)) for h in header]]
    for r in rows:
        data.append([Paragraph(str(c), st("td", fontSize=font, leading=font + 2.6)) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f7f9")]),
        ("GRID", (0, 0), (-1, -1), 0.35, RULE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.5), ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2)]))
    return t


class Doc(BaseDocTemplate):
    def __init__(self, path):
        BaseDocTemplate.__init__(
            self, path, pagesize=A4, leftMargin=LM, rightMargin=RM,
            topMargin=TM, bottomMargin=BM,
            title="FIN3004 Corporate Finance - Final Examination Revision Note",
            author="Compiled from FIN3004 lecture slides and the 2026-27 revision exercise",
            subject="Undergraduate corporate finance final examination revision")
        frame = Frame(LM, BM, FRAME_W, PAGE_H - TM - BM, id="n",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=self.deco)])

    def deco(self, canv, doc):
        canv.saveState()
        canv.setStrokeColor(RULE)
        canv.setLineWidth(0.5)
        canv.line(LM, BM - 7, PAGE_W - RM, BM - 7)
        canv.setFont(FONT, 7.0)
        canv.setFillColor(GREY)
        canv.drawString(LM, BM - 16, "FIN3004 Corporate Finance \u2014 Final Examination Revision Note")
        canv.drawRightString(PAGE_W - RM, BM - 16, "Page %d" % doc.page)
        canv.restoreState()
