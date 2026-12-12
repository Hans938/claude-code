#!/usr/bin/env python3
"""FIN3004 公司金融复习笔记 (中文版) - 框架 + WACC 完整解题."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle, KeepTogether, PageBreak, CondPageBreak)
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

CN, CNB = "WQY", "WQY"
pdfmetrics.registerFont(TTFont("WQY", "assets/wqy0.otf"))
pdfmetrics.registerFont(TTFont("WQYM", "assets/wqy1.otf"))
registerFontFamily("WQY", normal="WQY", bold="WQY", italic="WQY", boldItalic="WQY")

PAGE_W, PAGE_H = A4
LM = RM = 17 * mm
TM, BM = 18 * mm, 16 * mm
FRAME_W = PAGE_W - LM - RM

INK = colors.HexColor("#1a2129")
GREY = colors.HexColor("#5a646e")
RULE = colors.HexColor("#cbd3da")
ACCENT = colors.HexColor("#0b5d6b")
ACCENT_L = colors.HexColor("#e6f0f1")
STEP_BG = colors.HexColor("#f6fafb")
WARN = colors.HexColor("#8a3b12")
WARN_L = colors.HexColor("#fdf2e9")
GREEN = colors.HexColor("#1f5c3a")
GREEN_L = colors.HexColor("#eaf3ee")
P0 = colors.HexColor("#9b2c2c")
P1 = colors.HexColor("#8a5a00")
P2 = colors.HexColor("#3c5a78")


def st(n, **kw):
    b = dict(fontName=CN, fontSize=9.0, leading=14.6, textColor=INK,
             spaceBefore=0, spaceAfter=0, wordWrap="CJK")
    b.update(kw)
    return ParagraphStyle(n, **b)


S = {
    "title":  st("title", fontSize=21, leading=27, textColor=ACCENT, wordWrap=None),
    "sub":    st("sub", fontSize=10, leading=15, textColor=GREY, wordWrap=None),
    "h1":     st("h1", fontSize=12, leading=16, textColor=colors.white, wordWrap=None),
    "h2":     st("h2", fontSize=11, leading=16, textColor=ACCENT),
    "body":   st("body"),
    "small":  st("small", fontSize=8.0, leading=12.2, textColor=GREY),
    "tiny":   st("tiny", fontSize=7.4, leading=11, textColor=GREY),
    "meta":   st("meta", fontSize=7.6, leading=10, textColor=ACCENT, wordWrap=None),
    "qtext":  st("qtext", fontSize=9.0, leading=14.4),
    "ans":    st("ans", fontSize=9.2, leading=14.6, textColor=INK),
    "stept":  st("stept", fontSize=9.2, leading=14, textColor=ACCENT),
    "calc":   st("calc", fontSize=8.3, leading=13.0),
    "snote":  st("snote", fontSize=7.9, leading=12.2, textColor=GREY),
    "th":     st("th", fontSize=8.2, leading=12, textColor=colors.white),
    "td":     st("td", fontSize=8.2, leading=12.6),
    "tda":    st("tda", fontSize=8.2, leading=12.6, alignment=1),
}


def P(t, s="body"):
    return Paragraph(t, S[s])


def band(text):
    t = Table([[Paragraph(text, S["h1"])]], colWidths=[FRAME_W], rowHeights=[21])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def callout(flows, bg, border, width=FRAME_W, pad=7, side=0.6):
    t = Table([[flows]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), side, border),
        ("LEFTPADDING", (0, 0), (-1, -1), pad), ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), pad - 1), ("BOTTOMPADDING", (0, 0), (-1, -1), pad - 1)]))
    return t


def vstack(rows, widths=None):
    t = Table(rows, colWidths=widths or [FRAME_W])
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.3),
        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def step_block(items, width):
    rows = []
    for it in items:
        title, lines = it[0], it[1]
        note = it[2] if len(it) > 2 else None
        rows.append([Paragraph(title, S["stept"])])
        rows.append([Spacer(1, 2)])
        for ln in lines:
            rows.append([Paragraph(ln, S["calc"])])
        if note:
            rows.append([Spacer(1, 2)])
            rows.append([Paragraph(note, S["snote"])])
        rows.append([Spacer(1, 6)])
    rows.pop()
    t = Table([[r[0]] for r in rows], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), STEP_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 2.0, colors.HexColor("#8fbcc4")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 6), ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def formula_box(lines, width=FRAME_W, bg=colors.HexColor("#f2f7f8")):
    rows = [[Paragraph(ln, st("fx", fontName="WQYM", fontSize=8.4, leading=13.6,
                              wordWrap=None))] for ln in lines]
    t = Table(rows, colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#a8c6cb")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5)]))
    return t


def dtable(header, rows, widths, first_center=False):
    data = [[Paragraph(h, S["th"]) for h in header]]
    for r in rows:
        data.append([Paragraph(str(c), S["tda"] if (first_center and i == 0) else S["td"])
                     for i, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f8f9")]),
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8)]))
    return t


def prio(label):
    col = {"P0": P0, "P1": P1, "P2": P2}[label]
    bg = {"P0": "#fbeaea", "P1": "#fdf4e3", "P2": "#eef2f7"}[label]
    return f'<font color="{col}"><b>{label}</b></font>'


class Doc(BaseDocTemplate):
    def __init__(self, path):
        BaseDocTemplate.__init__(
            self, path, pagesize=A4, leftMargin=LM, rightMargin=RM,
            topMargin=TM, bottomMargin=BM,
            title="FIN3004 公司金融复习笔记 - 考试框架与 WACC 完整解题",
            author="FIN3004 复习资料整理",
            subject="公司金融期末复习：topic 优先级、WACC 完整计算")
        fr = Frame(LM, BM, FRAME_W, PAGE_H - TM - BM, id="n",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="m", frames=[fr], onPage=self.deco)])

    def deco(self, cv, doc):
        cv.saveState()
        cv.setStrokeColor(RULE)
        cv.setLineWidth(0.5)
        cv.line(LM, BM - 8, PAGE_W - RM, BM - 8)
        cv.setFont(CN, 7.4)
        cv.setFillColor(GREY)
        cv.drawString(LM, BM - 17, "FIN3004 公司金融 · 期末复习笔记")
        cv.drawRightString(PAGE_W - RM, BM - 17, "第 %d 页" % doc.page)
        cv.restoreState()


story = []
A = story.append

# ============================================================== 封面
A(Spacer(1, 4))
A(P("FIN3004 公司金融", "title"))
A(Spacer(1, 2))
A(P("期末复习笔记 · 考试框架与 WACC 完整解题", "sub"))
A(Spacer(1, 9))

meta = [
    ["资料范围", "Lecture 2–11。未提供 Lecture 1、历年试卷及官方考试权重，因此下列优先级依据"
                 "知识关联度、计算复杂度与课件 Revision Checkpoints 制定，<b>不代表官方分值分布</b>。"],
    ["文档结构", "第一部分：主要 topic、优先级与复习顺序。第二部分：WACC 结构化复习笔记，"
                 "含完整步骤解题、课程例题复算、常见错误与速查题。"],
    ["解题风格", "所有计算题均给出「公式 → 代入 → 中间结果 → 结论」，可直接照抄为答题格式。"],
    ["核对说明", "课程例题（International Paper、发行成本）已独立复算，数字与课件一致。"],
]
t = Table([[Paragraph(a, st("mk", fontSize=8.2, leading=12.4, textColor=ACCENT)),
            Paragraph(b, st("mv", fontSize=8.2, leading=12.4))] for a, b in meta],
          colWidths=[24 * mm, FRAME_W - 24 * mm - 2])
t.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ("LINEBELOW", (0, 0), (-1, -2), 0.35, RULE)]))
A(callout([t], colors.white, RULE, pad=8))
A(Spacer(1, 7))

A(callout([P(
    "<b>如何使用本笔记。</b>先读第一部分确定复习顺序，把 <b>P0</b> 模块的题练到能独立复现；"
    "再用第二部分掌握 WACC 的标准答题流程 —— 它是后续 MM、租赁、并购、配股题目的折现率工具。"
    "每道计算题的黄色方框记录该题陷阱，蓝色框为可直接写进考卷的答案。", "body")],
    ACCENT_L, ACCENT, pad=8))
A(Spacer(1, 10))

# ============================================================== 第一部分
A(band("一、FIN3004 公司金融考试复习框架"))
A(Spacer(1, 5))
A(P("优先级说明：<b>P0</b> 必须能独立完成计算并解释财务含义；<b>P1</b> 掌握核心公式、概念对比"
    "及常见题型；<b>P2</b> 侧重理论、案例与跨章节分析（不代表不会考）。", "small"))
A(Spacer(1, 6))
A(P("1. 主要 Topic 与优先级", "h2"))
A(Spacer(1, 4))

rows = [
    ["估值基础", "NPV、增量现金流与折现率",
     "NPV 决策、现金流与折现率匹配、市场价值口径；是 WACC、租赁和并购计算的基础", prio("P0")],
    ["资本成本", "Cost of Capital &amp; WACC（L2）",
     "CAPM、DDM、Beta、债务及优先股成本、WACC、Pure-play、经营与财务杠杆、Flotation Costs", prio("P0")],
    ["资本结构", "MM Capital Structure（L4）",
     "财务杠杆对 EPS/ROE 的影响、Homemade Leverage、MM 无税及有税命题、Interest Tax Shield、"
     "杠杆企业价值与 WACC", prio("P0")],
    ["债务限制", "Financial Distress &amp; 最优资本结构（L5）",
     "直接／间接破产成本、股东自私策略、Trade-off、Signaling、Agency Cost、Pecking Order、"
     "Z-Score、个人税", prio("P1") + "<br/><font size=7>MM 衔接部分 P0</font>"],
    ["租赁决策", "Leasing（L7）",
     "Operating vs. Capital Lease、Lease vs. Buy、NAL、税后债务折现率、折旧税盾、税率套利、"
     "Break-even Lease Payment", prio("P0")],
    ["并购估值", "Takeovers, Buyouts &amp; Governance（L8）",
     "Synergy、现金／股票收购 NPV、Merger Premium、最高现金报价、最高换股比例、"
     "Coinsurance Effect、代理问题", prio("P0")],
    ["股利政策", "Dividend Policy（L3）",
     "股利日期、除息价格、股利无关论、Homemade Dividends、回购 vs. 现金股利、"
     "股票股利／拆股、Clientele 与 Signaling", prio("P1")],
    ["债务融资", "Debt &amp; Bonds（L6）",
     "债券定价、YTM、债股区别、债券条款、可赎回债券估值与 Refunding、International Bonds",
     prio("P1") + "<br/><font size=7>术语部分 P2</font>"],
    ["股权融资", "IPO &amp; Rights Offer（L9）",
     "承销方式、IPO Underpricing、SEO 股价反应、除权价格、配股权价值、Dilution", prio("P1")],
    ["混合融资", "Warrants &amp; Convertibles（L10）",
     "Warrant 摊薄、Conversion Ratio／Price／Value、Straight Bond Value、Option Value、"
     "Forced Conversion", prio("P1")],
    ["综合专题", "ESG &amp; Corporate Finance（L11）",
     "ESG 对现金流、WACC、估值、资本结构、股利、租赁、并购及融资的影响；"
     "Scenario Analysis、Greenwashing", prio("P2") + "<br/><font size=7>综合题</font>"],
]
A(dtable(["模块", "Topic／对应 Lecture", "核心考点", "优先级"], rows,
         [17 * mm, 38 * mm, FRAME_W - 17 * mm - 38 * mm - 16 * mm, 16 * mm],
         first_center=False))
A(Spacer(1, 9))

A(KeepTogether([
    P("2. 推荐复习顺序", "h2"),
    Spacer(1, 4),
    formula_box(["WACC  →  MM 资本结构  →  Financial Distress  →  Leasing  →  M&amp;A",
                "        →  Dividend Policy  →  Bonds  →  Rights Offer  →  Convertibles  →  ESG"]),
    Spacer(1, 5),
    P("这样安排的原因：", "body"),
]))
for i, txt in enumerate([
        "WACC 是折现率工具，之后用于项目估值和资本结构分析；",
        "MM 解释 WACC 为什么随资本结构变化；",
        "租赁与并购是综合计算题：同时考查增量现金流、税盾、折现率及 NPV；",
        "股利、债券、配股和可转债分别建立融资工具知识；",
        "ESG 最后复习，将其转化为「现金流调整、折现率调整、情景分析」的答题语言。"]):
    A(Paragraph(txt, S["body"], bulletText=f"{i+1}."))
A(Spacer(1, 8))

A(callout([P(
    "<b>复习时间分配建议。</b>若总复习时间有限，先把 P0 的五个模块（估值基础、WACC、MM、"
    "租赁、并购）练到闭卷可复现，这五类题的计算路径高度重合：<b>确定折现率 → 列出增量现金流 → "
    "折现求 NPV → 写财务解释</b>。P1 模块多为公式套用与概念对比，适合集中记忆；"
    "P2 的 ESG 适合考前用 2–3 个案例（如 Tesla、碳税、AI 系统投资）准备答题语言。", "body")],
    GREEN_L, GREEN, pad=8))

# ============================================================== 第二部分
A(PageBreak())
A(band("二、WACC Structured Review Note"))
A(Spacer(1, 5))

A(KeepTogether([
    P("1. Topic Title", "h2"),
    Spacer(1, 3),
    P("<b>加权平均资本成本（Weighted Average Cost of Capital, WACC）</b>", "qtext"),
    Spacer(1, 2),
    P("关联考点：CAPM、Beta、Cost of Debt、Project Risk、Flotation Costs。<br/>"
      "主要来源：Lecture 2，并与 Lecture 4 的 MM 资本结构直接衔接。", "small"),
    Spacer(1, 7),
    P("2. Core Idea", "h2"),
    Spacer(1, 3),
    P("WACC 是企业全部长期资本提供者 —— 普通股股东、债权人及优先股股东 —— 所要求回报率的"
      "加权平均值。它回答的问题是：", "body"),
    Spacer(1, 3),
]))
A(callout([P("<b>企业使用全部资本进行投资，至少需要赚取多高的回报率，才能满足所有资本提供者？</b>",
             "ans")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 6))

A(KeepTogether([
    P("在以下条件下，WACC 可作为项目折现率：", "body"),
    Spacer(1, 3),
]))
for i, txt in enumerate([
        "项目风险与企业现有整体风险相近；",
        "项目融资不会改变企业的目标资本结构；",
        "被折现的是归属于<b>全部资本提供者</b>的企业／项目现金流；",
        "现金流与折现率的币种、期限和税前税后口径一致。"]):
    A(Paragraph(txt, S["body"], bulletText=f"{i+1}."))
A(Spacer(1, 6))

A(KeepTogether([
    P("核心区别：", "body"),
    Spacer(1, 4),
    dtable(["概念", "含义"], [
        ["Cost of Equity (R<sub>S</sub>)", "只补偿普通股股东承担的风险。"],
        ["After-tax Cost of Debt", "债权人要求回报扣除利息税盾后的企业成本。"],
        ["WACC", "全部资本的综合成本。"],
        ["Unlevered Cost of Capital (R<sub>0</sub>)",
         "无杠杆企业的资本成本；在无债务、无优先股时，WACC = R<sub>S</sub> = R<sub>0</sub>。"],
    ], [58 * mm, FRAME_W - 58 * mm]),
    Spacer(1, 8),
]))
A(CondPageBreak(200))

# ---- 3. Key definitions
A(P("3. Key Definitions", "h2"))
A(Spacer(1, 4))
A(dtable(["概念", "考试定义与注意点"], [
    ["Market-value Weights",
     "各资本来源市场价值占企业总资本市场价值的比例；原则上不用账面价值。若题目明确给出"
     "<b>目标资本结构</b>，则采用目标权重。"],
    ["Cost of Equity (R<sub>S</sub>)", "普通股股东要求的回报率；常用 CAPM 或 DDM 估计。"],
    ["Cost of Debt (R<sub>B</sub>)",
     "企业新增或现有债务的<b>到期收益率 YTM</b>，不是历史票息率。"],
    ["Interest Tax Shield",
     "利息通常可在公司税前扣除，因此债务的税后成本为 R<sub>B</sub>(1 − T<sub>C</sub>)。"],
    ["Beta",
     "衡量资产回报对市场组合回报的敏感度，即<b>系统性风险</b>，不等于股票总波动率。"],
    ["Pure-play Approach",
     "当项目风险不同于企业整体时，寻找业务相近的可比公司估计项目 Beta，再处理资本结构差异。"],
    ["Flotation Costs",
     "新发行股票或债券产生的承销、法律等发行成本；通常作为项目<b>增量初始现金流出</b>，"
     "而不是随意上调 WACC。"],
], [42 * mm, FRAME_W - 42 * mm]))
A(Spacer(1, 9))

# ---- 4. Essential formulas
A(PageBreak())
A(P("4. Essential Formulas", "h2"))
A(Spacer(1, 4))
A(P("4.1 WACC 主公式", "stept"))
A(Spacer(1, 3))
A(P("含普通股、债务和优先股时：", "body"))
A(Spacer(1, 3))
A(formula_box(["R_WACC = (S/V)·R_S + (B/V)·R_B(1 − T_C) + (PS/V)·R_PS",
               "其中  V = S + B + PS"]))
A(Spacer(1, 4))
A(P("若没有优先股：", "body"))
A(Spacer(1, 3))
A(formula_box(["R_WACC = (S/(S+B))·R_S + (B/(S+B))·R_B(1 − T_C)"]))
A(Spacer(1, 5))
A(P("<b>变量与单位：</b>S 普通股市场价值；B 债务市场价值；PS 优先股市场价值；V 总资本市场价值"
    "（以上金额须使用同一货币和单位）；R<sub>S</sub> 普通股成本，通常为年利率；R<sub>B</sub> 税前"
    "债务成本，通常为年 YTM；R<sub>PS</sub> 优先股成本；T<sub>C</sub> 边际公司税率，计算时化为小数。"
    "权重必须满足 S/V + B/V + PS/V = 1。", "small"))
A(Spacer(1, 8))

A(P("4.2 各资本成本的估计", "stept"))
A(Spacer(1, 4))
A(P("（1）CAPM 估计普通股成本", "body"))
A(Spacer(1, 3))
A(formula_box(["R_S = R_F + β_S · (R_M − R_F)"]))
A(Spacer(1, 4))
A(P("R<sub>F</sub> 无风险利率；(R<sub>M</sub> − R<sub>F</sub>) 市场风险溢价 Market Risk Premium, "
    "MRP；β<sub>S</sub> 普通股 Beta，无单位；各利率必须使用相同期间，通常为年利率。", "small"))
A(Spacer(1, 3))
A(formula_box(["β_i = Cov(R_i, R_M) / Var(R_M)"]))
A(Spacer(1, 6))

A(P("（2）DDM 估计普通股成本", "body"))
A(Spacer(1, 3))
A(formula_box(["R_S = Div_1 / P_0 + g"]))
A(Spacer(1, 4))
A(P("Div<sub>1</sub> <b>下一期</b>预期股利，不是刚支付的 Div<sub>0</sub>；P<sub>0</sub> 当前股价；"
    "g 预期股利永续增长率，期间须与折现率一致。若题目给的是 Div<sub>0</sub>，则 "
    "Div<sub>1</sub> = Div<sub>0</sub>(1 + g)。", "small"))
A(Spacer(1, 6))

A(P("（3）债务成本　（4）优先股成本", "body"))
A(Spacer(1, 3))
A(formula_box(["税前债务成本 = R_B ≈ 债务的 YTM",
               "税后债务成本 = R_B (1 − T_C)",
               "优先股成本   R_PS = C_PS / PV_PS"]))
A(Spacer(1, 4))
A(P("C<sub>PS</sub> 每期固定优先股股利；PV<sub>PS</sub> 优先股当前价格／价值。"
    "<b>优先股股利通常不享受利息税盾，所以不乘 (1 − T<sub>C</sub>)</b>。", "small"))
A(Spacer(1, 8))

A(P("4.3 WACC 与 NPV", "body"))
A(Spacer(1, 3))
A(formula_box(["NPV = − I_0 + Σ_{t=1..N} FCF_t / (1 + R_WACC)^t"]))
A(Spacer(1, 4))
A(P("I<sub>0</sub> 初始投资；FCF<sub>t</sub> 第 t 期归属于<b>全部资本提供者</b>的项目现金流；"
    "N 项目期限。若 R<sub>WACC</sub> 为年利率，则 t 和现金流也应采用年度口径。", "small"))
A(Spacer(1, 4))
A(callout([P("<b>口径要求：</b>WACC 已反映债务融资及利息税盾，因此计算上述企业自由现金流时，"
              "不要再把利息支付当作项目经营现金流出重复扣除。", "small")], WARN_L, WARN, pad=6))
A(Spacer(1, 8))

A(P("4.4 Beta 与项目风险：课程简化关系", "body"))
A(Spacer(1, 3))
A(P("一般情况下：", "small"))
A(Spacer(1, 2))
A(formula_box(["β_A = (B/(B+S))·β_B + (S/(B+S))·β_S"]))
A(Spacer(1, 4))
A(P("在 Lecture 2 的简化条件下，假设债务 Beta 为零：", "small"))
A(Spacer(1, 2))
A(formula_box(["β_S = β_A · (1 + B/S)"]))
A(Spacer(1, 4))
A(P("β<sub>A</sub> 资产 Beta；β<sub>B</sub> 债务 Beta；β<sub>S</sub> 普通股 Beta。"
    "<b>该简化式不能随意与公司税模型拼接。</b>若题目明确采用 MM 有公司税模型，Lecture 4 使用：",
    "small"))
A(Spacer(1, 2))
A(formula_box(["R_S = R_0 + (B/S)·(1 − T_C)·(R_0 − R_B)"]))
A(Spacer(1, 4))
A(P("应根据题目给定的税收和债务风险假设选用公式。", "small"))
A(Spacer(1, 8))

A(P("4.5 Flotation Costs", "body"))
A(Spacer(1, 3))
A(formula_box(["f_A = (S/V)·f_S + (B/V)·f_B",
               "Gross Amount Raised = I / (1 − f_A)",
               "Adjusted Initial Outlay = I / (1 − f_A)"]))
A(Spacer(1, 4))
A(P("f<sub>S</sub>、f<sub>B</sub> 股票和债券的发行成本率；f<sub>A</sub> 加权平均发行成本率，"
    "均用小数表示；I 项目需要<b>净筹得</b>的资金。<b>发行成本应进入项目初始现金流，"
    "而不是直接加进 WACC。</b>", "small"))
A(Spacer(1, 8))

# ---- 5. Decision rules
A(PageBreak())
A(P("5. Decision Rules", "h2"))
A(Spacer(1, 4))
A(P("5.1 项目投资决策", "stept"))
A(Spacer(1, 3))
A(P("在项目风险及资本结构符合 WACC 使用条件时：", "small"))
A(Spacer(1, 3))
A(dtable(["情况", "决策与解释"], [
    ["NPV &gt; 0", "接受独立项目；项目增加企业价值"],
    ["NPV = 0", "项目仅赚取要求回报率，不创造额外价值"],
    ["NPV &lt; 0", "拒绝项目"],
    ["互斥项目", "在可比条件下选择正 NPV 中较高者，<b>不能只看 IRR 或利润率</b>"],
], [30 * mm, FRAME_W - 30 * mm]))
A(Spacer(1, 4))
A(P("若为常规现金流、独立项目，且 IRR 与 NPV 使用同一折现率：", "small"))
A(Spacer(1, 2))
A(formula_box(["IRR &gt; WACC  ⇒  NPV &gt; 0",
               "IRR = WACC  ⇒  NPV = 0",
               "IRR &lt; WACC  ⇒  NPV &lt; 0"]))
A(Spacer(1, 4))
A(callout([P("对于<b>非常规现金流</b>或<b>互斥项目</b>，NPV 优先于 IRR。", "small")],
          WARN_L, WARN, pad=6))
A(Spacer(1, 7))

A(P("5.2 项目风险决策", "stept"))
A(Spacer(1, 3))
for txt in ["项目风险 ≈ 企业整体风险：可以使用企业 WACC。",
            "项目风险明显不同：不能直接机械使用企业 WACC，应采用<b>项目特定折现率</b>或 "
            "<b>Pure-play Approach</b>。",
            "高风险项目不能为了「更容易通过审批」而使用较低的企业 WACC；低风险项目也不应被"
            "过高的企业 WACC 错杀。"]:
    A(Paragraph(txt, S["body"], bulletText="•"))
A(Spacer(1, 7))

A(P("5.3 资本结构决策", "stept"))
A(Spacer(1, 3))
A(P("在经营资产现金流相同及其他条件成立时，企业价值最大化与 WACC 最小化相联系。但引入财务困境"
    "成本后，不能得出「债务越多越好」：<b>最优资本结构需要权衡利息税盾与财务困境、代理等成本。</b>",
    "body"))
A(Spacer(1, 9))

# ---- 6. Exam solution steps
A(P("6. Exam Solution Steps", "h2"))
A(Spacer(1, 4))
A(P("6.1 标准答题流程", "stept"))
A(Spacer(1, 4))
A(step_block([
    ("Step 1：判断现金流与项目风险",
     ["• 是企业整体项目还是特殊风险项目？",
      "• 是否与企业现有业务风险相同？",
      "• 现金流是企业自由现金流还是股东现金流？"]),
    ("Step 2：列出输入并统一单位",
     ["R_F, MRP, β_S      →  CAPM 输入",
      "R_B                 →  债务 YTM",
      "T_C                 →  边际公司税率",
      "S, B, PS            →  市场价值或目标资本结构",
      "I_0, FCF_t, N       →  项目估值输入"],
     "草稿先把已知量列成一张表，可以避免漏掉税率或搞错权重口径。"),
    ("Step 3：计算普通股成本",
     ["CAPM:  R_S = R_F + β(MRP)   或   DDM:  R_S = Div_1/P_0 + g"],
     "注意 MRP、Div_1 和增长率。"),
    ("Step 4：计算税后债务成本及优先股成本",
     ["税后债务 = R_B(1 − T_C)     优先股 = C_PS/PV_PS（不乘 (1−T_C)）"],
     "只对有利息税盾的债务乘 (1 − T_C)。"),
    ("Step 5：计算资本权重",
     ["S/V、B/V、PS/V，检查三者之和 = 1"], "使用市场价值，或题目给定的目标权重。"),
    ("Step 6：代入 WACC，保留足够小数位",
     ["WACC = (S/V)R_S + (B/V)R_B(1−T_C) + (PS/V)R_PS"],
     "中间步骤尽量不要过早四舍五入。"),
    ("Step 7：折现并作出决策",
     ["NPV = −I_0 + Σ FCF_t/(1+WACC)^t"],
     "最后必须写一句<b>财务解释</b>，而不只是给数字。"),
    ("Step 8：若有发行成本，单独调整初始现金流",
     ["Adjusted I_0 = I / (1 − f_A)"], "不要把 Flotation Costs 随意加入 WACC。"),
], FRAME_W - 16))
A(Spacer(1, 8))

# ---- 6.2 worked example
A(CondPageBreak(240))
A(P("6.2 课程例题：International Paper（完整步骤）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>行业平均 Beta β<sub>S</sub> = 0.82；无风险利率 R<sub>F</sub> = 3%；市场风险溢价 "
    "R<sub>M</sub> − R<sub>F</sub> = 8.4%；债务 YTM R<sub>B</sub> = 8%；边际公司税率 "
    "T<sub>C</sub> = 37%；债务占总价值 B/V = 32%；普通股占 S/V = 68%；无优先股。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：CAPM 计算普通股成本",
     ["R_S = R_F + β_S × MRP",
      "    = 3% + 0.82 × 8.4%",
      "    = 3% + 6.888%",
      "    = 9.888%"]),
    ("Step 2：计算税后债务成本",
     ["R_B(1 − T_C) = 8% × (1 − 0.37) = 8% × 0.63 = 5.04%"]),
    ("Step 3：代入 WACC",
     ["R_WACC = 0.68 × 9.888% + 0.32 × 8% × (1 − 0.37)",
      "       = 6.72384% + 1.6128%",
      "       = 8.33664%  ≈  8.34% per annum"]),
    ("Step 4：财务解释（答题必须有这一句）",
     ["对于风险与 International Paper 整体风险相近、且不改变目标资本结构的项目，"
      "可使用约 8.34% 的年折现率折现相应企业现金流。"],
     "若项目风险明显不同，则不能自动使用 8.34%，应改用项目特定折现率或 Pure-play Approach。"),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>R<sub>WACC</sub> = <b>8.34% p.a.</b>", "ans")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 8))

# ---- 6.3 flotation
A(CondPageBreak(230))
A(P("6.3 延伸计算：加权发行成本", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>所需净资金 $100 million；股票融资占 60%，发行成本率 f<sub>S</sub> = 10%；"
    "债务融资占 40%，发行成本率 f<sub>B</sub> = 5%。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：加权发行成本率",
     ["f_A = 0.60 × 0.10 + 0.40 × 0.05",
      "    = 0.06 + 0.02 = 0.08  = 8%"]),
    ("Step 2：计算实际融资总额",
     ["Amount Raised = I / (1 − f_A)",
      "              = $100m / (1 − 0.08)",
      "              = $100m / 0.92",
      "              = $108.70m"]),
    ("Step 3：发行成本金额",
     ["$108.70m − $100m = $8.70m"]),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>常见错误：</b>计算成 $100 × (1 + 8%) = $108m。正确方法是<b>除以</b> (1 − f<sub>A</sub>)，"
              "因为发行成本从融资总额中扣除后，企业仍需净得到 $100m。", "small")], WARN_L, WARN, pad=6))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>需发行 <b>$108.70m</b>，发行成本约 <b>$8.70m</b>。", "ans")],
          ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

# ---- 7. common mistakes
A(PageBreak())
A(P("7. Common Mistakes", "h2"))
A(Spacer(1, 4))
A(dtable(["常见错误", "正确处理"], [
    ["用账面价值计算权重", "原则上使用市场价值；题目给出目标资本结构时使用目标权重"],
    ["把债务票息率当作 R<sub>B</sub>", "使用当前债务的 YTM／市场要求回报率"],
    ["忘记债务税盾", "WACC 中债务部分使用 R<sub>B</sub>(1 − T<sub>C</sub>)"],
    ["普通股和优先股成本也乘 (1 − T<sub>C</sub>)", "不乘；股利通常不可税前扣除"],
    ["所有项目都使用公司 WACC", "先比较项目与公司整体风险，必要时使用 Pure-play"],
    ["用 R<sub>S</sub> 折现全部企业现金流",
     "R<sub>S</sub> 只适用于相应股东现金流；企业整体现金流通常使用 WACC"],
    ["在 FCFF 中扣利息，再用 WACC 折现", "可能重复计算融资成本；保持现金流与折现率口径一致"],
    ["CAPM 中把整个 R<sub>M</sub> 当风险溢价", "CAPM 使用 (R<sub>M</sub> − R<sub>F</sub>)，"
     "除非题目给的就是 MRP"],
    ["DDM 直接使用 Div<sub>0</sub>", "使用下一期 Div<sub>1</sub> = Div<sub>0</sub>(1 + g)"],
    ["把发行成本加入 WACC", "按课程方法调整初始投资现金流"],
    ["总融资额写成 I(1 + f<sub>A</sub>)", "净融资需求为 I 时，应使用 I/(1 − f<sub>A</sub>)"],
    ["将高总波动率直接等同高 Beta", "Beta 衡量与市场的协动及系统性风险，不是总风险"],
    ["年度 WACC 与半年现金流直接混用", "先统一利率和现金流的期间口径"],
], [58 * mm, FRAME_W - 58 * mm]))
A(Spacer(1, 9))

# ---- 8. quick check
A(P("8. Quick Check", "h2"))
A(Spacer(1, 3))
A(P("先独立作答，再核对要点。", "small"))
A(Spacer(1, 4))
QC = [
    ("无债务、无优先股时，WACC 与普通股成本有什么关系？",
     "WACC = R<sub>S</sub>；若同时采用无杠杆口径，也等于 R<sub>0</sub>。"),
    ("某低风险公用事业项目属于一家高 Beta 综合企业，能否直接使用综合企业 WACC？",
     "不能机械使用。应采用与项目风险相符的折现率，可考虑 Pure-play Approach。"),
    ("债务票息率为 6%，当前 YTM 为 8%，公司税率为 25%，WACC 中应使用什么债务成本？",
     "税后债务成本 = 8% × (1 − 25%) = <b>6%</b>，不是直接使用票息率 6%。"),
    ("项目需要净融资 $100m，平均发行成本率为 10%，需发行多少？",
     "$100m / (1 − 0.10) = <b>$111.11m</b>。"),
    ("互斥项目是否应选择 IRR 最高者？",
     "不一定；应在可比条件下以较高正 NPV 为主要决策依据。"),
]
for i, (q, a) in enumerate(QC, 1):
    A(CondPageBreak(80))
    A(vstack([
        [Paragraph(f"<b>Q{i}.</b> {q}", S["qtext"])],
        [Spacer(1, 3)],
        [callout([Paragraph("<b>答：</b>" + a, S["ans"])], ACCENT_L, ACCENT, pad=6)],
    ]))
    A(Spacer(1, 6))
A(Spacer(1, 6))

# ---- 9. keyword
A(P("9. One-Sentence Exam Keyword", "h2"))
A(Spacer(1, 4))
A(callout([P("“Market-value weights, after-tax debt, and project-specific risk.”", "ans"),
           Spacer(1, 3),
           P("市场价值权重 · 税后债务成本 · 项目特定风险 —— 这三句概括了 WACC 的全部得分点。",
             "small")], GREEN_L, GREEN, pad=8))

Doc("/home/user/claude-code/FIN3004_公司金融复习笔记.pdf").build(story)
print("built")
