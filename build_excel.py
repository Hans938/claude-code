# -*- coding: utf-8 -*-
"""
Generate Anta Sports (2020.HK) relative valuation workbook (.xlsx).

Design:
- All hardcoded source data live ONLY on Inputs_Data (blue input cells).
- Valuation sheet: every number is a live Excel formula linked to Inputs_Data.
- Sensitivity sheet: live PE x EPS matrix (+/-10% EPS) and implied upside matrix.
- Professional IB-style formatting: navy headers, gold highlight for subject/base case.

Source: Guosen Securities Amer Sports 3Q26 review, 2026-11-18 close comps table;
Anta / Li Ning / Xtep EPS = Bloomberg consensus. Prices as reported by source
(cross-market prices converted to RMB by source; P/E is the relative metric).
"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.marker import DataPoint

# ---------------------------------------------------------------- data
# price, eps25, eps26, eps27, pe25, pe26, pe27, g26(decimal), g27(decimal)
PEERS = [
    # company, ticker, group, price, e25, e26, e27, pe25, pe26, pe27, g26, g27
    ("Amer Sports",    "AS.N",    "Global", 201.56,  6.47,  8.59, 10.64, 31.2, 23.5, 18.9,  0.328, 0.239),
    ("Nike",           "NKE.N",   "Global", 238.96, 14.40, 10.53, 11.43, 16.6, 22.7, 20.9, -0.269, 0.085),
    ("adidas",         "ADS.DY",  "Global", 1305.65,54.61, 68.51, 85.22, 23.9, 19.1, 15.3,  0.255, 0.244),
    ("Deckers",        "DECK.N",  "Global", 596.49, 42.19, 42.69, 49.89, 14.1, 14.0, 12.0,  0.012, 0.169),
    ("Li Ning",        "2331.HK", "China",    13.12,  1.14,  0.89,  0.92, 11.5, 14.7, 14.2, -0.219, 0.034),
    ("Xtep",           "1368.HK", "China",     3.13,  0.49,  0.42,  0.47,  6.4,  7.5,  6.6, -0.143, 0.119),
]
ANTA = ("Anta Sports", "2020.HK", "Subject", 69.87, 4.86, 5.70, 5.80, 14.4, 12.3, 12.0, 0.173, 0.018)

# ---------------------------------------------------------------- style constants
NAVY = "1F3964"; NAVY2 = "2E5A88"; LIGHT = "EEF2F8"; GOLD = "FFF2CC"; GREEN_T = "E2EFDA"
INPUT_FILL = "D9E2F3"; INPUT_FONT_C = "1F4E78"
GREY_FONT = "808080"; WHITE = "FFFFFF"; BLACK = "000000"

thin = Side(style="thin", color="B4C6E7")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
BORDER_B = Border(left=thin, right=thin, top=thin, bottom=Side(style="medium", color=NAVY))

F_TITLE = Font(name="Calibri", size=16, bold=True, color=WHITE)
F_SUB = Font(name="Calibri", size=10, italic=True, color="D9E2F3")
F_SEC = Font(name="Calibri", size=12, bold=True, color=WHITE)
F_HDR = Font(name="Calibri", size=10, bold=True, color=WHITE)
F_BODY = Font(name="Calibri", size=11, color=BLACK)
F_BODY_B = Font(name="Calibri", size=11, bold=True, color=BLACK)
F_INPUT = Font(name="Calibri", size=11, bold=True, color=INPUT_FONT_C)
F_NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
F_SMALL = Font(name="Calibri", size=9, color="404040")
F_CONCL = Font(name="Calibri", size=11, bold=True, color=NAVY)

FILL_NAVY = PatternFill("solid", fgColor=NAVY)
FILL_NAVY2 = PatternFill("solid", fgColor=NAVY2)
FILL_LIGHT = PatternFill("solid", fgColor=LIGHT)
FILL_GOLD = PatternFill("solid", fgColor=GOLD)
FILL_GREEN = PatternFill("solid", fgColor=GREEN_T)
FILL_INPUT = PatternFill("solid", fgColor=INPUT_FILL)
FILL_WHITE = PatternFill("solid", fgColor=WHITE)

AL_C = Alignment(horizontal="center", vertical="center", wrap_text=True)
AL_L = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_R = Alignment(horizontal="right", vertical="center")

FMT_PRICE = '#,##0.00'
FMT_2 = '0.00'
FMT_PE = '0.0"x"'
FMT_PCT = '0.0%'
FMT_PCT0 = '0%'
FMT_PEG = '0.00'
FMT_INT = '0'

def style_range(ws, row, c1, c2, font=None, fill=None, alignment=None, border=BORDER, fmt=None):
    for c in range(c1, c2 + 1):
        cell = ws.cell(row=row, column=c)
        if font: cell.font = font
        if fill: cell.fill = fill
        if alignment: cell.alignment = alignment
        if border: cell.border = border
        if fmt: cell.number_format = fmt

def title_block(ws, title, subtitle, ncols):
    last = get_column_letter(ncols)
    ws.merge_cells(f"A1:{last}1")
    c = ws["A1"]; c.value = title; c.font = F_TITLE; c.fill = FILL_NAVY; c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 28
    ws.merge_cells(f"A2:{last}2")
    c = ws["A2"]; c.value = subtitle; c.font = F_SUB; c.fill = FILL_NAVY; c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[2].height = 30

def section_bar(ws, row, text, ncols):
    last = get_column_letter(ncols)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row=row, column=1); c.value = text; c.font = F_SEC; c.fill = FILL_NAVY2
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = 22
    style_range(ws, row, 1, ncols, fill=FILL_NAVY2, border=None)

wb = Workbook()

# ================================================================ Inputs_Data
ws_in = wb.active
ws_in.title = "Inputs_Data"
ws_in.sheet_properties.pageSetUpPr.fitToPage = True
for col, w in zip("ABCDEFGHIJKLMNO", [20,11,11,13,11,11,11,11,11,11,14,14,13,13,13]):
    ws_in.column_dimensions[col].width = w
title_block(ws_in,
    "Anta Sports (2020.HK) — Relative Valuation  |  Inputs & Source Data",
    "Source: Guosen Securities, Amer Sports 3Q26 review — comps table at 18 Nov 2026 close (cross-market prices converted to RMB by source). "
    "Anta / Li Ning / Xtep EPS = Bloomberg consensus; Amer = adjusted EPS.  Blue cells = hardcoded inputs — change these and the whole workbook updates.",
    15)
ws_in.merge_cells("A3:O3")
ws_in["A3"] = "LEGEND:   ■ Blue = input (hardcoded)      ■ All other sheets = live formulas      ■ Gold = subject company (Anta)      PE = Price / EPS"
ws_in["A3"].font = F_SMALL; ws_in["A3"].alignment = AL_L
ws_in.row_dimensions[3].height = 16

headers_in = ["Company","Ticker","Group","Price\n(RMB-conv.)","EPS\n2025A","EPS\n2026E","EPS\n2027E",
              "P/E\n2025A","P/E\n2026E","P/E\n2027E","EPS growth\n2026E","EPS growth\n2027E",
              "Check P/E 25A\n=Price/EPS","Check P/E 26E","Check P/E 27E"]
HR = 4
for j, h in enumerate(headers_in, start=1):
    c = ws_in.cell(row=HR, column=j, value=h)
    c.font = F_HDR; c.fill = FILL_NAVY; c.alignment = AL_C; c.border = BORDER
ws_in.row_dimensions[HR].height = 34

all_rows = PEERS + [ANTA]
for i, r in enumerate(all_rows):
    row = 5 + i
    is_anta = (i == len(all_rows) - 1)
    vals = [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11]]
    for j, v in enumerate(vals, start=1):
        c = ws_in.cell(row=row, column=j, value=v)
        c.border = BORDER
        if is_anta:
            c.fill = FILL_GOLD; c.font = F_BODY_B; c.alignment = AL_L if j <= 3 else AL_C
        else:
            c.font = F_BODY; c.alignment = AL_L if j <= 3 else AL_C
            if i % 2 == 1: c.fill = FILL_LIGHT
        # input tint on numeric hardcodes (not for Anta row, gold wins)
        if not is_anta and j >= 4:
            c.fill = FILL_INPUT; c.font = F_INPUT
    ws_in.cell(row=row, column=4).number_format = FMT_PRICE
    for col in (5,6,7): ws_in.cell(row=row, column=col).number_format = FMT_2
    for col in (8,9,10): ws_in.cell(row=row, column=col).number_format = FMT_PE
    for col in (11,12): ws_in.cell(row=row, column=col).number_format = FMT_PCT
    # audit check columns: Price / EPS  (should tie to source P/E subject to rounding)
    for k, ecol in enumerate((5,6,7)):
        cc = ws_in.cell(row=row, column=13+k)
        cc.value = f"=IF({get_column_letter(ecol)}{row}=0,\"n.m.\",{get_column_letter(4)}{row}/{get_column_letter(ecol)}{row})"
        cc.number_format = FMT_PE; cc.font = F_SMALL; cc.alignment = AL_C; cc.border = BORDER
        cc.fill = FILL_GOLD if is_anta else (FILL_LIGHT if i % 2 == 1 else FILL_WHITE)

# peer-group subtotal note rows are referenced by named row positions below:
# peers rows 5-10 (Amer5 Nike6 adidas7 Deckers8 LiNing9 Xtep10), Anta row 11.
notes = [
    "Notes & methodology",
    "1. Peer selection — Global brands: Amer Sports (outdoor premium, Anta associate), Nike, adidas, Deckers (Hoka/UGG). China brands: Li Ning, Xtep (same HK listing / domestic demand exposure).",
    "2. Primary metric: forward P/E (2025A/2026E/2027E). Secondary: PEG = P/E ÷ EPS growth (%); shown as n.m. when EPS growth ≤ 0.",
    "3. Check columns (M–O) recompute P/E = Price ÷ EPS from source inputs; small differences vs. source P/E reflect rounding in the source table.",
    "4. Cross-market prices were converted to RMB by the source; only the P/E multiples are used for relative comparison, so FX conversion does not affect the conclusion.",
    "5. Xtep (2026E EPS −14.3%, P/E 7.5×) is shown in the full peer set but also excluded in an 'ex-Xtep' sensitivity, as its distressed multiple depresses the peer median.",
    "Disclaimer: compiled from public sources for valuation illustration only — not investment advice or a solicitation. Consensus EPS are subject to revision.",
]
r0 = 13
ws_in.merge_cells(f"A{r0}:O{r0}")
c = ws_in.cell(row=r0, column=1, value=notes[0]); c.font = F_SEC; c.fill = FILL_NAVY2; c.alignment = AL_L
style_range(ws_in, r0, 1, 15, fill=FILL_NAVY2, border=None)
for k, n in enumerate(notes[1:], start=1):
    rr = r0 + k
    ws_in.merge_cells(f"A{rr}:O{rr}")
    c = ws_in.cell(row=rr, column=1, value=n); c.font = F_NOTE; c.alignment = AL_L
    ws_in.row_dimensions[rr].height = 26
ws_in.freeze_panes = "A5"
ws_in.sheet_properties.pageSetUpPr.fitToPage = True
ws_in.page_setup.orientation = "landscape"; ws_in.page_setup.paperSize = ws_in.PAPERSIZE_A3
ws_in.page_setup.fitToWidth = 1; ws_in.page_setup.fitToHeight = 1
ws_in.print_title_rows = "1:4"
ws_in.oddFooter.center.text = "Anta Sports (2020.HK) — Relative Valuation  •  Inputs & Source Data  •  Page &P of &N"
ws_in.oddFooter.center.size = 9

IN = "Inputs_Data"  # sheet name (no spaces -> simple refs)

# ================================================================ Valuation
ws = wb.create_sheet("Valuation", 0)
ws.sheet_properties.pageSetUpPr.fitToPage = True
widths = {"A":30,"B":13,"C":11,"D":11,"E":11,"F":11,"G":11,"H":11,"I":13,"J":13,"K":13,"L":13}
for col, w in widths.items(): ws.column_dimensions[col].width = w
title_block(ws,
    "Anta Sports (2020.HK) — Relative Valuation vs. Peers",
    "Standard comparable-company valuation  •  Report date: 26 Dec 2026  •  Market data: 18 Nov 2026 close (Guosen Securities)  •  All figures below are live Excel formulas linked to Inputs_Data.",
    12)
ws.merge_cells("A3:L3")
ws["A3"] = "HOW TO USE:  Change any blue input on Inputs_Data and this sheet recalculates automatically.   ■ Gold row = Anta (subject)   ■ Gold scenario row = base case"
ws["A3"].font = F_SMALL; ws["A3"].alignment = AL_L
ws.row_dimensions[3].height = 16

# ---- Section 1: comps table (rows 5 header, 6-11 peers, 12 Anta)
section_bar(ws, 4, "1)  Comparable companies — trading multiples", 12)
hdr1 = ["Company","Price\n(RMB-conv.)","EPS\n2025A","EPS\n2026E","EPS\n2027E","P/E\n2025A","P/E\n2026E","P/E\n2027E",
        "EPS growth\n2026E","EPS growth\n2027E","PEG\n2026E","PEG\n2027E"]
for j, h in enumerate(hdr1, start=1):
    c = ws.cell(row=5, column=j, value=h); c.font = F_HDR; c.fill = FILL_NAVY; c.alignment = AL_C; c.border = BORDER
ws.row_dimensions[5].height = 34

# Inputs_Data rows: peers 5-10, Anta 11 ; Valuation rows: peers 6-11, Anta 12
order = [(5,6),(6,7),(7,8),(8,9),(9,10),(10,11)]  # (input_row, val_row)
for in_row, v_row in order + [(11,12)]:
    is_anta = (v_row == 12)
    # A company+ticker, B price, C-E EPS, F-H PE, I-J growth : direct links
    ws.cell(row=v_row, column=1).value = f"='{IN}'!A{in_row}&\" (\"&'{IN}'!B{in_row}&\")\""
    for vcol, icol in [(2,4),(3,5),(4,6),(5,7),(6,8),(7,9),(8,10),(9,11),(10,12)]:
        ws.cell(row=v_row, column=vcol).value = f"='{IN}'!{get_column_letter(icol)}{in_row}"
    # PEG = PE / (growth in %) ; n.m. if growth <= 0
    ws.cell(row=v_row, column=11).value = f"=IF(I{v_row}<=0,\"n.m.\",G{v_row}/(I{v_row}*100))"
    ws.cell(row=v_row, column=12).value = f"=IF(J{v_row}<=0,\"n.m.\",H{v_row}/(J{v_row}*100))"
    for j in range(1, 13):
        c = ws.cell(row=v_row, column=j)
        c.border = BORDER; c.alignment = AL_L if j == 1 else AL_C
        if is_anta:
            c.fill = FILL_GOLD; c.font = F_BODY_B
        else:
            c.font = F_BODY
            if v_row % 2 == 1: c.fill = FILL_LIGHT
    ws.cell(row=v_row, column=2).number_format = FMT_PRICE
    for col in (3,4,5): ws.cell(row=v_row, column=col).number_format = FMT_2
    for col in (6,7,8): ws.cell(row=v_row, column=col).number_format = FMT_PE
    for col in (9,10): ws.cell(row=v_row, column=col).number_format = FMT_PCT
    for col in (11,12): ws.cell(row=v_row, column=col).number_format = FMT_PEG

ws.merge_cells("A13:L13")
ws["A13"] = "Reading: Anta 2026E P/E 12.3× with EPS +17.3% growth. Li Ning / Xtep PEG = n.m. (2026E EPS negative). Gold = Anta."
ws["A13"].font = F_NOTE; ws["A13"].alignment = AL_L

# ---- Section 2: peer P/E statistics (header row15, data 16-19)
section_bar(ws, 14, "2)  Peer P/E statistics & Anta's relative discount / (premium)", 12)
hdr2 = ["Peer group","n","2026E P/E — Min","2026E — Median","2026E — Mean","2026E — Max",
        "2027E P/E — Min","2027E — Median","2027E — Mean","2027E — Max","Anta P/E\n2026E","Anta discount\nto 2026E median"]
for j, h in enumerate(hdr2, start=1):
    c = ws.cell(row=15, column=j, value=h); c.font = F_HDR; c.fill = FILL_NAVY; c.alignment = AL_C; c.border = BORDER
ws.row_dimensions[15].height = 36

# peer rows on this sheet: Global = 6:9 (Amer..Deckers), China = 10:11, All = 6:11, ex-Xtep = 6:10
groups = [
    ("All peers (6)",        "6:11"),
    ("Global brands (4)",    "6:9"),
    ("China brands (2)",     "10:11"),
    ("Ex-Xtep (5)",          "6:10"),
]
for k, (label, rng) in enumerate(groups):
    r = 16 + k
    a, b = rng.split(":")
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=2).value = f"=COUNT(G{a}:G{b})"
    ws.cell(row=r, column=3).value = f"=MIN(G{a}:G{b})"
    ws.cell(row=r, column=4).value = f"=MEDIAN(G{a}:G{b})"
    ws.cell(row=r, column=5).value = f"=AVERAGE(G{a}:G{b})"
    ws.cell(row=r, column=6).value = f"=MAX(G{a}:G{b})"
    ws.cell(row=r, column=7).value = f"=MIN(H{a}:H{b})"
    ws.cell(row=r, column=8).value = f"=MEDIAN(H{a}:H{b})"
    ws.cell(row=r, column=9).value = f"=AVERAGE(H{a}:H{b})"
    ws.cell(row=r, column=10).value = f"=MAX(H{a}:H{b})"
    ws.cell(row=r, column=11).value = "=$G$12"
    ws.cell(row=r, column=12).value = f"=1-K{r}/D{r}"
    for j in range(1, 13):
        c = ws.cell(row=r, column=j)
        c.border = BORDER; c.alignment = AL_L if j == 1 else AL_C
        c.font = F_BODY_B if j in (4, 12) else F_BODY
        if r % 2 == 0: c.fill = FILL_LIGHT
    ws.cell(row=r, column=2).number_format = FMT_INT
    for col in (3,4,5,6,7,8,9,10,11): ws.cell(row=r, column=col).number_format = FMT_PE
    ws.cell(row=r, column=12).number_format = '+0%;-0%'

ws.merge_cells("A20:L20")
ws["A20"] = "Discount = 1 − Anta P/E ÷ peer median. Positive = Anta trades at a discount. China-peer 'discount' is negative (Anta at a premium) because Li Ning/Xtep EPS are falling."
ws["A20"].font = F_NOTE; ws["A20"].alignment = AL_L; ws.row_dimensions[20].height = 28

# ---- Section 3: implied valuation (header 22, scenarios 23-28)
section_bar(ws, 21, "3)  Implied valuation — peer multiple × Anta EPS", 12)
ws.merge_cells("A22:B22")
hdr3 = {"A":"Scenario","C":"Applied\nP/E","D":"Anta EPS\napplied","E":"Implied\nprice","F":"Upside vs.\ncurrent price","G":"Basis / comment"}
for col_letter, h in hdr3.items():
    c = ws[f"{col_letter}22"]; c.value = h; c.font = F_HDR; c.fill = FILL_NAVY; c.alignment = AL_C; c.border = BORDER
ws.merge_cells("G22:L22")
for col in ("B","H","I","J","K","L"):
    c = ws[f"{col}22"]; c.fill = FILL_NAVY; c.border = BORDER
ws.row_dimensions[22].height = 34

# (label, PE formula, EPS col on this sheet, comment, highlight?)
# EPS26 = D12, EPS27 = E12 ; stats: All median26=D16 mean26=E16 median27=H16, exXtep median26=D19, Global median26=D17
scenarios = [
    ("Conservative — peer 2027E median", "=H16", "E", "Peer 2027E median P/E × Anta 2027E EPS", False),
    ("Base case — peer 2026E median",    "=D16", "D", "Peer 2026E median P/E × Anta 2026E EPS  ←  anchor case", True),
    ("Base case — peer 2026E mean",      "=E16", "D", "Peer 2026E mean P/E × Anta 2026E EPS", False),
    ("Optimistic — ex-Xtep 2026E median","=D19", "D", "Excludes Xtep's distressed 7.5×; 2026E median P/E × 2026E EPS", False),
    ("Optimistic — global-brand median", "=D17", "D", "Global brands only (Amer/Nike/adidas/Deckers) 2026E median × 2026E EPS", False),
]
for k, (label, pe_f, eps_col, comment, hl) in enumerate(scenarios):
    r = 23 + k
    ws.merge_cells(f"A{r}:B{r}")
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=3).value = pe_f
    ws.cell(row=r, column=4).value = f"={eps_col}12"
    ws.cell(row=r, column=5).value = f"=C{r}*D{r}"
    ws.cell(row=r, column=6).value = f"=E{r}/$B$12-1"
    ws.merge_cells(f"G{r}:L{r}")
    ws.cell(row=r, column=7, value=comment)
    for j in range(1, 13):
        c = ws.cell(row=r, column=j)
        c.border = BORDER; c.alignment = AL_L if j in (1,7) else AL_C
        if hl:
            c.fill = FILL_GOLD; c.font = F_BODY_B
        else:
            c.font = F_BODY
            if r % 2 == 1: c.fill = FILL_LIGHT
    ws.cell(row=r, column=3).number_format = FMT_PE
    ws.cell(row=r, column=4).number_format = FMT_2
    ws.cell(row=r, column=5).number_format = FMT_PRICE
    ws.cell(row=r, column=6).number_format = '+0%;-0%'

# current price row 28
r = 28
ws.merge_cells(f"A{r}:B{r}"); ws.cell(row=r, column=1, value="Current market price")
ws.cell(row=r, column=3).value = "=G12"
ws.cell(row=r, column=4).value = "=D12"
ws.cell(row=r, column=5).value = "=B12"
ws.cell(row=r, column=6).value = 0
ws.merge_cells(f"G{r}:L{r}"); ws.cell(row=r, column=7, value="Anta 2026E P/E × 2026E EPS = market price (source basis)")
for j in range(1, 13):
    c = ws.cell(row=r, column=j)
    c.border = BORDER; c.alignment = AL_L if j in (1,7) else AL_C
    c.fill = FILL_GREEN; c.font = F_BODY_B
ws.cell(row=r, column=3).number_format = FMT_PE
ws.cell(row=r, column=4).number_format = FMT_2
ws.cell(row=r, column=5).number_format = FMT_PRICE
ws.cell(row=r, column=6).number_format = FMT_PCT0

# ---- Section 4: conclusion (live text)
section_bar(ws, 30, "4)  Conclusion (auto-updates from the tables above)", 12)
ws.merge_cells("A31:L31")
ws["A31"] = ('="Reasonable implied range:  "&TEXT(E23,"0.0")&" – "&TEXT(E24,"0.0")&"  (+"&TEXT(E23/$B$12-1,"0%")&" to +&'
             'TEXT(E24/$B$12-1,"0%")&")  vs. current price "&TEXT($B$12,"0.00")&"  •  Base case (peer 2026E median "&TEXT(C24,"0.0")&"×): "&TEXT(E24,"0.0")&"."')
ws["A31"].font = F_CONCL; ws["A31"].alignment = AL_C; ws["A31"].fill = PatternFill("solid", fgColor="DDEBF7"); ws["A31"].border = BORDER
style_range(ws, 31, 1, 12, fill=PatternFill("solid", fgColor="DDEBF7"), border=BORDER)
ws.row_dimensions[31].height = 24

concl = [
    "•  Anta trades at 12.3× 2026E earnings — a 27% discount to the peer median (16.9×) — despite +17.3% EPS growth; its 2026E PEG (≈0.71×) matches Amer Sports and adidas, the cheapest growth cohort.",
    "•  The discount persists vs. every peer cut except China brands, whose multiples are flattered by falling EPS. Ex-Xtep, the discount widens to ~36%.",
    "•  Key swing factor: the market prices in near-zero 2027E EPS growth (+1.8%). If Nike's 2027 contraction lifts industry discounting and Anta's core brands re-accelerate, both EPS and the multiple can re-rate toward 15–19×.",
    "•  Downside cushion: low absolute multiple (12–14×) plus a strong net-cash balance sheet (≈RMB 32bn) and free cash flow — even with no re-rating, downside from here is limited.  Risks: price-war persistence, FILA inventory, slower Descente/Kolon growth, 2027E downgrades.",
]
for k, t in enumerate(concl):
    rr = 32 + k
    ws.merge_cells(f"A{rr}:L{rr}")
    c = ws.cell(row=rr, column=1, value=t); c.font = F_SMALL; c.alignment = AL_L
    ws.row_dimensions[rr].height = 30

ws.merge_cells("A36:L36")
ws["A36"] = "Sources: Guosen Securities (18 Nov 2026 comps table); Bloomberg consensus EPS for Anta/Li Ning/Xtep; CICC 2027 outlook & ICBC International (Dec 2026) for context. Prices on source's RMB-converted basis — multiples are FX-neutral. Not investment advice."
ws["A36"].font = F_NOTE; ws["A36"].alignment = AL_L; ws.row_dimensions[36].height = 28

# ---- Chart: 2026E P/E by company (anchored below text)
chart = BarChart()
chart.type = "col"; chart.style = 10
chart.title = "2026E P/E by company (×)"
chart.y_axis.title = "P/E (×)"; chart.x_axis.title = None
chart.height = 7.2; chart.width = 15.5
chart.legend = None
chart.shape = 4
data = Reference(ws, min_col=7, min_row=5, max_row=12)   # includes header for title
cats = Reference(ws, min_col=1, min_row=6, max_row=12)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
chart.y_axis.numFmt = '0"x"'
chart.dataLabels = None
# colour Anta bar gold, peers navy (best effort via data points)
try:
    from openpyxl.chart.shapes import GraphicalProperties
    from openpyxl.drawing.fill import PatternFillProperties, ColorChoice
    ser = chart.series[0]
    pts = []
    for idx in range(7):
        pt = DataPoint(idx=idx)
        color = "FFC000" if idx == 6 else NAVY  # gold = Anta (last), navy = peers
        pt.graphicalProperties = GraphicalProperties(solidFill=color)
        pts.append(pt)
    ser.data_points = pts
except Exception as e:
    print("chart colour skipped:", e)
ws.add_chart(chart, "A38")
ws.merge_cells("A37:L37")
ws["A37"] = "Chart — 2026E P/E (live from Section 1; gold bar = Anta)"
ws["A37"].font = F_BODY_B; ws["A37"].alignment = AL_L

ws.freeze_panes = "A6"
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_setup.orientation = "landscape"; ws.page_setup.paperSize = ws.PAPERSIZE_A3
ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.print_title_rows = "1:5"
ws.print_area = "A1:L58"
ws.oddFooter.center.text = "Anta Sports (2020.HK) — Relative Valuation  •  Page &P of &N"
ws.oddFooter.center.size = 9
ws.sheet_properties.pageSetUpPr.fitToPage = True

# ================================================================ Sensitivity
wss = wb.create_sheet("Sensitivity", 1)
wss.sheet_properties.pageSetUpPr.fitToPage = True
for col, w in zip("ABCDEF", [16,16,16,16,16,16]):
    wss.column_dimensions[col].width = w
title_block(wss,
    "Sensitivity — Implied Price & Upside (Anta 2026E EPS × P/E)",
    "Live matrix: rows = applied P/E (×), columns = Anta 2026E EPS scenarios (−10% / −5% / base / +5% / +10% vs. consensus on Inputs_Data).  Gold cell = base case (peer median multiple).",
    6)

# PE row values: fixed grid + live peer-median row inserted (formula in A9)
PE_GRID = [10, 12, 14, 15, 16, None, 18, 20, 22]  # None -> peer median formula (=Valuation!D16)
PE_ROWS = {}
sec = 3
wss.merge_cells("A3:F3")
c = wss["A3"]; c.value = "A)  Implied price (price = P/E × EPS)"; c.font = F_SEC; c.fill = FILL_NAVY2; c.alignment = AL_L
style_range(wss, 3, 1, 6, fill=FILL_NAVY2, border=None)
wss.row_dimensions[3].height = 22
# header row 4: EPS scenario labels row + values row 5? Compact: row4 labels, row5 EPS values, body from row6.
labels = ["Applied P/E ↓  \\  EPS →", "−10%", "−5%", "Base", "+5%", "+10%"]
mults = [0.90, 0.95, 1.00, 1.05, 1.10]
for j, lab in enumerate(labels, start=1):
    c = wss.cell(row=4, column=j, value=lab); c.font = F_HDR; c.fill = FILL_NAVY; c.alignment = AL_C; c.border = BORDER
for j, m in enumerate(mults, start=2):
    c = wss.cell(row=5, column=j)
    c.value = f"='{IN}'!$F$11*{m}"
    c.number_format = FMT_2; c.alignment = AL_C; c.border = BORDER
    if j == 4:  # base column
        c.fill = FILL_GOLD; c.font = F_BODY_B
    else:
        c.fill = FILL_INPUT; c.font = F_INPUT
wss.cell(row=5, column=1, value="Anta 2026E EPS →").font = F_BODY_B
wss.cell(row=5, column=1).alignment = AL_C; wss.cell(row=5, column=1).border = BORDER; wss.cell(row=5, column=1).fill = FILL_NAVY
wss.cell(row=5, column=1).font = F_HDR

body_start = 6
for k, pe in enumerate(PE_GRID):
    r = body_start + k
    is_median_row = pe is None
    c = wss.cell(row=r, column=1)
    if is_median_row:
        c.value = "=Valuation!D16"
        PE_ROWS["median"] = r
    else:
        c.value = pe
        if pe == 16.9: PE_ROWS["median"] = r
    c.number_format = FMT_PE; c.alignment = AL_C; c.border = BORDER
    c.font = F_BODY_B if is_median_row else F_INPUT
    if not is_median_row: c.fill = FILL_INPUT
    for j in range(2, 7):
        colL = get_column_letter(j)
        cell = wss.cell(row=r, column=j)
        cell.value = f"=$A{r}*{colL}$5"
        cell.number_format = FMT_PRICE; cell.alignment = AL_C; cell.border = BORDER; cell.font = F_BODY
        if is_median_row or j == 4 and False:
            pass
    if is_median_row:
        for j in range(1, 7):
            cc = wss.cell(row=r, column=j); cc.fill = FILL_GOLD; cc.font = F_BODY_B

body_end = body_start + len(PE_GRID) - 1
# highlight base-case intersection (median row x base EPS col D) with thick border
br = PE_ROWS["median"]
cell = wss.cell(row=br, column=4)
cell.border = Border(left=Side("medium", color=NAVY), right=Side("medium", color=NAVY),
                     top=Side("medium", color=NAVY), bottom=Side("medium", color=NAVY))
wss.merge_cells(f"A{body_end+2}:F{body_end+2}")
wss.cell(row=body_end+2, column=1,
         value="Base case = peer-median P/E row (live = Valuation!D16) × base EPS column (live = Inputs_Data EPS 2026E). "
               "It should tie to the base-case implied price on the Valuation sheet (§3).").font = F_NOTE

# B) Upside matrix
sec2 = body_end + 4
wss.merge_cells(f"A{sec2}:F{sec2}")
c = wss.cell(row=sec2, column=1, value="B)  Implied upside vs. current price (same grid)"); c.font = F_SEC; c.fill = FILL_NAVY2; c.alignment = AL_L
style_range(wss, sec2, 1, 6, fill=FILL_NAVY2, border=None)
wss.row_dimensions[sec2].height = 22
hdr_r = sec2 + 1
for j, lab in enumerate(labels, start=1):
    c = wss.cell(row=hdr_r, column=j, value=lab); c.font = F_HDR; c.fill = FILL_NAVY; c.alignment = AL_C; c.border = BORDER
for j in range(2, 7):
    colL = get_column_letter(j)
    c = wss.cell(row=hdr_r+1, column=j)
    c.value = f"={colL}5"
    c.number_format = FMT_2; c.alignment = AL_C; c.border = BORDER
    c.fill = FILL_GOLD if j == 4 else FILL_LIGHT
    if j == 4: c.font = F_BODY_B
wss.cell(row=hdr_r+1, column=1, value="Anta 2026E EPS →").font = F_HDR
wss.cell(row=hdr_r+1, column=1).alignment = AL_C; wss.cell(row=hdr_r+1, column=1).border = BORDER; wss.cell(row=hdr_r+1, column=1).fill = FILL_NAVY
for k in range(len(PE_GRID)):
    r_src = body_start + k
    r = hdr_r + 2 + k
    c = wss.cell(row=r, column=1); c.value = f"=A{r_src}"; c.number_format = FMT_PE; c.alignment = AL_C; c.border = BORDER
    if r_src == br:
        c.fill = FILL_GOLD; c.font = F_BODY_B
    for j in range(2, 7):
        colL = get_column_letter(j)
        cell = wss.cell(row=r, column=j)
        cell.value = f"={colL}{r_src}/'{IN}'!$D$11-1"
        cell.number_format = '+0.0%;-0.0%'; cell.alignment = AL_C; cell.border = BORDER; cell.font = F_BODY
        if r_src == br:
            cell.fill = FILL_GOLD; cell.font = F_BODY_B
cell = wss.cell(row=hdr_r+2+(br-body_start), column=4)
cell.border = Border(left=Side("medium", color=NAVY), right=Side("medium", color=NAVY),
                     top=Side("medium", color=NAVY), bottom=Side("medium", color=NAVY))

note_r = hdr_r + 2 + len(PE_GRID) + 1
wss.merge_cells(f"A{note_r}:F{note_r}")
wss.cell(row=note_r, column=1,
         value="How to read: even at a 14× re-rating with EPS −10% below consensus, implied value stays above the current price; "
               "the base-case EPS has to fall sharply AND the multiple stay at ~12× for the discount to be justified.").font = F_NOTE
wss.row_dimensions[note_r].height = 30
wss.cell(row=note_r, column=1).alignment = AL_L

wss.freeze_panes = "B6"
wss.sheet_properties.pageSetUpPr.fitToPage = True
wss.page_setup.orientation = "portrait"; wss.page_setup.paperSize = wss.PAPERSIZE_A4
wss.page_setup.fitToWidth = 1; wss.page_setup.fitToHeight = 1
wss.print_title_rows = "1:5"
wss.oddFooter.center.text = "Anta Sports (2020.HK) — Sensitivity  •  Page &P of &N"
wss.oddFooter.center.size = 9

# ---------------------------------------------------------------- workbook props & save
wb.properties.creator = "Relative Valuation — Anta Sports (2020.HK)"
wb.properties.title = "Anta Sports (2020.HK) Relative Valuation vs Peers"
wb.properties.description = "Comparable-company (relative) valuation: forward P/E and PEG vs Amer/Nike/adidas/Deckers/Li Ning/Xtep. Source: Guosen Securities comps table, 18 Nov 2026 close."
wb.active = wb["Valuation"]

out = "/home/user/claude-code/Anta_Relative_Valuation.xlsx"
wb.save(out)
print("SAVED:", out)
print("Sheets:", wb.sheetnames)
