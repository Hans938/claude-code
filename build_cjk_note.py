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
            title="FIN3004 公司金融复习笔记 - 考试框架与六大主题完整解题",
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
A(P("期末复习笔记 · 考试框架与六大主题完整解题", "sub"))
A(Spacer(1, 9))

meta = [
    ["资料范围", "Lecture 2–11。未提供 Lecture 1、历年试卷及官方考试权重，因此下列优先级依据"
                 "知识关联度、计算复杂度与课件 Revision Checkpoints 制定，<b>不代表官方分值分布</b>。"],
    ["文档结构", "第一部分：topic 优先级与复习顺序。第二至七部分：WACC、MM 资本结构、Leasing、"
                 "股利政策、财务困境、并购 六章结构化复习笔记，每章均含公式、标准答题流程、"
                 "课程例题逐步复算、常见错误与速查题。第八部分：考前冲刺速查。"],
    ["解题风格", "所有计算题均给出「公式 → 代入 → 中间结果 → 结论」，可直接照抄为答题格式。"],
    ["核对说明", "全部课程例题（International Paper、Dividend Airlines、ClumZee 租赁与税率套利）"
                 "均已独立复算，数字与课件逐项一致。"],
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
A(PageBreak())
A(band("目录 Contents"))
A(Spacer(1, 6))
A(dtable(["部分", "主题", "内容", "对应 Lecture"], [
    ["一", "考试复习框架", "11 个模块的优先级、复习顺序、时间分配建议", "L2–L11"],
    ["二", "WACC 加权平均资本成本", "公式、CAPM/DDM、答题流程、International Paper 例题、发行成本",
     "L2"],
    ["三", "MM 资本结构与命题", "无税/有税命题、Homemade Leverage、Dividend Airlines 例题", "L4"],
    ["四", "Leasing 租赁决策", "NAL、租赁 vs 购买、Breakeven 租金、税率套利", "L7"],
    ["五", "Dividend Policy 股利政策", "股利日期、Homemade Dividends、回购 vs 派现、股票股利", "L3"],
    ["六", "Financial Distress", "困境成本、股东自私策略、Z-Score、四大资本结构理论", "L5"],
    ["七", "M&amp;A 并购", "协同效应、现金/股票收购 NPV、最高报价与换股比例", "L8"],
    ["八", "Final Revision Priorities", "公式速查卡、三类陷阱、答题模板、时间分配、自查清单", "全部"],
], [12 * mm, 40 * mm, FRAME_W - 12 * mm - 40 * mm - 20 * mm, 20 * mm]))
A(Spacer(1, 7))
A(callout([P("<b>覆盖范围：</b>五个 P0 模块（估值基础、WACC、MM、Leasing、并购）中，"
              "WACC / MM / Leasing / 并购 / Financial Distress / 股利政策 六章均已完成，"
              "每章结构统一为「概念 → 公式 → 答题步骤 → 课程例题 → 常见错误 → 速查题」。"
              "第八章为考前冲刺页，可单独打印使用。", "small")], ACCENT_L, ACCENT, pad=7))
A(PageBreak())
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
A(band("二、WACC 加权平均资本成本（L2）完整复习"))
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

# ============================================================== 三、MM 资本结构
A(PageBreak())
A(band("三、MM Capital Structure（L4）完整复习"))
A(Spacer(1, 5))

A(KeepTogether([
    P("1. Topic Title", "h2"),
    Spacer(1, 3),
    P("<b>资本结构与 MM 命题（Capital Structure &amp; MM Propositions）</b>", "qtext"),
    Spacer(1, 2),
    P("关联考点：财务杠杆对 EPS/ROE 的影响、Homemade Leverage、WACC、Interest Tax Shield、"
      "杠杆企业价值。主要来源：Lecture 4，与 WACC 及 L5 财务困境直接衔接。", "small"),
    Spacer(1, 7),
    P("2. Core Idea", "h2"),
    Spacer(1, 3),
    P("企业的价值等于其债务与股权的市场价值之和（V = B + S）。资本结构决策就是选择负债权益比率。"
      "MM 命题要回答的是：<b>改变这个比率，会不会改变企业价值？</b>", "body"),
    Spacer(1, 4),
]))
A(callout([P("无税世界中：<b>切割方式不改变饼的大小</b> —— 资本结构无关。<br/>"
             "有税世界中：<b>利息税盾让饼变大</b> —— 负债越多，企业价值越高（直至引入困境成本）。",
             "ans")], ACCENT_L, ACCENT, pad=8))
A(Spacer(1, 8))

A(P("3. Key Definitions", "h2"))
A(Spacer(1, 4))
A(dtable(["概念", "考试定义与注意点"], [
    ["Leverage（财务杠杆）",
     "用固定成本的债务替代股权融资。放大 EPS/ROE 的波动，但不改变经营风险本身。"],
    ["Homemade Leverage",
     "投资者个人借入或贷出，自行复制或消除企业杠杆。这是 MM I 的核心论证。"],
    ["R<sub>0</sub>（无杠杆资本成本）",
     "企业全股权融资时的资本成本；等于资产required return。在无税时 R<sub>WACC</sub> 恒等于 R<sub>0</sub>。"],
    ["R<sub>S</sub>（杠杆股权成本）",
     "有负债后股东要求的回报；随 B/S 上升，因为股东承担了额外的财务风险。"],
    ["Interest Tax Shield（利息税盾）",
     "利息可税前扣除，节省 T<sub>C</sub> × 利息。永续债务下的现值为 T<sub>C</sub>B。"],
    ["V<sub>U</sub> / V<sub>L</sub>",
     "无杠杆／有杠杆企业价值。无税：V<sub>L</sub> = V<sub>U</sub>；有税：V<sub>L</sub> = V<sub>U</sub> + T<sub>C</sub>B。"],
    ["M&amp;M 的假设",
     "完美资本市场：无税、无交易成本、无破产成本、信息对称、个人与公司借款利率相同。"],
], [42 * mm, FRAME_W - 42 * mm]))
A(Spacer(1, 9))

A(PageBreak())
A(P("4. Essential Formulas", "h2"))
A(Spacer(1, 4))
A(P("4.1 企业价值恒等式（两种口径）", "stept"))
A(Spacer(1, 3))
A(formula_box(["账面/市场恒等式：V = B + S",
               "无杠杆价值：   V_U = EBIT × (1 − T_C) / R_0",
               "有杠杆价值：   V_L = V_U + T_C · B"]))
A(Spacer(1, 6))

A(P("4.2 MM Proposition I", "stept"))
A(Spacer(1, 3))
A(dtable(["", "无税", "有公司税"], [
    ["命题 I", "<b>V<sub>L</sub> = V<sub>U</sub></b>", "<b>V<sub>L</sub> = V<sub>U</sub> + T<sub>C</sub>B</b>"],
    ["含义", "资本结构无关；价值由资产现金流决定",
     "负债增加企业价值，因为利息税盾"],
    ["论证", "Homemade leverage 可复制或消除杠杆", "税盾是真实的现金流入（政府补贴）"],
], [22 * mm, (FRAME_W - 22 * mm) / 2, (FRAME_W - 22 * mm) / 2]))
A(Spacer(1, 6))

A(P("4.3 MM Proposition II", "stept"))
A(Spacer(1, 3))
A(P("无税：", "small"))
A(Spacer(1, 2))
A(formula_box(["R_S = R_0 + (B/S_L) · (R_0 − R_B)"]))
A(Spacer(1, 4))
A(P("有公司税：", "small"))
A(Spacer(1, 2))
A(formula_box(["R_S = R_0 + (B/S_L) · (1 − T_C) · (R_0 − R_B)"]))
A(Spacer(1, 4))
A(P("R<sub>B</sub> 债务成本；R<sub>S</sub> 杠杆股权成本；R<sub>0</sub> 无杠杆资本成本；"
    "B 债务价值；S<sub>L</sub> 杠杆股权价值。<b>注意权重用的是 S<sub>L</sub>（杠杆后的股权价值），"
    "不是原始的 S。</b>", "small"))
A(Spacer(1, 4))
A(callout([P("<b>为什么 R<sub>S</sub> 会随负债上升？</b>股东承担了额外的财务风险，需要更高回报补偿。"
              "但在有税情形下，<b>部分风险上升被税盾抵消</b>，所以斜率为 (1 − T<sub>C</sub>)，比无税时平缓。",
              "small")], WARN_L, WARN, pad=6))
A(Spacer(1, 6))

A(P("4.4 杠杆下的 WACC", "stept"))
A(Spacer(1, 3))
A(formula_box(["R_WACC = (S_L/V_L) · R_S + (B/V_L) · R_B(1 − T_C)"]))
A(Spacer(1, 4))
A(P("<b>关键结论：</b>无税时 R<sub>WACC</sub> 恒等于 R<sub>0</sub>，不随杠杆变化；有税时 "
    "R<sub>WACC</sub> 随 B/V 上升而<b>下降</b>，这正是 V<sub>L</sub> 上升的另一个视角。"
    "验算方法：R<sub>WACC</sub> = EBIT(1 − T<sub>C</sub>)/V<sub>L</sub>。", "small"))
A(Spacer(1, 4))
A(formula_box(["EPS = (EBIT − 利息) / 股数        ROE = 净利润 / 股权价值"]))
A(Spacer(1, 9))

A(PageBreak())
A(P("5. Exam Solution Steps", "h2"))
A(Spacer(1, 4))
A(step_block([
    ("Step 1：判断有没有税",
     ["题目出现 tax rate → 用有税版本（V_L = V_U + T_C B）",
      "题目说 perfect capital markets / no taxes → 用无税版本（V_L = V_U）"],
     "这一步决定后面所有公式，先判断再动笔。"),
    ("Step 2：算无杠杆价值与股价",
     ["V_U = EBIT × (1 − T_C) / R_0        （无税时 V_U = EBIT / R_0）",
      "P_0 = V_U / 原有股数"]),
    ("Step 3：算杠杆后的企业价值与股权价值",
     ["V_L = V_U  （无税）   或   V_L = V_U + T_C·B  （有税）",
      "S_L = V_L − B        ← 极易漏掉这一步"]),
    ("Step 4：回购股数与回购后股价",
     ["回购股数 = B / P_0",
      "剩余股数 = 原股数 − 回购股数",
      "P = S_L / 剩余股数"]),
    ("Step 5：各状态下的 EPS",
     ["利息 = B × R_B",
      "EPS = (EBIT − 利息) / 剩余股数"]),
    ("Step 6：算杠杆股权成本",
     ["R_S = R_0 + (B/S_L)(1 − T_C)(R_0 − R_B)"],
     "权重用 S_L，不要用原始的 S。"),
    ("Step 7：写财务解释",
     ["无税：杠杆只改变 EPS 的分配与波动，不改变企业价值。",
      "有税：杠杆通过税盾提升 V_L、降低 WACC。"]),
], FRAME_W - 16))
A(Spacer(1, 8))

A(CondPageBreak(260))
A(P("6. 课程例题 1：Table 16.5（无税）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>无杠杆企业预期税后收益 $1,200，企业价值 $8,000；杠杆企业股权价值 $4,000，"
    "债务 B = $4,000，R<sub>B</sub> = 10%；杠杆企业税后收益 $800。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：用两种方法求无杠杆资本成本",
     ["R_0 = 税后收益 / V_U = $1,200 / $8,000 = 15%"]),
    ("Step 2：用两种方法求杠杆股权成本",
     ["方法一（直接算）：R_S = $800 / $4,000 = 20%",
      "方法二（MM II）：R_S = 0.15 + (4,000/4,000) × (0.15 − 0.10)",
      "                     = 0.15 + 0.05 = 20%  ✓"]),
    ("Step 3：验证 MM I",
     ["V_L = B + S_L = $4,000 + $4,000 = $8,000 = V_U  ✓"]),
    ("Step 4：验证 WACC 不变",
     ["R_WACC = (4,000/8,000)(20%) + (4,000/8,000)(10%)",
      "       = 10% + 5% = 15% = R_0  ✓"]),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>结论：</b>杠杆让 R<sub>S</sub> 从 15% 升到 20%，但 R<sub>WACC</sub> 仍是 15% —— "
              "风险上升与回报上升恰好抵消，企业价值不变。", "small")], ACCENT_L, ACCENT, pad=6))
A(Spacer(1, 8))

A(CondPageBreak(300))
A(P("7. 课程例题 2：Divided Airlines（有税，Example 16.4）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>EBIT = 153.85（永续）；T<sub>C</sub> = 0.35；计划发行债务 B = 200 并回购股票；"
    "R<sub>B</sub> = 0.10；R<sub>0</sub> = 0.20。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：税后收益与无杠杆价值",
     ["EAT = EBIT × (1 − T_C) = 153.85 × 0.65 = 100",
      "V_U = 100 / 0.20 = 500"]),
    ("Step 2：税盾与杠杆企业价值",
     ["税盾现值 = T_C × B = 0.35 × 200 = 70",
      "V_L = V_U + T_C·B = 500 + 70 = 570"]),
    ("Step 3：杠杆股权价值",
     ["S_L = V_L − B = 570 − 200 = 370"]),
    ("Step 4：杠杆股权成本（MM II 有税版）",
     ["R_S = 0.20 + (200/370) × (1 − 0.35) × (0.20 − 0.10)",
      "    = 0.20 + 0.5405 × 0.65 × 0.10",
      "    = 0.20 + 0.0351 = 23.51%"],
     "R_S 高于 R_0 = 20%，差额即财务风险补偿。"),
    ("Step 5：WACC 验算（两种方法应相等）",
     ["方法一：R_WACC = (370/570)(23.51%) + (200/570)(10%)(1 − 0.35)",
      "                = 15.26% + 2.28% = 17.54%",
      "方法二：R_WACC = EBIT(1 − T_C)/V_L = 100/570 = 17.54%  ✓",
      "方法三：R_WACC = R_0(1 − T_C·B/V_L) = 0.20 × (1 − 0.35×200/570) = 17.54%  ✓"],
     "WACC 从 20% 降到 17.54%，正是 V_L 从 500 升到 570 的原因。"),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>V<sub>L</sub> = <b>570</b>，S<sub>L</sub> = <b>370</b>，"
              "R<sub>S</sub> = <b>23.51%</b>，R<sub>WACC</sub> = <b>17.54%</b>。", "ans")],
          ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

A(PageBreak())
A(P("8. Common Mistakes", "h2"))
A(Spacer(1, 4))
A(dtable(["常见错误", "正确处理"], [
    ["MM II 的权重用原始 S 而非 S<sub>L</sub>",
     "必须用杠杆后的 S<sub>L</sub> = V<sub>L</sub> − B；用 V<sub>U</sub> 会低估 R<sub>S</sub>"],
    ["无税版本里加进 T<sub>C</sub>B", "先判断题目有没有税；perfect capital markets 就是无税"],
    ["算完 V<sub>L</sub> 就停手", "题目问的是股权价值时还要 S<sub>L</sub> = V<sub>L</sub> − B"],
    ["税盾写成 T<sub>C</sub> × 利息", "永续债务的税盾现值是 T<sub>C</sub>B（对债务<b>本金</b>，不是利息）"],
    ["认为杠杆一定提升企业价值", "无税时 V<sub>L</sub> = V<sub>U</sub>；有税但忽略困境成本才会一直上升"],
    ["把 EPS 上升当作价值创造", "回购提升 EPS 只因为分母变小，不代表创造价值"],
    ["Homemade leverage 方向搞反",
     "要复制杠杆：<b>借钱</b>买无杠杆股票；要消除杠杆：<b>卖出</b>部分股票并投资于债券"],
    ["混淆 R<sub>0</sub> 与 R<sub>WACC</sub>",
     "无税时两者相等；有税时 R<sub>WACC</sub> 随杠杆<b>下降</b>，R<sub>S</sub> 上升"],
], [62 * mm, FRAME_W - 62 * mm]))
A(Spacer(1, 9))

A(P("9. Quick Check", "h2"))
A(Spacer(1, 3))
A(P("先独立作答，再核对要点。", "small"))
A(Spacer(1, 4))
MMQC = [
    ("无税条件下企业借入更多债务，WACC 会怎样变化？",
     "不变。R<sub>S</sub> 上升的幅度恰好抵消权重向低成本的债务转移，R<sub>WACC</sub> 恒等于 R<sub>0</sub>。"),
    ("企业 B = 300，S<sub>L</sub> = 700，R<sub>0</sub> = 12%，R<sub>B</sub> = 6%，T<sub>C</sub> = 30%。"
     "求 R<sub>S</sub>。",
     "R<sub>S</sub> = 0.12 + (300/700)(1 − 0.30)(0.12 − 0.06) = 0.12 + 0.018 = <b>13.8%</b>。"),
    ("某全股权企业价值 1,000，税率 25%，发行 400 债务。新企业价值？",
     "V<sub>L</sub> = 1,000 + 0.25 × 400 = <b>1,100</b>；股权价值 = 1,100 − 400 = <b>700</b>。"),
    ("为什么 MM I 在现实中不完全成立？",
     "因为存在税、破产与财务困境成本、代理成本、信息不对称 —— 这些进入 L5 的 Trade-off、"
     "Signaling、Pecking Order 理论。"),
    ("Homemade leverage 如何支持 MM I？",
     "投资者可以用个人借款复制企业杠杆，若企业因加杠杆而增值，就会出现套利，"
     "直到 V<sub>L</sub> = V<sub>U</sub>。"),
]
for i, (q, a) in enumerate(MMQC, 1):
    A(CondPageBreak(80))
    A(vstack([
        [Paragraph(f"<b>Q{i}.</b> {q}", S["qtext"])],
        [Spacer(1, 3)],
        [callout([Paragraph("<b>答：</b>" + a, S["ans"])], ACCENT_L, ACCENT, pad=6)],
    ]))
    A(Spacer(1, 6))

A(Spacer(1, 4))
A(P("10. One-Sentence Exam Keyword", "h2"))
A(Spacer(1, 4))
A(callout([P("“VL = VU + TcB, and Rs rises with B/S because equity bears the financial risk.”",
             "ans"),
           Spacer(1, 3),
           P("有税才有税盾 · V<sub>L</sub> 减去 B 才是股权 · MM II 权重用 S<sub>L</sub> —— "
             "这三句是 MM 题的得分点。", "small")], GREEN_L, GREEN, pad=8))

# ============================================================== 四、Leasing
A(PageBreak())
A(band("四、Leasing 租赁决策（L7）完整复习"))
A(Spacer(1, 5))

A(KeepTogether([
    P("1. Topic Title", "h2"),
    Spacer(1, 3),
    P("<b>租赁决策（Lease versus Buy / Net Advantage to Leasing, NAL）</b>", "qtext"),
    Spacer(1, 2),
    P("关联考点：增量现金流、折旧税盾、税后债务折现率、税率套利、Breakeven Lease Payment。"
      "主要来源：Lecture 7。", "small"),
    Spacer(1, 7),
    P("2. Core Idea", "h2"),
    Spacer(1, 3),
    P("租赁不是「融资」问题，而是<b>「买还是不买」</b>的增量决策。租赁相对于购买，只改变三件事：", "body"),
    Spacer(1, 3),
]))
for txt in ["<b>省下</b>了买设备的钱（t = 0 的现金流入，即设备成本）；",
            "<b>付出</b>税后租赁付款（每年的现金流出）；",
            "<b>失去</b>折旧税盾（因为不再拥有设备，不能计提折旧）。"]:
    A(Paragraph(txt, S["body"], bulletText="•"))
A(Spacer(1, 4))
A(callout([P("NAL = 设备成本 − 税后租赁付款现值 − 折旧税盾现值。<br/>"
             "<b>NAL &gt; 0 → 租；NAL &lt; 0 → 买。</b>", "ans")], ACCENT_L, ACCENT, pad=8))
A(Spacer(1, 8))

A(P("3. Key Definitions", "h2"))
A(Spacer(1, 4))
A(dtable(["概念", "考试定义与注意点"], [
    ["Operating Lease（经营租赁）",
     "租期远短于资产经济寿命，出租方承担维护与残值风险；<b>不上资产负债表</b>。"],
    ["Capital Lease（融资租赁）",
     "实质是分期购买；租赁付款现值计入资产与负债（<b>上表</b>）。判定条件见下方。"],
    ["Sale and Lease-Back", "卖掉自有资产再租回，同时获得现金与使用权。"],
    ["Leveraged Lease", "三方结构：承租人、出租人、贷款人；贷款人通常为无追索权贷款。"],
    ["NAL（Net Advantage to Leasing）",
     "租赁相对于购买的净现值。<b>NAL &gt; 0 才租</b>，等价于租赁 NPV 为正。"],
    ["After-tax Lease Payment", "L × (1 − T<sub>C</sub>)；租赁付款可税前扣除。"],
    ["Lost Depreciation Tax Shield",
     "租则不能折旧，损失 (D × T<sub>C</sub>)；D = 设备成本 / 折旧年限。"],
    ["Discount Rate for NAL",
     "<b>R<sub>B</sub>(1 − T<sub>C</sub>)</b>，即税后担保债务利率 —— 不是 WACC。"],
], [45 * mm, FRAME_W - 45 * mm]))
A(Spacer(1, 6))
A(P("<b>融资租赁判定（满足任一即视为 Capital Lease）：</b>① 租赁付款现值 ≥ 资产公允价值的 90%；"
    "② 租期届满所有权转移给承租人；③ 租期 ≥ 资产经济寿命的 75%；④ 承租人可以廉价购买。", "small"))
A(Spacer(1, 9))

A(PageBreak())
A(P("4. Essential Formulas", "h2"))
A(Spacer(1, 4))
A(P("4.1 折现率与各项现金流", "stept"))
A(Spacer(1, 3))
A(formula_box(["折现率：        r = R_B × (1 − T_C)",
               "税后租赁付款：  L × (1 − T_C)",
               "年折旧：        D = 设备成本 / 折旧年限",
               "折旧税盾：      D × T_C",
               "PVIFA(r, n) = [1 − (1 + r)^(−n)] / r"]))
A(Spacer(1, 6))

A(P("4.2 租赁 NPV（NAL）", "stept"))
A(Spacer(1, 3))
A(formula_box(["NAL = C_0 − (L(1 − T_C) + D·T_C) × PVIFA(r, n)",
               "",
               "其中 C_0 = 设备成本（省下的购置支出）"]))
A(Spacer(1, 4))
A(callout([P("<b>若租赁付款在期初支付（annuity due）：</b>只有<b>租赁付款</b>那一项乘 (1 + r)，"
              "折旧税盾<b>仍为普通年金</b>（税盾是年末产生的）。<br/>"
              "NAL = C<sub>0</sub> − [L(1 − T<sub>C</sub>)(1 + r) + D·T<sub>C</sub>] × PVIFA(r, n)",
              "small")], WARN_L, WARN, pad=7))
A(Spacer(1, 6))

A(P("4.3 Breakeven Lease Payment（双方无差异的租金）", "stept"))
A(Spacer(1, 3))
A(P("令 NAL = 0（出租方 NPV = 0），解出 L：", "small"))
A(Spacer(1, 2))
A(formula_box(["C_0 / PVIFA(r, n) = L(1 − T_C) + D·T_C",
               "⇒  L = [C_0 / PVIFA(r, n) − D·T_C] / (1 − T_C)"]))
A(Spacer(1, 6))

A(P("4.4 税率套利（Tax Arbitrage）", "body"))
A(Spacer(1, 3))
A(P("当<b>出租方税率高于承租方</b>时，折旧税盾在出租方手中更值钱。出租方可以让利（降低 L），"
    "使<b>双方同时获得正 NPV</b> —— 这是租赁存在的核心理由之一。注意双方折现率不同："
    "各自使用自己的 R<sub>B</sub>(1 − T<sub>C</sub>)。", "small"))
A(Spacer(1, 8))

A(P("5. Exam Solution Steps", "h2"))
A(Spacer(1, 4))
A(step_block([
    ("Step 1：算税后折现率",
     ["r = R_B × (1 − T_C)"], "这一步最容易错：很多人直接用 WACC 或税前利率。"),
    ("Step 2：算年折旧与折旧税盾",
     ["D = 设备成本 / 年限        D × T_C = 每年失去的税盾"]),
    ("Step 3：算税后租赁付款",
     ["L × (1 − T_C)"]),
    ("Step 4：查 PVIFA 并折现",
     ["PVIFA(r, n) = [1 − (1+r)^(−n)] / r"]),
    ("Step 5：算 NAL 并决策",
     ["NAL = C_0 − (税后租赁 + 税盾) × PVIFA",
      "NAL > 0 → 租；NAL < 0 → 买"]),
    ("Step 6：若为期初付款，只调整租赁项",
     ["租赁项 × (1 + r)，税盾不变"]),
    ("Step 7：写财务解释",
     ["租赁的价值来自税盾归属与残值风险转移，而非「省了钱」"]),
], FRAME_W - 16))
A(Spacer(1, 9))

A(PageBreak())
A(P("6. 课程例题 1：ClumZee Movers（基础情形）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>卡车成本 $25,000，可使用 5 年，直线折旧至 0；年租赁付款 L = $6,250；"
    "承租方与出租方税率均为 34%；税前担保债务利率 7.57575%。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：税后折现率",
     ["r = 7.57575% × (1 − 0.34) = 5.00%"]),
    ("Step 2：年折旧与税盾",
     ["D = 25,000 / 5 = 5,000",
      "税盾 = 5,000 × 0.34 = 1,700"]),
    ("Step 3：税后租赁付款",
     ["6,250 × (1 − 0.34) = 4,125"]),
    ("Step 4：PVIFA(5%, 5)",
     ["PVIFA = [1 − (1.05)^(−5)] / 0.05 = 4.3295"]),
    ("Step 5：承租方 NAL",
     ["合并年成本 = 4,125 + 1,700 = 5,825",
      "NAL = 25,000 − 5,825 × 4.3295",
      "    = 25,000 − 25,219.20",
      "    = −219.20  →  买"]),
    ("Step 6：出租方 NPV（符号相反）",
     ["NPV = −25,000 + 5,825 × 4.3295 = +219.20"],
     "一方为正、另一方为负，总额为零 —— 没有税差时租赁不创造价值。"),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>NAL = <b>−$219.20</b> → 承租方应<b>购买</b>。"
              "（出租方 NPV = +$219.20）", "ans")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 8))

A(CondPageBreak(240))
A(P("7. 课程例题 2：Breakeven Lease Payment", "stept"))
A(Spacer(1, 4))
A(P("求使双方「同样满意」（NPV = 0）的租金 L。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：设出租方 NPV = 0",
     ["−25,000 + (1,700 + 0.66L) × 4.3295 = 0"]),
    ("Step 2：解出年金金额",
     ["1,700 + 0.66L = 25,000 / 4.3295 = 5,774.37"]),
    ("Step 3：解出 L",
     ["0.66L = 5,774.37 − 1,700 = 4,074.37",
      "L = 4,074.37 / 0.66 = 6,173.29"]),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>L = <b>$6,173.29</b>。低于此数承租方获益、出租方受损；"
              "高于此数则相反。双方税率相同时，NAL 之和恒为零。", "ans")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 8))

A(CondPageBreak(280))
A(P("8. 课程例题 3：税率套利（Tax Arbitrage）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>承租方税率 15%，出租方税率 34%；出租方将租金降至 $6,180。"
    "问双方能否同时获得正 NPV？", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：承租方（税率 15%）的折现率与现金流",
     ["r = 7.57575% × (1 − 0.15) = 6.44%",
      "失去的税盾 = 5,000 × 0.15 = 750",
      "税后租赁付款 = 6,180 × 0.85 = 5,253",
      "年成本合计 = 750 + 5,253 = 6,003"]),
    ("Step 2：承租方 NAL",
     ["PVIFA(6.44%, 5) = 4.1625",
      "NAL = 25,000 − 6,003 × 4.1625",
      "    = 25,000 − 24,987.42 = +12.59  →  租"]),
    ("Step 3：出租方（税率 34%）的现金流",
     ["税盾 = 5,000 × 0.34 = 1,700",
      "税后租金收入 = 6,180 × 0.66 = 4,078.80",
      "年现金流入 = 1,700 + 4,078.80 = 5,778.80"]),
    ("Step 4：出租方 NPV",
     ["PVIFA(5%, 5) = 4.3295",
      "NPV = −25,000 + 5,778.80 × 4.3295",
      "    = −25,000 + 25,019.18 = +19.18  →  租出"]),
    ("Step 5：结论",
     ["承租方 +12.59，出租方 +19.18，两者之和 = 31.77 > 0"],
     "税差创造了真实的价值，由双方分享。这就是「租赁存在的原因」中最重要的一条。"),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>能。承租方 NAL = <b>+$12.59</b>，出租方 NPV = <b>+$19.18</b>，"
              "双方同时获益，价值来源是高税率一方更珍惜折旧税盾。", "ans")],
          ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

A(PageBreak())
A(P("9. 租赁的其他考虑因素（论述题要点）", "h2"))
A(Spacer(1, 4))
A(dtable(["因素", "说明"], [
    ["维护与保险", "经营租赁常把维护、保险成本转移给出租方，降低承租方的运营风险。"],
    ["交易成本", "购买并融资涉及谈判、法律与发行成本；租赁可能更低。"],
    ["残值风险", "出租方承担残值不确定性，承租方无需预测二手价格。"],
    ["技术过时", "设备更新快时，租赁提供灵活退出的可能。"],
    ["表外融资", "经营租赁不上资产负债表，可改善杠杆比率（但会计准则已趋严）。"],
    ["税务安排", "税率差异使双方都能受益，是最重要的经济动因。"],
    ["灵活性", "取消条款、续约选择权、升级条款。"],
], [30 * mm, FRAME_W - 30 * mm]))
A(Spacer(1, 9))

A(P("10. Common Mistakes", "h2"))
A(Spacer(1, 4))
A(dtable(["常见错误", "正确处理"], [
    ["用 WACC 或税前利率折现", "必须用 R<sub>B</sub>(1 − T<sub>C</sub>)（税后担保债务利率）"],
    ["忘记折旧税盾是「损失」", "租则不折旧，税盾是<b>失去</b>的利益，应作为成本"],
    ["期初付款时把税盾也乘 (1 + r)", "只有租赁付款乘 (1 + r)；税盾仍是普通年金"],
    ["NAL 符号判断反了", "NAL &gt; 0 → 租；NAL &lt; 0 → 买（与 NPV 规则一致）"],
    ["税率套利时双方用同一折现率", "各自用 R<sub>B</sub>(1 − 各自税率)"],
    ["把租赁付款总额当成成本", "要用<b>税后</b>租赁付款 L(1 − T<sub>C</sub>)"],
    ["忽略残值", "若残值不可忽略，购买方案需加入税后残值流入"],
], [62 * mm, FRAME_W - 62 * mm]))
A(Spacer(1, 9))

A(P("11. Quick Check", "h2"))
A(Spacer(1, 3))
A(P("先独立作答，再核对要点。", "small"))
A(Spacer(1, 4))
LQC = [
    ("为什么租赁分析要用税后债务利率，而不是 WACC？",
     "租赁付款的经济实质是<b>担保债务的本息</b>，风险与担保贷款相同，因此用税后担保债务利率 "
     "R<sub>B</sub>(1 − T<sub>C</sub>) 折现；用 WACC 会把项目的经营风险错误地混入。"),
    ("设备成本 100,000，4 年直线折旧，税率 30%，税前借款利率 10%，租金每年 28,000（期末）。"
     "求 NAL。",
     "r = 7%；D×T = 25,000×0.30 = 7,500；税后租金 = 19,600；年成本 = 27,100；"
     "PVIFA(7%,4) = 3.3872；NAL = 100,000 − 27,100×3.3872 = <b>+8,193</b> → 租。"),
    ("若租金改为年初支付，NAL 会变大还是变小？",
     "<b>变小</b>。付款提前，现值上升，租赁变贵；只有租赁项乘 (1.07)，税盾不变。"),
    ("双方税率相同时，出租方与承租方的 NPV 有什么关系？",
     "互为相反数，之和为零 —— 租赁不创造价值，只是零和分配。"),
    ("什么情况下租赁能创造真正的价值？",
     "税率差异（税盾归高税率一方更值钱）、降低交易成本、转移残值与维护风险、"
     "缓解融资约束与代理问题。"),
]
for i, (q, a) in enumerate(LQC, 1):
    A(CondPageBreak(80))
    A(vstack([
        [Paragraph(f"<b>Q{i}.</b> {q}", S["qtext"])],
        [Spacer(1, 3)],
        [callout([Paragraph("<b>答：</b>" + a, S["ans"])], ACCENT_L, ACCENT, pad=6)],
    ]))
    A(Spacer(1, 6))

A(Spacer(1, 4))
A(P("12. One-Sentence Exam Keyword", "h2"))
A(Spacer(1, 4))
A(callout([P("“Discount at RB(1 − Tc): the lease saves the purchase price but loses the tax shield.”",
             "ans"),
           Spacer(1, 3),
           P("税后债务利率折现 · 省下购置价 · 失去折旧税盾 —— 这三句覆盖 NAL 题的得分点。",
             "small")], GREEN_L, GREEN, pad=8))

# ============================================================== 五、Dividend Policy
A(PageBreak())
A(band("五、Dividend Policy 股利政策（L3）完整复习"))
A(Spacer(1, 5))

A(KeepTogether([
    P("1. Topic Title", "h2"),
    Spacer(1, 3),
    P("<b>股利政策与股票回购（Dividend Policy &amp; Share Repurchase）</b>", "qtext"),
    Spacer(1, 2),
    P("关联考点：股利日期、除息价格、股利无关论、Homemade Dividends、回购 vs 现金股利、"
      "股票股利与拆股、Clientele 与 Signaling。主要来源：Lecture 3。", "small"),
    Spacer(1, 7),
    P("2. Core Idea", "h2"),
    Spacer(1, 3),
    P("在完美市场（无税、无交易成本、无信息不对称）中，<b>股利政策不改变股东财富</b>。"
      "原因很简单：股东可以自己「制造」想要的现金流。", "body"),
    Spacer(1, 3),
]))
A(callout([P("想多拿现金 → <b>卖掉一部分股票</b>（homemade dividend）<br/>"
             "想少拿现金 → <b>用股利再买入股票</b><br/>"
             "所以公司分多少，只改变财富的形式，不改变总量。", "ans")], ACCENT_L, ACCENT, pad=8))
A(Spacer(1, 8))

A(P("3. Key Definitions", "h2"))
A(Spacer(1, 4))
A(dtable(["概念", "考试定义与注意点"], [
    ["Declaration Date（宣告日）",
     "董事会通过决议授权支付股利的日期 —— 公司自此承担法律义务。"],
    ["Record Date（登记日）",
     "公司确定哪些股东在册、可以领取股利的日期。"],
    ["Ex-Dividend Date（除息日）",
     "在此日<b>或之后买入</b>的人<b>不</b>获得股利。<b>在除息日或之后卖出的人仍然保留股利。</b>"],
    ["Payment Date（支付日）",
     "寄出股利支票的日期。"],
    ["Homemade Dividend",
     "股东自行卖出（或买入）股票来调整实际收到的现金，复制任意偏好的股利政策。"],
    ["Stock Dividend（股票股利）",
     "以股票代替现金发放；股数增加、每股价格按比例下降，<b>总财富不变</b>。10% 股票股利 → 股数 ×1.1。"],
    ["Stock Split（拆股）",
     "本质与股票股利相同，仅以比例表示。2-for-1 拆股 = 100% 股票股利。"],
    ["Clientele Effect（顾客效应）",
     "不同投资者偏好不同股利水平；改变政策会更换股东基础，但不必然创造价值。"],
    ["Signaling（信号）",
     "股利或回购变化传递管理层对未来现金流的信念；回购通常被视为「股价被低估」的正向信号。"],
], [45 * mm, FRAME_W - 45 * mm]))
A(Spacer(1, 9))

A(PageBreak())
A(P("4. Essential Formulas", "h2"))
A(Spacer(1, 4))
A(P("4.1 除息价格与股利的关系", "stept"))
A(Spacer(1, 3))
A(formula_box(["完美市场中：  P_ex = P_cum − Div",
               "Homemade dividend 需卖出股数：  N_sell = (目标现金 − 实收股利) / P_ex"]))
A(Spacer(1, 4))
A(P("P<sub>cum</sub> 除息前价格；P<sub>ex</sub> 除息后价格。<b>股价在除息日下跌的幅度恰好等于股利金额。</b>",
    "small"))
A(Spacer(1, 6))

A(P("4.2 现金股利 vs 股票回购", "stept"))
A(Spacer(1, 3))
A(formula_box(["现金股利：P = (V − 派现额) / 原股数        EPS = NI / 原股数",
               "股票回购：回购股数 = 派现额 / P_0",
               "          P = (V − 派现额) / (原股数 − 回购股数)",
               "          EPS = NI / (原股数 − 回购股数)"],
              bg=colors.HexColor("#f2f7f8")))
A(Spacer(1, 4))
A(callout([P("<b>核心结论：</b>两种方式的<b>股东总财富相同</b>、<b>P/E 相同</b>；差别只在 EPS —— "
              "回购因分母变小而<b>提高 EPS</b>，但股价不变，所以 P/E 下降。"
              "<b>EPS 上升不等于创造价值。</b>", "small")], WARN_L, WARN, pad=7))
A(Spacer(1, 6))

A(P("4.3 股票股利与拆股", "stept"))
A(Spacer(1, 3))
A(formula_box(["股票股利 d%：新股价 = 原总市值 / (原股数 × (1 + d))",
               "拆股 n-for-1：新股价 = 原股价 / n",
               "投资者财富始终不变：新股价 × 新股数 = 原股价 × 原股数"]))
A(Spacer(1, 9))

A(P("5. Exam Solution Steps", "h2"))
A(Spacer(1, 4))
A(step_block([
    ("Step 1：确认题目问哪一种政策",
     ["现金股利 / 回购 / 股票股利 / 拆股 / homemade"]),
    ("Step 2：算派现总额与每股股利",
     ["派现总额 = 超额现金（或指定金额）",
      "DPS = 派现总额 / 股数"]),
    ("Step 3：算除息后的企业价值与股价",
     ["股权价值 = 原价值 − 派现总额",
      "P_ex = 新股权价值 / 股数（回购时用剩余股数）"]),
    ("Step 4：算 EPS 与 P/E",
     ["EPS = 净利润 / 相应股数        P/E = P / EPS"]),
    ("Step 5：算投资者财富（最容易漏）",
     ["现金股利：财富 = 持股数 × P_ex + 现金股利",
      "回购：财富 = 持股数 × P（无现金）"]),
    ("Step 6：homemade 策略",
     ["先拿公司实际发放的股利，再按 P_ex 卖出补足差额"]),
    ("Step 7：写财务解释",
     ["在完美市场中形式无关；差异来自税收、信号、代理成本"]),
], FRAME_W - 16))
A(Spacer(1, 9))

A(PageBreak())
A(P("6. 课程例题 1：Bianchi Inc.（Homemade Dividends）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>Bianchi 股价 $42，即将派发 $2 现金股利。Bob 持有 80 股，但他偏好每股 $3 的股利。",
    "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：公司实际发放多少",
     ["股利收入 = 80 × $2 = $160"]),
    ("Step 2：Bob 想要多少",
     ["目标现金 = 80 × $3 = $240",
      "差额 = $240 − $160 = $80"]),
    ("Step 3：除息价格",
     ["P_ex = $42 − $2 = $40"]),
    ("Step 4：卖出股票补足差额",
     ["卖出股数 = $80 / $40 = 2 股",
      "剩余持股 = 80 − 2 = 78 股",
      "股票价值 = 78 × $40 = $3,120"]),
    ("Step 5：财富核对",
     ["总财富 = $3,120 + $240 = $3,360",
      "不做任何操作：80 × $42 = $3,360  ✓"],
     "自制股利与公司直接发放 $3 股利的财富完全相同 —— 这就是股利无关论。"),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>卖出 <b>2 股</b>，持股降至 <b>78 股</b>，股票价值 <b>$3,120</b>，"
              "加现金 <b>$240</b>，总财富 <b>$3,360</b>。", "ans")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 8))

A(CondPageBreak(300))
A(P("7. 课程例题 2：现金股利 vs 股票回购", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>全股权企业，100,000 股，净利润 $49,000；超额现金 $300,000，其他资产 $700,000。"
    "投资者持有 100 股。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：派现前",
     ["P = $1,000,000 / 100,000 = $10",
      "EPS = $49,000 / 100,000 = $0.49",
      "P/E = $10 / $0.49 = 20.4",
      "投资者财富 = 100 × $10 = $1,000"]),
    ("Step 2：方案 A —— 每股派现 $3",
     ["P = $700,000 / 100,000 = $7",
      "EPS = $49,000 / 100,000 = $0.49（不变）",
      "P/E = $7 / $0.49 = 14.3",
      "财富 = 100 × $7 + 100 × $3 = $1,000"]),
    ("Step 3：方案 B —— 回购",
     ["回购股数 = $300,000 / $10 = 30,000 股",
      "剩余股数 = 100,000 − 30,000 = 70,000",
      "P = $700,000 / 70,000 = $10（不变）",
      "EPS = $49,000 / 70,000 = $0.70（上升）",
      "P/E = $10 / $0.70 = 14.3",
      "财富 = 100 × $10 = $1,000"]),
    ("Step 4：比较与解释",
     ["两种方案财富都是 $1,000，P/E 都是 14.3",
      "回购的 EPS 更高（0.70 vs 0.49），但股价也相应更高，故 P/E 相同"],
     "EPS 上升纯粹是分母变小的算术效果，不代表企业创造了价值。"),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>两种方案的股东财富均为 <b>$1,000</b>、P/E 均为 <b>14.3</b>；"
              "回购使 EPS 从 $0.49 升至 <b>$0.70</b>，但股价维持 $10。", "ans")],
          ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 8))

A(CondPageBreak(240))
A(P("8. 课程例题 3：Peterson Co.（10% 股票股利）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>10,000 股流通在外，股价 $66；宣布 10% 股票股利；投资者持有 100 股。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：发放前",
     ["企业总市值 = 10,000 × $66 = $660,000",
      "投资者财富 = 100 × $66 = $6,600"]),
    ("Step 2：发放后股数与股价",
     ["新股数 = 10,000 × 1.1 = 11,000",
      "新股价 = $660,000 / 11,000 = $60"]),
    ("Step 3：投资者持股与财富",
     ["持股 = 100 × 1.1 = 110 股",
      "财富 = 110 × $60 = $6,600  ✓"],
     "股数增加 10%、股价下降 10%，总财富不变。拆股同理。"),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>股价由 $66 降至 <b>$60</b>，持股由 100 增至 <b>110 股</b>，"
              "财富仍为 <b>$6,600</b>，<b>不变</b>。", "ans")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

A(PageBreak())
A(P("9. Common Mistakes", "h2"))
A(Spacer(1, 4))
A(dtable(["常见错误", "正确处理"], [
    ["除息日方向搞反",
     "在除息日<b>或之后买入</b>者不获股利；在除息日<b>或之后卖出</b>者<b>仍获</b>股利"],
    ["用 P_cum 而非 P_ex 计算补足股数",
     "homemade dividend 必须用<b>除息后</b>价格 P<sub>ex</sub> = P − Div"],
    ["认为回购创造价值因为 EPS 上升",
     "股价同步上升（或不变），P/E 与财富都不变；EPS 上升只是分母变小"],
    ["漏掉投资者持有现金",
     "现金股利方案的财富 = 股票价值 <b>+</b> 收到的现金"],
    ["股票股利算错股数",
     "d% 股票股利 → 股数 ×(1 + d)；拆股 n-for-1 → 股数 ×n、股价 ÷n"],
    ["认为股利政策改变企业价值",
     "完美市场中无关；现实中通过税收、信号、代理成本影响"],
    ["混淆登记日与除息日",
     "记录日期决定名册；除息日决定「谁有权」"],
], [62 * mm, FRAME_W - 62 * mm]))
A(Spacer(1, 9))

A(P("10. Quick Check", "h2"))
A(Spacer(1, 3))
A(P("先独立作答，再核对要点。", "small"))
A(Spacer(1, 4))
DQC = [
    ("股价 $50，派发 $4 现金股利。除息后股价应为多少？",
     "P<sub>ex</sub> = 50 − 4 = <b>$46</b>（完美市场）。"),
    ("投资者持有 200 股，公司每股派 $1，他想要 $1.50。股价 $30、除息后多少股要卖？",
     "P<sub>ex</sub> = $29；收到 $200，需要 $300，差额 $100；卖出 100/29 = <b>3.45 股</b>。"),
    ("回购为什么提高 EPS 却不提高股东财富？",
     "回购使股数减少，EPS 分母变小而上升；但企业价值同时减少同等金额，股价不变，"
     "因此 P/E 与财富不变。"),
    ("10% 股票股利与 2-for-1 拆股有何区别？",
     "经济实质相同（都是按比例增加股数、降低股价、财富不变）；2-for-1 拆股等于 100% 股票股利。"),
    ("现实中股利政策为什么会影响价值？",
     "税收差异、信号效应、代理成本（自由现金流）、顾客效应与交易成本。"),
]
for i, (q, a) in enumerate(DQC, 1):
    A(CondPageBreak(80))
    A(vstack([
        [Paragraph(f"<b>Q{i}.</b> {q}", S["qtext"])],
        [Spacer(1, 3)],
        [callout([Paragraph("<b>答：</b>" + a, S["ans"])], ACCENT_L, ACCENT, pad=6)],
    ]))
    A(Spacer(1, 6))

A(Spacer(1, 4))
A(P("11. One-Sentence Exam Keyword", "h2"))
A(Spacer(1, 4))
A(callout([P("“In a perfect market the form of payout is irrelevant: wealth is the same, the P/E is the same.”",
             "ans"),
           Spacer(1, 3),
           P("完美市场形式无关 · 财富与 P/E 相同 · EPS 上升只是分母变小 —— 这三句覆盖股利题得分点。",
             "small")], GREEN_L, GREEN, pad=8))

# ============================================================== 六、Financial Distress
A(PageBreak())
A(band("六、Financial Distress &amp; 最优资本结构（L5）完整复习"))
A(Spacer(1, 5))

A(KeepTogether([
    P("1. Topic Title", "h2"),
    Spacer(1, 3),
    P("<b>财务困境成本、Z-Score 与资本结构理论（Financial Distress &amp; Optimal Capital Structure）</b>",
      "qtext"),
    Spacer(1, 2),
    P("关联考点：直接／间接破产成本、股东自私策略、Trade-off、Signaling、Agency Cost、"
      "Pecking Order、Z-Score。主要来源：Lecture 5，紧接 MM 有税命题。", "small"),
    Spacer(1, 7),
    P("2. Core Idea", "h2"),
    Spacer(1, 3),
    P("MM 有税命题说「负债越多越好」，因为它只看到利息税盾。现实中还必须计入<b>财务困境成本</b>：",
      "body"),
    Spacer(1, 3),
]))
A(callout([P("V<sub>L</sub> = V<sub>U</sub> + T<sub>C</sub>B <b>− PV(财务困境成本)</b>", "ans"),
           Spacer(1, 3),
           P("负债的边际税盾利益递减，困境成本递增；两者相等时为<b>最优资本结构</b>。"
             "这就是 Trade-off Theory。", "small")], ACCENT_L, ACCENT, pad=8))
A(Spacer(1, 8))

A(P("3. 财务困境成本的分类", "h2"))
A(Spacer(1, 4))
A(dtable(["类别", "内容与例子"], [
    ["直接成本 (Direct)",
     "清算或重组的<b>法律与行政费用</b>：律师费、会计师费、法院费用。"],
    ["间接成本 (Indirect)",
     "经营能力受损：客户流失、员工离职、供应商收紧账期、融资成本上升。"
     "<b>通常远大于直接成本。</b>"],
    ["代理成本 (Agency)",
     "股东在困境中的自私策略，损害债权人利益（见下）。"],
], [34 * mm, FRAME_W - 34 * mm]))
A(Spacer(1, 5))
A(P("<b>股东三大自私策略（Selfish Strategies）：</b>", "body"))
A(Spacer(1, 3))
A(dtable(["策略", "行为", "后果"], [
    ["① 冒大风险 (Take Risks)",
     "投资高风险高回报项目，赌赢归股东、赌输归债权人", "债权人预见后要求更高利率，企业价值下降"],
    ["② 投资不足 (Underinvestment)",
     "放弃正 NPV 项目，因为收益主要归债权人", "错失增值机会"],
    ["③ 掏空资产 (Milking the Property)",
     "高额股利、变卖资产、给股东发额外福利", "资产基础被削弱，债权人受损"],
], [40 * mm, 55 * mm, FRAME_W - 95 * mm]))
A(Spacer(1, 9))

A(PageBreak())
A(P("4. Essential Formulas", "h2"))
A(Spacer(1, 4))
A(P("4.1 Altman Z-Score：上市制造业", "stept"))
A(Spacer(1, 3))
A(formula_box(["Z = 3.3·(EBIT/TA) + 1.2·(NWC/TA) + 1.0·(Sales/TA)",
               "      + 0.6·(MV Equity / BV Total Liabilities) + 1.4·(RE/TA)"]))
A(Spacer(1, 4))
A(dtable(["Z 值区间", "含义"], [
    ["Z &lt; 1.81", "<font color='#9b2c2c'><b>高破产概率区（distress zone）</b></font>"],
    ["1.81 ≤ Z ≤ 2.99", "灰色区域（grey area），需进一步分析"],
    ["Z &gt; 2.99", "<font color='#1f5c3a'><b>低破产概率区（safe zone）</b></font>"],
], [38 * mm, FRAME_W - 38 * mm]))
A(Spacer(1, 5))
A(P("<b>注意口径：</b>第 4 项是<b>股权的市场价值</b>除以<b>总负债的账面价值</b>，两项口径不同；"
    "第 5 项用的 retained earnings 是<b>累计</b>留存收益（accumulated RE）。", "small"))
A(Spacer(1, 6))

A(P("4.2 Altman Z-Score：非上市非制造业（课程涉及）", "body"))
A(Spacer(1, 3))
A(formula_box(["Z = 6.56·(NWC/TA) + 3.26·(RE/TA) + 1.05·(BV Equity / Total Liabilities)",
               "      + 6.72·(EBIT/TA)"]))
A(Spacer(1, 3))
A(P("区间：Z &lt; 1.23 高破产概率；1.23–2.90 灰色区；Z &gt; 2.90 低破产概率。"
    "<font color='#8a3b12'><b>课件特别注明：教材上印的这条公式是错的，以课件为准。</b></font>", "small"))
A(Spacer(1, 6))

A(P("4.3 困境中的价值分解（Pie Model）", "stept"))
A(Spacer(1, 3))
A(formula_box(["V_T = S + B + G + L",
               "S 股权、B 债权、G 政府（税）、L 破产律师（困境成本）"]))
A(Spacer(1, 4))
A(P("资本结构只是决定<b>如何切饼</b>；但如果 L 变大，饼本身变小 —— 这是困境成本降低企业价值的机制。",
    "small"))
A(Spacer(1, 9))

A(P("5. 资本结构四大理论（论述题必备）", "h2"))
A(Spacer(1, 4))
A(dtable(["理论", "核心主张", "关键词"], [
    ["Trade-off Theory", "在税盾利益与困境成本之间取平衡，存在最优负债率",
     "marginal subsidy = marginal cost"],
    ["Signaling Theory", "负债或股利变化传递管理层对未来的私有信息", "举债 = 有信心"],
    ["Agency Cost Theory", "负债约束管理层的自由现金流，降低代理成本，但增加股东-债权人冲突",
     "free cash flow discipline"],
    ["Pecking Order Theory", "融资顺序：内部留存 → 债务 → 股权（因信息不对称成本递增）",
     "asymmetric information"],
], [38 * mm, FRAME_W - 38 * mm - 40 * mm, 40 * mm]))
A(Spacer(1, 9))

A(PageBreak())
A(P("6. Exam Solution Steps（Z-Score 计算题）", "h2"))
A(Spacer(1, 4))
A(step_block([
    ("Step 1：确认用哪个版本",
     ["上市制造业 → 5 项版（系数 3.3 / 1.2 / 1.0 / 0.6 / 1.4）",
      "非上市非制造业 → 4 项版"]),
    ("Step 2：逐项算比率，写清楚分子分母",
     ["X1 = NWC/TA    X2 = RE/TA    X3 = EBIT/TA",
      "X4 = MV Equity/BV Debt    X5 = Sales/TA"],
     "每项单独一行，便于检查与拿步骤分。"),
    ("Step 3：代入系数并加总",
     ["Z = 3.3X3 + 1.2X1 + 1.0X5 + 0.6X4 + 1.4X2"]),
    ("Step 4：对照区间下结论",
     ["Z < 1.81 → 高破产风险；1.81–2.99 → 灰色；> 2.99 → 低风险"]),
    ("Step 5：写解释",
     ["说明该企业为何落在该区（哪个比率最弱）以及建议（如降杠杆、改善流动性）"]),
], FRAME_W - 16))
A(Spacer(1, 8))

A(P("7. 课程例题：Knight vs Day（破产成本）", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>繁荣与衰退概率各 0.5，股权成本与利率均为 10%。"
    "Knight 无负债；Day 有负债，繁荣时还本息 $60、衰退时 $50。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：Knight（无杠杆）",
     ["S_Knight = (0.5×51 + 0.5×1) / 1.1 = 26/1.1 = $23.64",
      "V_Knight = B + S = 49 + 23.64 = $72.64"]),
    ("Step 2：Day（有杠杆，无破产成本）",
     ["S_Day = (0.5×40 + 0.5×0) / 1.1 = 20/1.1 = $18.18",
      "B_Day = (0.5×60 + 0.5×50) / 1.1 = 55/1.1 = $50.00",
      "V_Day = $18.18 + $50.00 = $68.18"]),
    ("Step 3：加入 $15 破产成本",
     ["衰退时债权人只能收回 60 − 15 = $45？按课件口径：B = (0.5×60 + 0.5×35)/1.1 = $43.18",
      "S 不变 = $18.18",
      "V_Day = $18.18 + $43.18 = $61.36"]),
    ("Step 4：比较与解释",
     ["破产成本使 V_Day 从 $68.18 降至 $61.36",
      "债权人要求回报 = 60/43.18 − 1 = 39%，高风险对应高回报",
      "承担成本的是股东：股权价值未变，但企业总价值下降"]),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>结论：</b>破产可能性本身降低企业价值；<b>是破产成本（而非破产事件）侵蚀价值</b>，"
              "且由股东最终承担。", "ans")], ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

A(PageBreak())
A(P("8. Common Mistakes", "h2"))
A(Spacer(1, 4))
A(dtable(["常见错误", "正确处理"], [
    ["Z-Score 第 4 项分子用账面股权", "必须用 <b>MV equity</b> / <b>BV total liabilities</b>"],
    ["Z-Score 各项顺序记错", "按系数记：3.3·EBIT + 1.2·NWC + 1.0·Sales + 0.6·MV/BV + 1.4·RE，全部除以 TA"],
    ["混淆上市/非上市版本", "上市制造业 5 项版；非上市非制造业 4 项版，系数不同"],
    ["认为破产本身降低价值", "<b>破产成本</b>降低价值；无成本的破产只是重新分配"],
    ["认为债权人承担困境成本", "最终由<b>股东</b>承担（事前以更高利率与更低股价体现）"],
    ["忽略间接成本", "客户流失、员工离职等间接成本通常远大于法律费用"],
    ["把 Trade-off 说成「负债越多越好」", "存在最优负债率：边际税盾利益 = 边际困境成本"],
], [62 * mm, FRAME_W - 62 * mm]))
A(Spacer(1, 9))

A(P("9. Quick Check", "h2"))
A(Spacer(1, 3))
A(P("先独立作答，再核对要点。", "small"))
A(Spacer(1, 4))
FQC = [
    ("某公司 TA = 800，NWC = 120，RE = 200，EBIT = 96，Sales = 1,000，MV equity = 480，BV debt = 600。"
     "求 Z-Score。",
     "X1=0.15, X2=0.25, X3=0.12, X5=1.25, X4=0.80；"
     "Z = 3.3(0.12)+1.2(0.15)+1.0(1.25)+0.6(0.80)+1.4(0.25) = 0.396+0.18+1.25+0.48+0.35 = "
     "<b>2.66</b> → 灰色区域。"),
    ("Z = 1.40 意味着什么？",
     "低于 1.81，属<b>高破产概率区</b>；应关注流动性、杠杆与盈利能力，并建议降低负债或补充权益。"),
    ("直接成本与间接成本哪个更大？",
     "<b>间接成本</b>通常更大（客户流失、人才流失、供应商收紧账期），法律费用只是冰山一角。"),
    ("股东在困境中会采取哪三种自私策略？",
     "① 冒大风险；② 投资不足（放弃正 NPV 项目）；③ 掏空资产（高股利、变卖资产）。"),
    ("Pecking Order 的融资顺序是什么？为什么？",
     "内部留存 → 债务 → 股权。因为信息不对称使股权发行的逆向选择成本最高。"),
]
for i, (q, a) in enumerate(FQC, 1):
    A(CondPageBreak(80))
    A(vstack([
        [Paragraph(f"<b>Q{i}.</b> {q}", S["qtext"])],
        [Spacer(1, 3)],
        [callout([Paragraph("<b>答：</b>" + a, S["ans"])], ACCENT_L, ACCENT, pad=6)],
    ]))
    A(Spacer(1, 6))

A(Spacer(1, 4))
A(P("10. One-Sentence Exam Keyword", "h2"))
A(Spacer(1, 4))
A(callout([P("“VL = VU + TcB − PV(distress costs): debt helps until the marginal distress cost bites.”",
             "ans"),
           Spacer(1, 3),
           P("税盾与困境成本权衡 · 破产成本而非破产本身 · Z 值越低风险越高 —— 这三句覆盖困境题得分点。",
             "small")], GREEN_L, GREEN, pad=8))

# ============================================================== 七、M&A
A(PageBreak())
A(band("七、Mergers &amp; Acquisitions 并购（L8）完整复习"))
A(Spacer(1, 5))

A(KeepTogether([
    P("1. Topic Title", "h2"),
    Spacer(1, 3),
    P("<b>并购、协同效应与收购定价（M&amp;A, Synergy &amp; Acquisition NPV）</b>", "qtext"),
    Spacer(1, 2),
    P("关联考点：Synergy、现金／股票收购 NPV、Merger Premium、最高现金报价、最高换股比例、"
      "Coinsurance Effect、代理问题。主要来源：Lecture 8。", "small"),
    Spacer(1, 7),
    P("2. Core Idea", "h2"),
    Spacer(1, 3),
    P("并购的价值来自<b>协同效应</b>：两家公司合并后的价值，超过各自独立价值之和。"
      "收购方的决策仍然用 NPV 规则：<b>协同带来的增值，减去支付给目标公司股东的溢价，才是收购方的 NPV</b>。",
      "body"),
    Spacer(1, 3),
]))
A(callout([P("ΔV = V<sub>AB</sub> − (V<sub>A</sub> + V<sub>B</sub>)　　（协同效应）<br/>"
             "NPV = (V<sub>B</sub> + ΔV) − 收购成本　　　<b>收购成本 = 支付的金额</b>", "ans")],
          ACCENT_L, ACCENT, pad=8))
A(Spacer(1, 8))

A(P("3. Key Definitions", "h2"))
A(Spacer(1, 4))
A(dtable(["概念", "考试定义与注意点"], [
    ["Synergy（协同效应）", "V<sub>AB</sub> − (V<sub>A</sub> + V<sub>B</sub>)；来源包括规模经济、"
                            "纵向整合、资源互补、税收利益、提高负债能力。"],
    ["Merger Premium（并购溢价）", "收购价超过目标公司独立市价的部分，由目标公司股东获得。"],
    ["Cash Acquisition", "以现金支付，NPV = (V<sub>B</sub> + ΔV) − 现金成本。简单直接。"],
    ["Stock Acquisition", "以股票支付，成本取决于<b>合并后</b>股价与新发行股数，计算更复杂。"],
    ["Exchange Ratio（换股比例）", "收购 1 股目标公司股票所需支付的收购方股数。"],
    ["Maximum Cash Offer", "使 NPV = 0 的现金报价；超过此价即为负 NPV。"],
    ["Coinsurance Effect", "合并后现金流相关性下降、破产概率降低，可提高负债能力从而增值。"],
    ["Tender Offer vs 公开市场回购", "要约收购给出明确价格，信号更强。"],
], [45 * mm, FRAME_W - 45 * mm]))
A(Spacer(1, 9))

A(PageBreak())
A(P("4. Essential Formulas", "h2"))
A(Spacer(1, 4))
A(P("4.1 现金收购", "stept"))
A(Spacer(1, 3))
A(formula_box(["ΔV = V_AB − (V_A + V_B)",
               "成本（现金）= 每股现金报价 × 目标公司股数",
               "NPV = (V_B + ΔV) − 现金成本",
               "合并后价值 V_AB = V_A + NPV"]))
A(Spacer(1, 6))

A(P("4.2 股票收购", "stept"))
A(Spacer(1, 3))
A(formula_box(["换股比例 = 支付给目标公司的新股数 / 目标公司原有股数",
               "合并后股价 P_AB = V_AB / (A 原有股数 + 新发行股数)",
               "实际成本 = 新发行股数 × P_AB = [V_AB/(N_A + x)] × x",
               "NPV = (V_B + ΔV) − 实际成本"]))
A(Spacer(1, 4))
A(callout([P("<b>为什么股票收购的成本更高？</b>因为目标公司股东成为合并后企业的股东，"
              "<b>分享了协同效应的一部分</b>；而现金收购中，协同全部归收购方（扣除溢价后）。", "small")],
          WARN_L, WARN, pad=7))
A(Spacer(1, 6))

A(P("4.3 最高报价", "stept"))
A(Spacer(1, 3))
A(formula_box(["令 NPV = 0  ⇒  收购成本 = V_B + ΔV",
               "最高现金报价（每股）= (V_B + ΔV) / 目标公司股数",
               "最高换股数 x：  [V_AB/(N_A + x)] × x  <  V_B + ΔV"]))
A(Spacer(1, 9))

A(P("5. Exam Solution Steps", "h2"))
A(Spacer(1, 4))
A(step_block([
    ("Step 1：算双方独立价值",
     ["V_A = A 股数 × 股价        V_B = B 股数 × 股价"]),
    ("Step 2：算协同效应",
     ["ΔV = 协同现金流 / 折现率    或    ΔV = V_AB − (V_A + V_B)"]),
    ("Step 3：算收购成本",
     ["现金：成本 = 每股报价 × 股数",
      "股票：成本 = [V_AB/(N_A + x)] × x"]),
    ("Step 4：算 NPV",
     ["NPV = (V_B + ΔV) − 成本"]),
    ("Step 5：最高报价",
     ["成本上限 = V_B + ΔV；除以股数得每股上限"]),
    ("Step 6：写财务解释",
     ["NPV > 0 才收购；溢价不能吃掉全部协同"]),
], FRAME_W - 16))
A(Spacer(1, 9))

A(PageBreak())
A(P("6. 课程例题 1：现金收购", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>目标公司 1,400 股，股价 $26；协同效应 ΔV = $5,500；A 公司愿以每股 $29 现金收购。",
    "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：目标公司独立价值",
     ["V_B = 1,400 × $26 = $36,400"]),
    ("Step 2：目标公司对收购方的价值",
     ["V_B* = V_B + ΔV = $36,400 + $5,500 = $41,900"]),
    ("Step 3：收购成本",
     ["现金成本 = 1,400 × $29 = $40,600"]),
    ("Step 4：NPV",
     ["NPV = $41,900 − $40,600 = $1,300  →  收购"]),
    ("Step 5：验算（用溢价口径）",
     ["支付溢价 = ($29 − $26) × 1,400 = $4,200",
      "NPV = ΔV − 溢价 = $5,500 − $4,200 = $1,300  ✓"]),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>NPV = <b>+$1,300</b>，溢价 $4,200 小于协同 $5,500，收购创造价值。", "ans")],
          ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 8))

A(CondPageBreak(300))
A(P("7. 课程例题 2：股票收购", "stept"))
A(Spacer(1, 4))
A(P("<b>已知：</b>A 公司价值 $500、25 股；B 公司价值 $100、10 股；均为全股权；"
    "合并后 V<sub>AB</sub> = $700；A 愿以 8 股新股换取 B 全部股份。", "small"))
A(Spacer(1, 5))
A(step_block([
    ("Step 1：协同效应",
     ["ΔV = V_AB − (V_A + V_B) = 700 − (500 + 100) = $100"]),
    ("Step 2：换股比例",
     ["8 股新股 / 10 股旧股 = 0.8 : 1"]),
    ("Step 3：合并后股价",
     ["P_AB = $700 / (25 + 8) = $21.21"]),
    ("Step 4：实际成本",
     ["成本 = 8 × $21.21 = $169.70"]),
    ("Step 5：NPV",
     ["NPV = (V_B + ΔV) − 成本 = (100 + 100) − 169.70 = $30.30"]),
    ("Step 6：最高现金报价（每股 B）",
     ["成本上限 = V_B + ΔV = $200",
      "每股上限 = $200 / 10 = $20"]),
    ("Step 7：最高换股数",
     ["令 [700/(25 + x)] × x &lt; 200  ⇒  x &lt; 10 股"]),
], FRAME_W - 16))
A(Spacer(1, 4))
A(callout([P("<b>答案：</b>换股比例 <b>0.8:1</b>；合并后股价 <b>$21.21</b>；实际成本 <b>$169.70</b>；"
              "NPV <b>+$30.30</b>；最高现金报价 <b>$20/股</b>；最高换股数 <b>10 股</b>。", "ans")],
          ACCENT_L, ACCENT, pad=7))
A(Spacer(1, 9))

A(PageBreak())
A(P("8. Common Mistakes", "h2"))
A(Spacer(1, 4))
A(dtable(["常见错误", "正确处理"], [
    ["股票收购用目标公司独立股价算成本",
     "必须用<b>合并后</b>股价 P<sub>AB</sub> × 新发行股数"],
    ["把 ΔV 直接当作 NPV", "NPV = ΔV − 支付给目标公司的溢价"],
    ["最高报价用 V<sub>B</sub> 而非 V<sub>B</sub> + ΔV",
     "上限是 <b>V<sub>B</sub> + ΔV</b>（目标公司对收购方的全部价值）"],
    ["换股比例方向搞反", "换股比例 = 支付的新股数 / 目标公司<b>原有</b>股数"],
    ["忘记加新发行股数到分母", "P<sub>AB</sub> 的分母是 N<sub>A</sub> + 新发行股数"],
    ["认为并购一定创造价值", "只有 ΔV &gt; 溢价时收购方股东才获益"],
    ["混淆 Coinsurance 与协同", "Coinsurance 是<b>破产概率下降</b>带来的负债能力提升"],
], [64 * mm, FRAME_W - 64 * mm]))
A(Spacer(1, 9))

A(P("9. Quick Check", "h2"))
A(Spacer(1, 3))
A(P("先独立作答，再核对要点。", "small"))
A(Spacer(1, 4))
MQC = [
    ("A 价值 800（40 股），B 价值 300（20 股），ΔV = 150。B 接受每股 $18 现金。求 NPV。",
     "成本 = 20 × 18 = $360；V<sub>B</sub>+ΔV = 300+150 = $450；NPV = 450 − 360 = <b>+$90</b>。"),
    ("同上，若以 10 股新股支付，求实际成本与 NPV。",
     "V<sub>AB</sub> = 800+300+150 = 1,250；P<sub>AB</sub> = 1,250/(40+10) = $25；"
     "成本 = 10 × 25 = $250；NPV = 450 − 250 = <b>+$200</b>。"),
    ("最高现金报价（每股）是多少？",
     "上限 = V<sub>B</sub> + ΔV = $450；每股 = 450/20 = <b>$22.50</b>。"),
    ("为什么股票收购对收购方而言成本更高？",
     "目标公司股东成为合并后股东，<b>分享协同效应</b>；现金收购则把协同（扣溢价后）留给收购方。"),
    ("Coinsurance Effect 指什么？",
     "合并后现金流相关性下降、破产概率降低，企业可以提高负债、多享受税盾，从而增值。"),
]
for i, (q, a) in enumerate(MQC, 1):
    A(CondPageBreak(80))
    A(vstack([
        [Paragraph(f"<b>Q{i}.</b> {q}", S["qtext"])],
        [Spacer(1, 3)],
        [callout([Paragraph("<b>答：</b>" + a, S["ans"])], ACCENT_L, ACCENT, pad=6)],
    ]))
    A(Spacer(1, 6))

A(Spacer(1, 4))
A(P("10. One-Sentence Exam Keyword", "h2"))
A(Spacer(1, 4))
A(callout([P("“NPV = (VB + ΔV) − cost: never pay more than the target is worth to you.”", "ans"),
           Spacer(1, 3),
           P("协同减溢价 · 股票收购用合并后股价 · 上限是 V<sub>B</sub>+ΔV —— 这三句覆盖并购题得分点。",
             "small")], GREEN_L, GREEN, pad=8))

# ============================================================== 八、Final Revision Priorities
A(PageBreak())
A(band("八、Final Revision Priorities 考前最后冲刺"))
A(Spacer(1, 6))

A(P("1. 公式速查卡（考前 30 分钟看这一页）", "h2"))
A(Spacer(1, 4))
A(dtable(["主题", "必背公式"], [
    ["WACC", "R<sub>WACC</sub> = (S/V)R<sub>S</sub> + (B/V)R<sub>B</sub>(1−T<sub>C</sub>) + (PS/V)R<sub>PS</sub>"],
    ["CAPM / DDM", "R<sub>S</sub> = R<sub>F</sub> + β(MRP)　|　R<sub>S</sub> = Div<sub>1</sub>/P<sub>0</sub> + g"],
    ["发行成本", "f<sub>A</sub> = (S/V)f<sub>S</sub> + (B/V)f<sub>B</sub>　|　募资额 = I/(1 − f<sub>A</sub>)"],
    ["MM I", "无税 V<sub>L</sub> = V<sub>U</sub>　|　有税 V<sub>L</sub> = V<sub>U</sub> + T<sub>C</sub>B"],
    ["MM II", "R<sub>S</sub> = R<sub>0</sub> + (B/S<sub>L</sub>)(1 − T<sub>C</sub>)(R<sub>0</sub> − R<sub>B</sub>)"],
    ["Z-Score", "3.3(EBIT/TA) + 1.2(NWC/TA) + 1.0(Sales/TA) + 0.6(MV eq/BV debt) + 1.4(RE/TA)"],
    ["租赁 NAL", "C<sub>0</sub> − (L(1−T<sub>C</sub>) + D·T<sub>C</sub>) × PVIFA(R<sub>B</sub>(1−T<sub>C</sub>), n)"],
    ["期初付款", "只有租赁项 ×(1 + r)，税盾不变"],
    ["现金收购", "NPV = (V<sub>B</sub> + ΔV) − 现金成本"],
    ["股票收购", "成本 = [V<sub>AB</sub>/(N<sub>A</sub> + x)] × x"],
    ["除息价 / Homemade", "P<sub>ex</sub> = P − Div　|　卖出股数 = 差额 / P<sub>ex</sub>"],
    ["回购 vs 派现", "P/E 相同；回购使 EPS 上升（分母变小）"],
    ["权利发行", "P<sub>ex</sub> = (N·P<sub>old</sub> + P<sub>sub</sub>)/(N+1)；权利价 = (P<sub>old</sub>−P<sub>sub</sub>)/(N+1)"],
    ["可转债", "SBV = 面值/(1+r)<super>n</super>；转换价值 = 比率 × P；期权价值 = 价格 − SBV"],
    ["可赎回债券", "赎回权价值 = 概率加权(不可赎回价 − 赎回价)/1+r"],
], [30 * mm, FRAME_W - 30 * mm]))
A(Spacer(1, 9))

A(P("2. 三类陷阱（每题都可能考）", "h2"))
A(Spacer(1, 4))
A(dtable(["类别", "典型表现", "应对"], [
    ["<b>折现率</b>",
     "租赁用 WACC；NAL 用税前利率；项目风险不同却用公司 WACC",
     "先问「这是什么风险的现金流」，再选利率"],
    ["<b>口径</b>",
     "V<sub>L</sub> 与 S<sub>L</sub> 混用；MV 与 BV 混用；每股价与总价混用；年与半年混用",
     "在草稿上标明每个数字的口径"],
    ["<b>符号/方向</b>",
     "NAL 正负判反；除息日买卖方向搞反；税盾当成收益而非损失；MM II 权重用原始 S",
     "结论写成一句话再验算一次"],
], [24 * mm, FRAME_W - 24 * mm - 52 * mm, 52 * mm]))
A(Spacer(1, 9))

A(P("3. 答题模板（计算题通用）", "h2"))
A(Spacer(1, 4))
A(step_block([
    ("① 列已知并统一口径",
     ["把题目数字抄成一张表：金额、比率、期间、税前/税后"]),
    ("② 写出公式（不带数字）",
     ["先把公式抄下来，确保评分人能对照给分"]),
    ("③ 逐步代入，保留 4 位小数",
     ["中间不要过早四舍五入，最后再按题目要求取整"]),
    ("④ 给结论，并用方框/下划线标出",
     ["「NPV = $32,212 > 0，故应租赁」——结论 + 方向"]),
    ("⑤ 写一句财务解释",
     ["说明经济含义（税盾、风险、价值创造），而非重复数字"]),
], FRAME_W - 16))
A(Spacer(1, 9))

A(P("4. 时间分配建议（以 3 小时考试为例）", "h2"))
A(Spacer(1, 4))
A(dtable(["阶段", "时间", "任务"], [
    ["第 1 遍", "10 分钟", "通读全卷，标记题型与分值，先做最有把握的计算题"],
    ["第 2 遍", "120 分钟", "按「先 P0 计算、后 P1 概念、最后论述」顺序作答"],
    ["第 3 遍", "30 分钟", "补齐所有结论句与解释；检查单位与符号"],
    ["机动", "20 分钟", "复查最易错的折现率与口径问题"],
], [24 * mm, 22 * mm, FRAME_W - 46 * mm]))
A(Spacer(1, 9))

A(P("5. 最后自查清单", "h2"))
A(Spacer(1, 4))
for txt in [
    "WACC：权重用市场价值，债务乘 (1 − T<sub>C</sub>)，优先股不乘 —— 我能不看笔记写出来吗？",
    "MM：有税才有税盾；S<sub>L</sub> = V<sub>L</sub> − B；MM II 权重用 S<sub>L</sub>。",
    "Z-Score：五项系数与区间（1.81 / 2.99）能默写吗？",
    "租赁：折现率是 R<sub>B</sub>(1 − T<sub>C</sub>)；期初付款只调整租赁项。",
    "并购：股票收购成本用合并后股价；上限是 V<sub>B</sub> + ΔV。",
    "股利：P<sub>ex</sub> = P − Div；回购提高 EPS 但不创造价值。",
    "每一道计算题，我都写了「结论 + 财务解释」吗？",
]:
    A(Paragraph(txt, S["body"], bulletText="☐"))
A(Spacer(1, 8))

A(callout([P("<b>考前最后一句话：</b>「先定折现率，再列现金流，最后写解释。」"
              "这三步覆盖本课程绝大多数计算题。", "ans")], GREEN_L, GREEN, pad=8))

Doc("/home/user/claude-code/FIN3004_公司金融复习笔记.pdf").build(story)
print("built")
