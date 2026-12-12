#!/usr/bin/env python3
"""Build FIN3004 final revision notes PDF: question card on top, answer on the bottom line."""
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
LM, RM, TM, BM = 17*mm, 17*mm, 20*mm, 16*mm
FRAME_W = PAGE_W - LM - RM

INK = colors.HexColor("#17202a")
GREY = colors.HexColor("#58636e")
RULE = colors.HexColor("#c9d1d9")
ACCENT = colors.HexColor("#0b5d6b")
ACCENT_L = colors.HexColor("#e6f0f1")
WARN = colors.HexColor("#8a3b12")
WARN_L = colors.HexColor("#fdf2e9")
GREEN = colors.HexColor("#1f5c3a")
GREEN_L = colors.HexColor("#eaf3ee")

D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont(FONT, D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont(FONT_B, D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont(MONO, D + "DejaVuSansMono.ttf"))
for f in (FONT, FONT_B, MONO):
    addMapping(f, 0, 0, f); addMapping(f, 1, 0, FONT_B)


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


def callout(flows, bg, border, width=FRAME_W, pad=6):
    t = Table([[flows]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.6, border),
        ("LEFTPADDING", (0, 0), (-1, -1), pad), ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), pad - 1), ("BOTTOMPADDING", (0, 0), (-1, -1), pad - 1)]))
    return t


def two_col(rows, widths, pad=0):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), pad), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


LETTERS = "ABCD"


def opt_block(options):
    """options: list of strings. Renders lettered options, 2 columns if short."""
    longest = max(len(o) for o in options)
    cols = 1 if longest > 46 else 2
    cells = []
    for i, o in enumerate(options):
        cells.append(P(f"<b>{LETTERS[i]}</b>&nbsp;&nbsp;{o}", "opt"))
    if cols == 2:
        rows = [cells[i:i+2] for i in range(0, len(cells), 2)]
        for r in rows:
            while len(r) < 2:
                r.append("")
        return two_col(rows, [(FRAME_W - 40) / 2] * 2)
    return two_col([[c] for c in cells], [FRAME_W - 40])


def qcard(qid, topic, marks, stem, options=None, answer=None, note=None):
    """stem: list of flowables. answer: list of strings (first is the bold bottom line)."""
    inner_w = FRAME_W - 16
    meta = f"Q{qid} &nbsp;|&nbsp; {topic}" + (f" &nbsp;|&nbsp; {marks}" if marks else "")
    rows = [[Paragraph(meta, S["meta"])]]
    rows += [[f] for f in stem]
    if options:
        rows.append([Spacer(1, 2.5)])
        rows.append([opt_block(options)])

    inner = two_col(rows, [inner_w])

    out = [inner]
    if note:
        out += [Spacer(1, 4.5),
                callout([Paragraph(note, S["small"])], WARN_L, WARN, width=inner_w, pad=5)]
    if answer:
        out += [Spacer(1, 4),
                callout([Paragraph(a, S["ans"]) for a in answer], ACCENT_L, ACCENT,
                        width=inner_w, pad=5)]

    card = Table([[x] for x in out], colWidths=[FRAME_W])
    card.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.7, RULE),
        ("LINEBEFORE", (0, 0), (0, -1), 2.4, ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        # zero per-row padding; restore breathing room only at the card's outer edges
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
        canv.setStrokeColor(RULE); canv.setLineWidth(0.5)
        canv.line(LM, BM - 7, PAGE_W - RM, BM - 7)
        canv.setFont(FONT, 7.0); canv.setFillColor(GREY)
        canv.drawString(LM, BM - 16, "FIN3004 Corporate Finance \u2014 Final Examination Revision Note")
        canv.drawRightString(PAGE_W - RM, BM - 16, "Page %d" % doc.page)
        canv.restoreState()


# ================================================================== content
story = []
A = story.append

A(P("FIN3004 Corporate Finance", "title"))
A(Spacer(1, 1))
A(P("Final Examination Revision Note &nbsp;\u00b7&nbsp; 2026\u201327 Semester 1", "sub"))
A(Spacer(1, 7))

meta_rows = [
    ["Coverage", "Part A: 11 structured questions &nbsp;\u00b7&nbsp; "
                 "Part B: 23 multiple-choice questions &nbsp;\u00b7&nbsp; 34 items in total"],
    ["Sources", "FIN3004 revision exercise 2026\u201327 S1 (questions only); mid-term revision set "
                "of questions with answers (2022); lectures 1\u201311."],
    ["Answer placement", "The answer is the single bold line at the bottom of every card. In Part B "
                         "the correct option letter is given first."],
    ["Verification", "Every figure was recomputed from the stated inputs and checked against the "
                     "lecture slides. Errors in the official solutions are flagged in \u00a74, "
                     "never silently corrected."],
]
t = Table([[Paragraph(a, st("mk", fontName=FONT_B, fontSize=7.9, leading=11, textColor=ACCENT)),
            Paragraph(b, st("mv", fontSize=7.9, leading=11))] for a, b in meta_rows],
          colWidths=[27*mm, FRAME_W - 27*mm - 2])
t.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
    ("LINEBELOW", (0, 0), (-1, -2), 0.35, RULE)]))
A(callout([t], colors.white, RULE, pad=7))
A(Spacer(1, 6))
A(callout([P(
    "<b>How to use this note.</b> Cover the tinted answer line at the bottom of each card, work the "
    "question cold, then uncover and check. The amber box above the answer records the trap in that "
    "question \u2014 usually a convention rather than the finance itself. Part A figures are given in the "
    "order the question asks for them; Part B gives the option letter plus the one-line reason.", "body")],
    ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

# ---------------------------------------------------------------- conventions
A(KeepTogether([
    band("1&nbsp;&nbsp;Convention register \u2014 settle these before you compute"),
    Spacer(1, 4),
    P("Most marks lost on this paper are lost on a convention, not on the finance. This register "
      "records what this course actually uses, taken from the lecture slides, so that the answer "
      "lines below are internally consistent.", "small"),
    Spacer(1, 5),
    datatable(["Convention", "Rule used in this course"], [
        ["Discount rate for leasing",
         "After-tax cost of secured debt, R<sub>B</sub>(1 \u2212 T<sub>c</sub>). Lecture 7: "
         "7.57575% \u00d7 (1 \u2212 34%) = 5%."],
        ["Depreciation", "Straight-line to zero over the lease term; the shield D \u00d7 T<sub>c</sub> "
                         "accrues at each year-end of the term."],
        ["Interest tax shield", "PV = T<sub>c</sub>B for perpetual debt, so V<sub>L</sub> = "
                                "V<sub>U</sub> + T<sub>c</sub>B."],
        ["Levered cost of equity",
         "R<sub>S</sub> = R<sub>0</sub> + (B/S<sub>L</sub>)(1 \u2212 T<sub>c</sub>)(R<sub>0</sub> \u2212 "
         "R<sub>B</sub>), with <b>market-value</b> weights and the <i>new</i> equity value."],
        ["WACC weights", "Market values. The debt term carries (1 \u2212 T<sub>c</sub>). Preferred "
                         "shares enter at R<sub>P</sub> = D<sub>P</sub>/P<sub>P</sub> with no tax "
                         "adjustment."],
        ["CAPM", "R<sub>E</sub> = R<sub>F</sub> + \u03b2(R<sub>M</sub> \u2212 R<sub>F</sub>). The "
                 "bracketed term is the <i>market risk premium</i>; R<sub>M</sub> = R<sub>F</sub> + MRP."],
        ["Homemade dividend", "Pay out, then sell enough shares at the <i>ex-dividend</i> price to "
                              "cover the shortfall."],
        ["Homemade leverage", "Borrow the same debt-equity ratio as the levered firm and hold "
                              "unlevered shares."],
        ["Rights issues", "Ex-rights P = (N \u00b7 P<sub>old</sub> + P<sub>sub</sub>)/(N + 1); one "
                          "right = P<sub>old</sub> \u2212 ex-rights P = (P<sub>old</sub> \u2212 "
                          "P<sub>sub</sub>)/(N + 1)."],
        ["Z-score (public manufacturer)",
         "3.3(EBIT/TA) + 1.2(NWC/TA) + 1.0(Sales/TA) + 0.6(MV equity/BV debt) + 1.4(RE/TA); "
         "cut-offs 1.81 and 2.99."],
        ["Callable bond", "Call price = par + premium. The call provision is the <i>bondholder's</i> "
                          "loss, so it is subtracted, probability-weighted, then discounted."],
        ["Refunding", "Perpetual coupon saving \u0394C/r versus call premium plus transaction cost; "
                      "apply (1 \u2212 T<sub>c</sub>) to both if a tax rate is given."],
        ["Convertibles &amp; warrants", "SBV = face/(1 + r)<super>n</super>; conversion value = "
                                        "ratio \u00d7 P; option value = price \u2212 SBV."],
    ], [45*mm, FRAME_W - 45*mm]),
]))
A(Spacer(1, 10))

# ---------------------------------------------------------------- PART A
A(band("2&nbsp;&nbsp;Part A \u2014 structured questions (Revision Exercise 2026\u201327 S1)"))
A(Spacer(1, 4))
A(P("Eleven questions. Each card states the question as set, the trap in the amber box, then the "
    "answer line in the order the question asks for it. The exercise does not print mark values, "
    "so none are shown here \u2014 check the weighting against your own paper.", "small"))
A(Spacer(1, 6))

A(KeepTogether(qcard(
    1, "Cost of capital", "",
    [P("Fit-Coin Co. is a 2023-vintage cryptocurrency investment company. Analysts argue that many "
       "similar platforms rest on shaky, unsustainable foundations and must adjust strategy after "
       "years of growth that could not last.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Debt-to-equity ratio 2:1, cost of equity 13%, cost of debt 9%, tax rate 34%. "
       "Find the WACC.", "qtext"),
     P("<b>(b)</b> Risk-free rate 2%, equity beta 1.1. Find (i) the market risk premium and "
       "(ii) the market return under CAPM.", "qtext")],
    answer=["<b>(a)</b> Convention B/S = 2 \u21d2 D/(D + E) = 2/3: WACC = 0.09(1 \u2212 0.34)(2/3) + "
            "0.13(1/3) = <b>8.29%</b>",
            "<b>(b)</b> (i) MRP = (13% \u2212 2%)/1.1 = <b>10%</b> &nbsp;&nbsp; "
            "(ii) R<sub>M</sub> = 2% + 10% = <b>12%</b>"],
    note="The official solution prints \u201cmarket returns = market risk premium \u2212 risk free rate\u201d, "
         "a sign slip that yields 8%. CAPM reads R<sub>E</sub> = R<sub>F</sub> + \u03b2(MRP), so "
         "R<sub>M</sub> = 12%. In (a) the setter reads the ratio as B/S = 2, so D/(D+E) = 2/3. If you instead read 2:1 literally on both sides you get 10.56% \u2014 state which weight basis you used."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    2, "Homemade dividend policy", "",
    [P("Goblet Inc.: excess cash $10,000, other assets $55,000, equity $65,000, 5,000 shares, "
       "earnings $8,000, current price $19. No taxes or transaction costs. Goblet will pay out half "
       "of the excess cash as a dividend. Donald owns 100 shares but prefers a dividend of $2 per "
       "share. Under dividend irrelevance, what should he do? (Fractional shares allowed; 2 d.p.)",
       "qtext")],
    answer=["Dividend = $5,000/5,000 = <b>$1.00</b> \u2192 Donald receives $100 and needs $100 more. "
            "Ex-div price = $19 \u2212 $1 = <b>$18</b>; sell $100/$18 = <b>5.56 shares</b> \u2192 holds "
            "<b>94.44 shares</b> worth <b>$1,700</b>, plus $200 cash = <b>$1,900</b> \u2014 identical to "
            "a $2 dividend on 100 shares."],
    note="Two different prices, two different jobs. $17 is the price after a hypothetical $2 dividend; "
         "the actual dividend is $1, so the ex-div price is $18. Check the identity "
         "94.44 \u00d7 $18 + 5.56 \u00d7 $18 = 100 \u00d7 $18 = $1,800 of pre-dividend value."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    3, "Dividend vs repurchase vs +NPV investment", "",
    [P("GreenTech Electronics (GEL) is all-equity with 500,000 shares at $40. Assets: excess cash "
       "$5m, other assets $15m. Net income $1.5m a year. GEL's ESG rating fell on high energy use and "
       "a carbon tax looms. Options for the $5m: <b>A</b> special dividend of $10 per share; "
       "<b>B</b> repurchase at $40; <b>C</b> green technology saving $450,000 a year in perpetuity, "
       "discount rate 8%. No taxes, transaction or signalling effects.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> For A and B: post-payout price, EPS, P/E, and the value of a 1,000-share holding "
       "when no shares are sold. What does this imply about dividend versus repurchase? "
       "&nbsp;<b>(b)</b> For C: NPV, price after the announcement, value of 1,000 shares, then rank "
       "A, B and C. &nbsp;<b>(c)</b> Discuss the essential payout-policy considerations.", "qtext")],
    answer=["<b>(a) A:</b> P = $15m/500,000 = <b>$30</b>; EPS <b>$3.00</b>; P/E <b>10</b>; holding "
            "$30,000 + $10,000 = <b>$40,000</b>. <b>B:</b> repurchase 125,000, 375,000 remain; "
            "P <b>$40</b>; EPS <b>$4.00</b>; P/E <b>10</b>; holding <b>$40,000</b> \u2014 the form of "
            "payout is irrelevant to wealth.",
            "<b>(b)</b> PV = $450,000/0.08 = $5,625,000; NPV = <b>$625,000</b>; P = $20,625,000/"
            "500,000 = <b>$41.25</b>; holding <b>$41,250</b> \u2014 prefer <b>Plan C</b>."],
    note="The finance is in the P/E. Repurchase lifts EPS from $3.00 to $4.00 while the price stays "
         "at $40, so the P/E falls to 10: a buyback raises EPS but creates no value on its own. For "
         "(c), use five headings \u2014 residual/NPV priority, signalling, agency cost of free cash "
         "flow, clientele effect, and flexibility."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    4, "Capital structure without tax (MM I)", "",
    [P("Better Tomorrow (BT) is all-equity with 600,000 shares and pays out all earnings. Perpetual "
       "EBIT: downturn (probability 40%) $450,000; upturn (60%) $700,000. The required return on "
       "unlevered equity is 10%. Proposal: borrow $3,000,000 at 6% and repurchase shares at the "
       "current price. Perfect capital markets, no taxes, investors borrow and lend at 6%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Using expected EBIT and MM I, find firm value, share price and EPS before and after "
       "borrowing. &nbsp;<b>(b)</b> Alex Lee wants 1,000 shares of levered BT. If BT stays all-equity, "
       "show the homemade-leverage trades that replicate his annual earnings in each state, and state "
       "the implication for firm value.", "qtext")],
    answer=["<b>(a)</b> E[EBIT] = 0.4(450,000) + 0.6(700,000) = <b>$600,000</b>; V<sub>U</sub> = "
            "$600,000/0.10 = <b>$6,000,000</b>; P = <b>$10</b>. V<sub>L</sub> = V<sub>U</sub>; "
            "E = $3,000,000; repurchase 300,000 \u2192 300,000 shares at <b>$10</b>. EPS "
            "<b>$0.75 / $1.1667</b> unlevered, <b>$0.90 / $1.7333</b> levered.",
            "<b>(b)</b> Borrow $10,000 at 6% and buy <b>2,000</b> unlevered shares: $1,500 − $600 = <b>$900</b> and $2,333 − $600 = <b>$1,733</b> in "
            "the two states \u2014 identical to 1,000 levered shares, so capital structure does not "
            "affect firm value."],
    note="The official solution prints E[EBIT] = \u2153(400,000) + \u2154(700,000) = $600,000, which "
         "cannot be reconciled with the question as set (40/60 with a $450,000 downturn). The question "
         "and the solution disagree; the coincidence is that both give $600,000. In the exam, quote "
         "the inputs you were actually given and show E[EBIT] = $600,000, since every later figure "
         "depends on it."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    5, "Capital structure with tax; Altman Z-score", "",
    [P("<b>(a)</b> BT's statements: total assets $6,500,000; working capital $350,000; retained "
       "earnings $1,000,000; total liabilities $4,200,000 (including a $3,000,000 loan); sales "
       "$1,300,000; EBIT $650,000; market value of equity $2,300,000. Compute the Altman Z-score for "
       "a public manufacturer and interpret it.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(b)</b> David Airline is unlevered with value $500. Tax rate 35%. It will take on $200 of "
       "debt; cost of debt 10%; unlevered cost of equity in the industry 20%. Find the new firm value "
       "and the levered cost of equity.", "qtext")],
    answer=["<b>(a)</b> Z = 3.3(0.100) + 1.2(0.0538) + 1.0(0.200) + 0.6(0.5476) + 1.4(0.1538) = "
            "<b>1.14</b> \u2192 below 1.81: <b>high bankruptcy risk</b>.",
            "<b>(b)</b> V<sub>L</sub> = 500 + 0.35(200) = <b>$570</b>; S<sub>L</sub> = <b>$370</b>; "
            "R<sub>S</sub> = 0.20 + (200/370)(1 \u2212 0.35)(0.20 \u2212 0.10) = <b>23.51%</b>"],
    note="In the Z-score the equity/debt ratio mixes <i>market</i> equity with <i>book</i> total "
         "liabilities \u2014 that is the standard construction. In (b) the MM II weight is "
         "B/S<sub>L</sub> using the <i>new</i> equity value $370, not the pre-leverage $500."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    6, "Callable bond and refunding", "",
    [P("Canton Industries will raise $2,000,000 by issuing perpetual callable bonds, face $1,000, "
       "annual coupon $68.52. The bonds are callable after one year and the call premium is two "
       "annual coupons. The current market rate is 7%: there is a 0.3 probability that next year's "
       "rate rises to 10% and a 0.7 probability that it falls to 6%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Value the call provision, assuming the bonds are called if rates fall. "
       "&nbsp;<b>(b)</b> One year later the rate is 6%. Should CIL refund by issuing a new perpetual "
       "bond if the transaction cost is $30,000? Ignore tax.", "qtext")],
    answer=["<b>(a)</b> Non-callable: $68.52/0.06 = $1,142.00. Call price = $1,000 + 2($68.52) = "
            "$1,137.04. Call value = 0.7($1,142.00 \u2212 $1,137.04)/1.07 = <b>$3.24</b>",
            "<b>(b)</b> Cost = 2,000(2 \u00d7 $68.52) + $30,000 = <b>$304,080</b>; benefit = "
            "$2,000,000(6.852% \u2212 6%)/6% = <b>$284,000</b> \u2192 cost &gt; benefit, "
            "<b>do not refund</b>"],
    note="The call is the <i>issuer's</i> option, so its value is a deduction from the bond price: "
         "note the minus sign, the 0.7 probability weight, and the discount of one year at 1.07. In "
         "(b) the premium is charged on all 2,000 bonds, not on the $2,000,000 in aggregate."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    7, "Leasing (NAL)", "",
    [P("A 4-year truck lease: four payments of $300,000, the first at the end of year 1. The truck "
       "costs $1,000,000 and is straight-line depreciated to a zero salvage value over 4 years; "
       "actual salvage value is negligible. The firm borrows at 10%; tax rate 35%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> NPV of the lease relative to purchase, operating lease. &nbsp;<b>(b)</b> Same, with "
       "payments at the beginning of each year. &nbsp;<b>(c)</b> What else belongs in the "
       "lease-versus-buy decision besides the purchase price, the lease payment and the depreciation "
       "tax shield?", "qtext")],
    answer=["R = 10%(1 \u2212 0.35) = 6.5%; PVIFA(6.5%, 4) = 3.4258. <b>(a)</b> NPV = $1,000,000 "
            "\u2212 ($195,000 + $87,500)(3.4258) = <b>+$32,212</b> \u2192 lease.",
            "<b>(b)</b> NPV = $1,000,000 \u2212 [$195,000(1.065) + $87,500](3.4258) = "
            "<b>\u2212$11,210</b> \u2192 buy. <b>(c)</b> Maintenance and insurance shifted to the lessor; "
            "transaction and negotiation costs of buying; residual-value risk; obsolescence; "
            "cancellation terms; off-balance-sheet presentation; relative tax positions."],
    note="The classic trap. Switching to an annuity due multiplies the <i>lease</i> term by "
         "(1 + 0.065) but leaves the depreciation tax shield an ordinary annuity, because the shield "
         "is a year-end cash flow. One timing change flips the sign of the recommendation."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    8, "Mergers and acquisitions", "",
    [P("Sligo has 2,300 shares at $20 and plans to acquire Thorton, which has 1,800 shares at $15. "
       "Both are all-equity. Combined cash flow rises by $800 a year in perpetuity; the discount rate "
       "is 10%.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Value of Thorton to Sligo. &nbsp;<b>(b)</b> Cost of acquisition if Thorton accepts "
       "$18 cash per share. &nbsp;<b>(c)</b> NPV to Sligo. &nbsp;<b>(d)</b> Maximum cash offer per "
       "share that still leaves a positive NPV.", "qtext")],
    answer=["<b>(a)</b> \u0394V = $800/0.10 = $8,000; value = $27,000 + $8,000 = <b>$35,000</b> "
            "&nbsp;&nbsp; <b>(b)</b> Cost = 1,800 \u00d7 $18 = <b>$32,400</b> &nbsp;&nbsp; "
            "<b>(c)</b> NPV = $35,000 \u2212 $32,400 = <b>$2,600</b>",
            "<b>(d)</b> Maximum offer = $35,000/1,800 = <b>$19.44</b> per share"],
    note="Three different numbers: $15 is Thorton's stand-alone price, $18 is the cash offer, and "
         "$19.44 is where Sligo's NPV is exactly zero. A value-creating offer lies strictly between "
         "the stand-alone price and $19.44."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    9, "Rights offering", "",
    [P("Neighbour Sell Ltd. has 10,000 shares worth $16 each and raises funds through a rights issue "
       "of one new share for every four held, at $14.", "qtext"),
     Spacer(1, 2.5),
     P("<b>(a)</b> Find the ex-rights value per share and the theoretical value of one right (one "
       "share, one right). &nbsp;<b>(b)</b> Discuss the advantages and drawbacks of a rights offering "
       "relative to a general cash offer.", "qtext")],
    answer=["<b>(a)</b> Ex-rights = (4 \u00d7 $16 + 1 \u00d7 $14)/5 = <b>$15.60</b>; one right = "
            "$16 \u2212 $15.60 = ($16 \u2212 $14)/(4 + 1) = <b>$0.40</b>",
            "<b>(b)</b> Advantages: no dilution for subscribers, lower flotation cost, faster, less "
            "information asymmetry. Drawbacks: uncertain take-up, possible negative signal, "
            "subscription discount, administrative burden."],
    note="Four old shares plus one new share makes five shares in total, so the denominator is "
         "(N + 1) = 5 and not 4. Writing (P \u2212 P<sub>sub</sub>)/N gives $0.50, the most common "
         "error on this question."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    10, "Convertible bonds and warrants", "",
    [P("<b>(a)</b> A-Go-Go issued a zero-coupon convertible due in 10 years: face $1,000, conversion "
       "ratio 25 shares, current price $12, convertible trading at $400, appropriate discount rate "
       "10%. Find (i) the straight bond value, (ii) the conversion value, (iii) the option value.",
       "qtext"),
     Spacer(1, 2.5),
     P("<b>(b)</b> A firm has 100 shares and 40 warrants about to expire, all of which will be "
       "exercised. The market value of assets net of debt is $2,000 and there is no debt. Each "
       "warrant buys 2 shares at $15. Find the share price.", "qtext")],
    answer=["<b>(a)</b> (i) SBV = $1,000/(1.10)<super>10</super> = <b>$385.54</b>; (ii) conversion "
            "value = 25 \u00d7 $12 = <b>$300</b>; (iii) option value = $400 \u2212 $385.54 = "
            "<b>$14.46</b>",
            "<b>(b)</b> Proceeds = 40 \u00d7 2 \u00d7 $15 = $1,200; assets $3,200; shares 100 + 80 = "
            "180 \u2192 price = <b>$17.78</b>"],
    note="The option value is measured against the <i>straight bond</i> value, not the conversion value "
         "of $300; mixing those bases is the standard error. In (b) the exercise proceeds must enter "
         "the asset value before dividing by the enlarged share count."
)))

A(Spacer(1, 5))
A(KeepTogether(qcard(
    11, "ESG and corporate finance", "",
    [P("<b>(a)</b> Which ESG considerations bear on a decision to invest in green technology? "
       "&nbsp;<b>(b)</b> How may ESG considerations affect a firm's capital-structure decisions? "
       "&nbsp;<b>(c)</b> Apply the ESG framework to a firm proposing a rights offering to fund AI "
       "systems: which factors arise, and how can the impacts be reduced? (Hints: energy use, "
       "workforce layoffs, unethical AI use and customer data.) &nbsp;<b>(d)</b> What are the "
       "possible impacts of ESG on an equity rights offering?", "qtext")],
    answer=["<b>(a)</b> Green investment lifts the ESG rating but diverts funds from payout to "
            "reinvestment; carbon-tax and transition risk change future cash flows; a better rating "
            "lowers perceived risk and cost of capital; guard against greenwashing.",
            "<b>(b)</b> A strong ESG profile brings cheaper debt (green bonds, sustainability-linked "
            "loans) and lowers WACC; ESG-linked covenants raise compliance cost and the penalty for "
            "missing targets, which discourages leverage; firms with high ESG risk rely more on "
            "equity.",
            "<b>(c)</b> E: data-centre energy and e-waste \u2192 efficient hardware, renewables, "
            "recycling. S: assembly-line displacement \u2192 retraining and upskilling. G: ethical AI "
            "and household data privacy \u2192 transparent governance and data-protection compliance.",
            "<b>(d)</b> Investor appetite shifts subscription rates; use-of-proceeds clauses; "
            "discount-price pressure where ESG risk deters participation; forced raises after an ESG "
            "scandal are dilutive."],
    note="Award structure: one sentence per factor, then the mitigation, then the financing "
         "consequence. Credit goes to the <i>link</i> between the ESG factor and a corporate-finance "
         "variable \u2014 cash flow, discount rate, payout, leverage \u2014 not to ESG description in "
         "the abstract."
)))

# ---------------------------------------------------------------- PART B
A(Spacer(1, 10))
A(band("3&nbsp;&nbsp;Part B \u2014 multiple choice (Mid-term revision set, 23 questions)"))
A(Spacer(1, 4))
A(P("The correct letter is given first on each answer line, followed by the one-line reason. "
    "Letters are cross-checked against the bold options in the answer version of the set; every "
    "computation was re-derived independently. Where a key is defensible only under one reading, "
    "the amber box says so.", "small"))
A(Spacer(1, 5))

MCQ = [
 (1, "Objective of the CFO",
  "Which of the following is what a CFO should be trying to do for the firm?",
  ["Maximise revenues", "Maximise the dividend payout ratio",
   "Maximise the current value per share of the existing stock"],
  "<b>C</b> \u2014 the goal is to maximise the current market value of existing shareholders' equity.",
  None),
 (2, "IRR decision rule",
  "An investment costs $12,000 with expected cash flows of $4,000 for 7 years. The required return "
  "is 15.23%. The IRR is ___ for the project, so we should ___ the project.",
  ["14%, accept", "27.12%, accept", "27.12%, reject"],
  "<b>B</b> \u2014 $4,000 \u00d7 PVIFA(r, 7) = $12,000 gives r \u2248 27.12%, above the 15.23% hurdle, "
  "so accept.",
  "The required return is the hurdle; the IRR is the project's own yield. Reject only if IRR falls "
  "below the hurdle."),
 (3, "IRR versus required return",
  "Cash flows: \u2212$24,000; $8,000; $12,000; $9,000. The IRR is found at 9.89%. Should the project "
  "be accepted if the required rate of return is 8.95%?",
  ["Yes, because the IRR exceeds the required return by 2.1%",
   "Yes, because the IRR is positive",
   "Yes, because the IRR is larger than the required return"],
  "<b>C</b> \u2014 9.89% &gt; 8.95%, so accept; the gap is 0.94 percentage points, not 2.1%, which "
  "makes A numerically false.",
  "Discounting the given flows at 9.89% gives NPV \u2248 0, confirming the stated IRR. A positive NPV, "
  "not a positive IRR, is the decision criterion."),
 (4, "Incremental cash flow",
  "Which of the following is <i>not</i> an example of an incremental cash flow? I. A decrease in net "
  "working capital. II. A change in the value of goods sold. III. An increase in interest paid on "
  "bonds.",
  ["III only", "II and III", "I only"],
  "<b>A</b> \u2014 interest paid is a financing cash flow and is excluded, since it already sits "
  "inside the discount rate. I and II are incremental.",
  None),
 (5, "Meaning of WACC",
  "The weighted average cost of capital for a firm is:",
  ["Used to discount future expected cash flows when the firm has debt and equity in its capital "
   "structure",
   "The discount rate the firm should apply to all the projects it undertakes",
   "The return the firm must earn on its existing liabilities to maintain the value of its equity"],
  "<b>A</b> \u2014 WACC discounts the firm's overall (unlevered) cash flows. Option B fails because a "
  "single WACC only fits projects of comparable risk.",
  None),
 (6, "WACC with three components",
  "Donald &amp; Sons: 80,000 bonds at 110% of $1,000 face with a 6% yield to maturity; 4 million "
  "ordinary shares with beta 1.2 at $45; T-bill 1%; market risk premium 8%; 500,000 preferred shares "
  "paying $1.50 with a market price of $20. Corporate tax rate 17%. What is the WACC?",
  ["10.38%", "9.03%", "8.71%"],
  "<b>C</b> \u2014 market values: debt $88m, equity $180m, preferred $10m (total $278m). "
  "R<sub>E</sub> = 1% + 1.2(8%) = 10.6%; R<sub>P</sub> = $1.50/$20 = 7.5%; after-tax "
  "R<sub>D</sub> = 6%(0.83) = 4.98% \u2192 WACC = 8.71%.",
  "Two traps. The bonds are quoted at 110% of face, so each is worth $1,100 and the debt "
  "weight is $88m, not $80m. And preferred dividends are not tax-deductible, so that term takes "
  "no (1 \u2212 T<sub>c</sub>) factor."),
 (7, "Pre-tax cost of debt",
  "What is the pre-tax cost of debt for a corporation with an 8% after-tax cost of debt and a 17% "
  "tax rate?", ["15.38%", "9.64%", "6.64%"],
  "<b>B</b> \u2014 8%/(1 \u2212 0.17) = 9.64%; you gross up to undo the tax shield.",
  None),
 (8, "Dividend chronology",
  "The date on which the board of directors passes a resolution authorising payment of a dividend is "
  "the ___ date.", ["Payment date", "Declaration date", "Record date"],
  "<b>B</b> \u2014 the board's resolution is passed on the declaration date.", None),
 (9, "Low-payout argument",
  "Which one of the following is an argument in favour of a low dividend policy?",
  ["A majority of stockholders have other investment opportunities offering higher rewards at similar "
   "risk",
   "Corporate tax rates exceed personal tax rates",
   "Personal tax rates exceed corporate taxes"],
  "<b>C</b> \u2014 if personal taxes on dividends exceed the corporate tax, retention is "
  "tax-preferred.",
  "Option A is an argument for a <i>high</i> payout, since shareholders can reinvest better "
  "themselves."),
 (10, "Ex-dividend entitlement",
  "On Friday 1 October John bought 3,000 HPP shares; three days later he sold 400; on 7 October he "
  "sold 300 more. A month earlier HPP had announced a $0.35 cash dividend payable 14 December to "
  "holders of record on Friday 8 October. The ex-dividend date is one business day before the record "
  "date. How much will John receive on 14 December?",
  ["$805", "$910", "$1,050"],
  "<b>B</b> \u2014 2,600 \u00d7 $0.35 = $910. Record date Friday 8 Oct, so the ex-date is Thursday "
  "7 Oct. The 400 shares sold on 4 October were sold <i>cum dividend</i>, so the buyer takes that "
  "dividend; the 300 sold on 7 October, the ex-date, are sold <i>ex dividend</i>, so John keeps it.",
  "The rule from Lecture 3: whoever <i>buys</i> on or after the ex-date does not receive the "
  "dividend. So a sale <i>before</i> the ex-date gives the dividend away, and a sale <i>on</i> the "
  "ex-date keeps it. Option A ($805) comes from counting 2,300, i.e. retaining the dividend on the "
  "400 shares sold cum dividend."),
 (11, "Stock dividend",
  "A firm has 10,000 shares outstanding at $550 and announces a 5% stock dividend. An investor holds "
  "200 shares. Does the value of the investor's shares change?",
  ["Yes, it increases by 5%", "Yes, it falls by 5%", "No"],
  "<b>C</b> \u2014 a stock dividend leaves proportional ownership and total value unchanged; the "
  "investor simply holds 210 shares at a proportionally lower price.", None),
 (12, "Levered equity value",
  "Teresa Music Studio is all-equity with 80,000 shares at $42 and a 12% cost of equity; tax rate "
  "34%. It will add $1 million of 8% debt issued at par. What is the levered value of the equity?",
  ["$2.4 million", "$2.7 million", "$3.3 million"],
  "<b>B</b> \u2014 V<sub>U</sub> = 80,000 \u00d7 $42 = $3.36m; V<sub>L</sub> = 3.36 + 0.34(1.00) = "
  "$3.70m; S<sub>L</sub> = 3.70 \u2212 1.00 = $2.70m.",
  "The shield is T<sub>c</sub>B on the $1m of new debt only. $2.36m differs from both of the "
  "remaining options, so an arithmetic slip shows up immediately \u2014 which means the shield must be "
  "included. Never stop at V<sub>L</sub>: the question asks for the value of the <i>equity</i>."),
 (13, "M&amp;M Proposition II",
  "Which of the following about M&amp;M Proposition II are correct? i. It supports the argument that "
  "capital structure is irrelevant to firm value. ii. The cost of equity depends on the return on "
  "debt, the debt-equity ratio and the tax rate. iii. A firm's cost of equity is a positive linear "
  "function of its debt-equity ratio.",
  ["i and ii", "ii and iii", "i and iii"],
  "<b>B</b> \u2014 Proposition II describes a rising R<sub>S</sub>; statement i belongs to "
  "Proposition I.",
  "In the tax version R<sub>S</sub> = R<sub>0</sub> + (B/S)(1 \u2212 T<sub>c</sub>)(R<sub>0</sub> \u2212 "
  "R<sub>B</sub>), which is why the tax rate appears in ii."),
 (14, "Homemade leverage",
  "HSU Inc. is all-equity with 15,000 shares at $50. It will issue $250,000 of 8% debt and repurchase "
  "shares. EBIT is $20,000. Anson owns 500 shares and wants to use homemade leverage to offset the "
  "firm's leverage. Anson should:",
  ["Buy an additional 167 shares",
   "Sell 167 shares and invest the proceeds in HSU debt",
   "Sell 250 shares and invest the proceeds in HSU debt"],
  "<b>B</b> \u2014 sell 167 shares (one third of the 500-share holding) and hold the proceeds in HSU "
  "debt, giving the same debt-to-equity ratio as the firm.",
  "One third of 500 is 166.7. Option C over-sells: 250 shares would imply a 1:1 ratio, which is the "
  "debt-to-<i>original</i>-equity ratio before the repurchase."),
 (15, "Unlevered firm value",
  "Nasuki Tea has debt with a market value of $2,200 at a 7.5% cost of debt. Expected EBIT is "
  "$3,800, the unlevered cost of capital is 14.5% and the tax rate 35%. Its unlevered firm value is:",
  ["$15,604.48", "$17,804.48", "$17,034.48"],
  "<b>C</b> \u2014 V<sub>U</sub> = EBIT(1 \u2212 T<sub>c</sub>)/R<sub>0</sub> = 3,800(0.65)/0.145 = "
  "$17,034.48.",
  "Option B is the <i>levered</i> value, 17,034.48 + 0.35(2,200) = $17,804.48. Always check whether "
  "the question asks for V<sub>U</sub> or V<sub>L</sub>."),
 (16, "Levered cost of equity",
  "On the same facts, Nasuki Tea's levered cost of equity is approximately:",
  ["0.15", "0.14", "0.18"],
  "<b>A</b> \u2014 R<sub>S</sub> = 0.145 + (2,200/15,604.48)(1 \u2212 0.35)(0.145 \u2212 0.075) = "
  "15.14%.",
  "The weight uses S<sub>L</sub> = V<sub>L</sub> \u2212 B = 17,804.48 \u2212 2,200 = $15,604.48 "
  "(option A of the previous question), so the two questions are linked by design."),
 (17, "Bankruptcy",
  "Bankruptcy:", ["Creates value for a firm",
                  "Causes a firm to lose value equal to the bankruptcy costs",
                  "Costs are limited to legal and administrative fees"],
  "<b>B</b> \u2014 direct and indirect distress costs destroy value.",
  "Option C understates the cost: indirect costs (lost customers, departing staff, supplier terms) "
  "usually dwarf the legal and administrative fees."),
 (18, "Debt versus equity claims",
  "Which of the following statements is true?",
  ["Interest on debt is an expense, while dividends are a return on capital",
   "Unpaid common dividends can result in liquidation of the firm",
   "One cost of issuing equity is the possibility of financial distress, while no financial distress "
   "is associated with debt"],
  "<b>A</b> \u2014 interest is a tax-deductible expense; dividends are paid from after-tax profit as "
  "a return on capital.", None),
 (19, "Why V<sub>L</sub> \u2260 V<sub>U</sub> with taxes",
  "In the real world with corporate taxation, MM Proposition I (V<sub>L</sub> = V<sub>U</sub>) does "
  "not hold because:",
  ["Levered firms pay less tax than identical unlevered firms",
   "Bondholders require higher rates of return than stockholders",
   "Dividends are no longer relevant with taxes"],
  "<b>A</b> \u2014 the interest tax shield is exactly why V<sub>L</sub> = V<sub>U</sub> + "
  "T<sub>c</sub>B.", None),
 (20, "Risky debt pricing",
  "AI Robotics will earn $120 in one year if it does well, and debtholders are promised $80. If it "
  "does poorly, earnings will be $20 and repayment to debtholders only $10 because of financial "
  "distress costs. The probability of doing well is 60%. If bondholders are fully aware of these "
  "costs, what will they pay for the debt? The interest rate on the bonds is 7%.",
  ["$35.51", "$38.00", "$48.59"],
  "<b>C</b> \u2014 E[payoff] = 0.6($80) + 0.4($10) = $52; price = $52/1.07 = $48.59.",
  "The poor state pays only $10 <i>because</i> of distress costs, so do not use the promised $80 in "
  "both states. Option B comes from ignoring the shortfall."),
 (21, "After-tax cost of refunding",
  "Kowloon TV Mall has an outstanding bond callable at $1,340; the total value of the bond issue is "
  "$100 million. The company will issue a new bond and use the proceeds to buy back the old one; the "
  "transaction cost is $1,310,000 and the tax rate is 30%. The total after-tax cost of refunding is "
  "approximately:",
  ["$24.7 million", "$42.5 million", "$185.5 million"],
  "<b>A</b> \u2014 premium = $1,340 \u2212 $1,000 = $340 on 100,000 bonds = $34m, plus $1.31m of "
  "transaction cost; after tax at 30%: ($34m + $1.31m)(0.70) = $24.72m.",
  "$1,340 is the call <i>price</i>; the premium is the excess over par. Apply (1 \u2212 T<sub>c</sub>) "
  "to the pooled cost, premium plus transaction cost."),
 (22, "Retiring debt early",
  "If a firm retires or extinguishes a debt issue before maturity, the total amount it pays is:",
  ["The call premium", "The call price", "The sinking fund"],
  "<b>B</b> \u2014 the issuer pays the call price, which is par plus the premium; the premium alone "
  "is only the excess.", None),
 (23, "Will the bond be called?",
  "Quick-Quick-Move has a perpetual callable bond with a 4% annual coupon, callable in one year at a "
  "call price of $1,110. There is a 35% chance the long-term rate will be 5.5% in one year and a 65% "
  "chance it will be 3.3%; the current rate is 4%.",
  ["The bond will be called as soon as the contract allows",
   "The bond will not be called even though the contract allows",
   "This cannot be determined"],
  "<b>A</b> \u2014 compare the perpetual value with the call price. At 3.3% the bond is worth "
  "$40/0.033 = $1,212 &gt; $1,110, so calling pays; at 5.5% it is worth $727 &lt; $1,110, so it is "
  "left alone. Since calling is optimal in the high-value state, the bond will be called.",
  "The issuer calls to refinance cheaply, so compare C/r with the call price, not with par. The 65% "
  "probability governs how likely the call is, not whether the issuer would exercise it."),
]

for qid, topic, stem_text, opts, ans, note in MCQ:
    A(KeepTogether(qcard(qid, topic, "MCQ", [P(stem_text, "qtext")],
                         options=opts, answer=[ans], note=note)))
    A(Spacer(1, 5))

# ---- quick-check key
A(Spacer(1, 5))
key_letters = ["C", "B", "C", "A", "A", "C", "B", "B", "C", "B", "C",
               "B", "B", "B", "C", "A", "B", "A", "A", "C", "A", "B", "A"]
hdr = [str(i + 1) for i in range(23)]
keyrow = []
for q, l in zip(hdr, key_letters):
    keyrow.append(f"<b>{q}</b>")
cells = [[Paragraph(c, st("kc", fontSize=8, leading=10, alignment=1)) for c in hdr],
         [Paragraph(f"<b>{l}</b>", st("kl", fontSize=9, leading=11, alignment=1,
                                      textColor=ACCENT)) for l in key_letters]]
w = FRAME_W / 23
kt = Table(cells, colWidths=[w] * 23)
kt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), ACCENT_L),
    ("BACKGROUND", (0, 1), (-1, 1), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.4, RULE),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1),
    ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6)]))
A(KeepTogether([
    P("Part B quick check \u2014 cover the answer lines, work the 23 items, then mark from this grid.",
      "small"),
    Spacer(1, 3), kt]))
A(Spacer(1, 10))

# ---------------------------------------------------------------- audit summary
A(KeepTogether([
    band("4&nbsp;&nbsp;Audit summary \u2014 where the official solutions need care"),
    Spacer(1, 4),
    P("Findings from recomputing every item against the lecture slides. They are recorded here, not "
      "silently corrected, so that you can decide what to write in the exam.", "small"),
    Spacer(1, 5),
    datatable(["Item", "What the official solution does", "Correct position", "Exam strategy"], [
        ["A1(a)", "Uses D/(D + E) = 2/3, treating the stated ratio as B/S. Reading \u201cdebt-to-"
                  "equity 2 to 1\u201d literally on both sides gives two different WACCs (10.56% or "
                  "5.72%).",
         "Setter's answer <b>8.29%</b>", "Say which weight basis you used."],
        ["A1(b)", "Writes \u201cmarket returns = MRP \u2212 R<sub>F</sub>\u201d, which yields 8%.",
         "R<sub>M</sub> = R<sub>F</sub> + MRP = <b>12%</b>", "Use 12%."],
        ["A2", "Quotes $17 as the ex-div price, but the declared dividend is $1, so the ex-div price "
               "is $18.",
         "Closing value <b>$1,700</b> + $200", "The final value is right; the intermediate line is "
         "wrong."],
        ["A4", "Prints E[EBIT] = \u2153 \u00d7 400,000 + \u2154 \u00d7 700,000, which cannot be "
               "reconciled with the question as set (40/60, downturn EBIT $450,000).",
         "E[EBIT] = <b>$600,000</b> either way", "State the probability table you used."],
        ["A7(b)", "Correct, but the asymmetry matters: only the lease term becomes an annuity due.",
         "NAL = <b>\u2212$11,210</b>", "Never multiply the depreciation shield by (1 + 0.065)."],
            ["B14", "The answer 167 implies a one-third debt ratio. $250,000 of debt becomes one third only if the equity base is $750,000, i.e. the debt-to-<i>original</i>-equity ratio.",
         "Key answer <b>B</b>", "Match the key, but show the ratio you used."],
        ["B15/B16", "The two are linked: $17,034.48 is V<sub>U</sub>, and $15,604.48 is "
                    "S<sub>L</sub> = V<sub>L</sub> \u2212 B.",
         "B15 = <b>C</b>, B16 = <b>A</b>", "Compute V<sub>L</sub> before R<sub>S</sub>."],
    ], [16*mm, 66*mm, 40*mm, FRAME_W - 122*mm]),
]))
A(Spacer(1, 8))

A(KeepTogether([callout([P(
    "<b>Three checks before you hand in.</b> (1) <i>State the convention</i> at the top of the "
    "answer: after-tax discount rate for leasing, market weights for WACC, ex-dividend price for "
    "homemade dividends. (2) <i>Reconcile the level</i>: is your figure on the same basis as the "
    "question asks \u2014 unlevered versus levered, per share versus total, before versus after? "
    "(3) <i>Check the sign</i>: a positive NAL means lease, a negative refunding NPV means do not "
    "refund, a Z-score below 1.81 means distress.", "body")],
    GREEN_L, GREEN, pad=7)]))

Doc("/home/user/claude-code/FIN3004_Final_Revision_Note.pdf").build(story)
print("built ok")
