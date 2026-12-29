# -*- coding: utf-8 -*-
"""Generate Anta (2020.HK) relative valuation report (.docx)."""
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------------------------------------------------------------------------
# DATA (source: 国信证券 亚玛芬3Q26点评, 2026-11-18 close; 安踏/李宁/特步为Bloomberg一致预期)
# Prices as reported by source (国信: "价格已折人民币"); PE ratios are the relative metric.
# ---------------------------------------------------------------------------
def mn(xs):
    s = sorted(xs); n = len(s)
    if n % 2: return s[n//2]
    return (s[n//2-1] + s[n//2]) / 2.0

peers = {
    "亚玛芬 AS.N":  dict(price=201.56, e25=6.47, e26=8.59, e27=10.64, pe25=31.2, pe26=23.5, pe27=18.9, g26=32.8, g27=23.9, grp="全球品牌"),
    "Nike NKE.N":   dict(price=238.96, e25=14.40, e26=10.53, e27=11.43, pe25=16.6, pe26=22.7, pe27=20.9, g26=-26.9, g27=8.5, grp="全球品牌"),
    "adidas ADS.DY":dict(price=1305.65,e25=54.61, e26=68.51, e27=85.22, pe25=23.9, pe26=19.1, pe27=15.3, g26=25.5, g27=24.4, grp="全球品牌"),
    "Deckers DECK.N":dict(price=596.49,e25=42.19, e26=42.69, e27=49.89, pe25=14.1, pe26=14.0, pe27=12.0, g26=1.2, g27=16.9, grp="全球品牌"),
    "李宁 2331.HK":  dict(price=13.12, e25=1.14, e26=0.89, e27=0.92, pe25=11.5, pe26=14.7, pe27=14.2, g26=-21.9, g27=3.4, grp="中国品牌"),
    "特步 1368.HK":  dict(price=3.13,  e25=0.49, e26=0.42, e27=0.47, pe25=6.4,  pe26=7.5,  pe27=6.6,  g26=-14.3, g27=11.9, grp="中国品牌"),
}
anta = dict(price=69.87, e25=4.86, e26=5.70, e27=5.80, pe25=14.4, pe26=12.3, pe27=12.0, g26=17.3, g27=1.8,
            name="安踏体育 2020.HK", grp="标的")

# Peer PE statistics (exclude subject)
pe25 = [v["pe25"] for v in peers.values()]
pe26 = [v["pe26"] for v in peers.values()]
pe27 = [v["pe27"] for v in peers.values()]

def stats(xs):
    return dict(min=min(xs), max=max(xs), median=mn(xs), mean=sum(xs)/len(xs))

s25, s26, s27 = stats(pe25), stats(pe26), stats(pe27)

# Global brand peers only (ex-Amer? include Amer as premium comp)
global_pe26 = [peers[k]["pe26"] for k in peers if peers[k]["grp"]=="全球品牌"]
global_pe27 = [peers[k]["pe27"] for k in peers if peers[k]["grp"]=="全球品牌"]
china_pe26  = [peers[k]["pe26"] for k in peers if peers[k]["grp"]=="中国品牌"]
# core peers ex-特步 (distressed, negative EPS growth)
core_pe26 = [peers[k]["pe26"] for k in peers if k!="特步 1368.HK"]
core_pe27 = [peers[k]["pe27"] for k in peers if k!="特步 1368.HK"]

def peg(pe, g):
    return "n.m." if g <= 0 else round(pe/g, 2)

# Implied valuation on Anta 2026E EPS (5.70) and 2027E EPS (5.80)
anta_e26, anta_e27 = anta["e26"], anta["e27"]
scenarios = [
    ("保守情景 (同业27E PE中位数)", mn(pe27), anta_e27),
    ("基准情景 (全同业26E PE中位数)", mn(pe26), anta_e26),
    ("基准情景 (全同业26E PE均值)", s26["mean"], anta_e26),
    ("乐观情景 (剔除特步后26E PE中位数)", mn(core_pe26), anta_e26),
    ("乐观情景 (全球品牌26E PE中位数)", mn(global_pe26), anta_e26),
]

# ---------------------------------------------------------------------------
# DOCUMENT
# ---------------------------------------------------------------------------
doc = Document()

# default font (incl. East Asian)
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)

def set_cell_font(cell, bold=False, color=None, size=9.5, align="center"):
    for p in cell.paragraphs:
        p.alignment = {"center":WD_ALIGN_PARAGRAPH.CENTER,"left":WD_ALIGN_PARAGRAPH.LEFT,
                       "right":WD_ALIGN_PARAGRAPH.RIGHT}[align]
        for r in p.runs:
            r.font.bold = bold; r.font.size = Pt(size)
            r.font.name = "Calibri"; r._element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")
            if color: r.font.color.rgb = RGBColor(*color)

def add_heading(text, level=1):
    h = doc.add_heading(level=level)
    run = h.add_run(text)
    run.font.name = "Calibri"; run._element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")
    if level==1: run.font.size = Pt(15); run.font.color.rgb = RGBColor(0x1F,0x39,0x64)
    else: run.font.size = Pt(12.5); run.font.color.rgb = RGBColor(0x2E,0x5A,0x88)
    return h

def para(text, size=10.5, bold=False, italic=False, color=None, align=None, space_after=6):
    p = doc.add_paragraph()
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.bold = bold; r.font.italic = italic; r.font.size = Pt(size)
    r.font.name = "Calibri"; r._element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")
    if color: r.font.color.rgb = RGBColor(*color)
    return p

def bullet(text, size=10.5):
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(text); r.font.size = Pt(size)
    r.font.name = "Calibri"; r._element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")
    return p

# ---- helper to build a table ----
def make_table(headers, rows, col_widths=None, header_bg="1F3964", zebra=True):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i,h in enumerate(headers):
        hdr[i].text = h; set_cell_bg(hdr[i], header_bg); set_cell_font(hdr[i], bold=True, color=(0xFF,0xFF,0xFF), size=9)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci, val in enumerate(row):
            cells[ci].text = str(val)
            set_cell_font(cells[ci], bold=(ci==0), size=9,
                          align="left" if ci==0 else "center")
            if zebra and ri % 2 == 1:
                set_cell_bg(cells[ci], "EEF2F8")
    if col_widths:
        for ci, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[ci].width = Cm(w)
    return t

# ============================ TITLE ============================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
tr = title.add_run("安踏体育（2020.HK）相对估值报告")
tr.font.size = Pt(20); tr.font.bold = True; tr.font.color.rgb = RGBColor(0x1F,0x39,0x64)
tr.font.name = "Calibri"; tr._element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")

sub = doc.add_paragraph(); sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sr = sub.add_run("基于全球及中国运动服饰品牌同业可比公司的标准化相对估值")
sr.font.size = Pt(11.5); sr.font.color.rgb = RGBColor(0x55,0x55,0x55); sr.italic = True
sr.font.name = "Calibri"; sr._element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")

meta = doc.add_paragraph(); meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
mr = meta.add_run("报告日期：2026年12月26日　|　可比数据时点：2026年11月18日收盘（国信证券）")
mr.font.size = Pt(9.5); mr.font.color.rgb = RGBColor(0x77,0x77,0x77)
mr.font.name = "Calibri"; mr._element.rPr.rFonts.set(qn("w:eastAsia"),"Microsoft YaHei")
doc.add_paragraph()

# ============================ 一、摘要 ============================
add_heading("一、估值摘要（Executive Summary）", 1)
para("安踏体育（2020.HK）是全球第三大运动服饰集团（含安踏主品牌、FILA、迪桑特/可隆等），当前股价 "
     f"{anta['price']:.2f} 元，对应 2025A / 2026E / 2027E 市盈率分别为 "
     f"{anta['pe25']:.1f}× / {anta['pe26']:.1f}× / {anta['pe27']:.1f}×。我们选取 6 家全球及中国上市运动品牌同业构建可比公司组，"
     "采用市盈率（P/E）为主、PEG 为辅的相对估值框架，结论如下：", space_after=8)

bullet(f"估值锚：全同业 2026E 市盈率中位数 {s26['median']:.1f}×、均值 {s26['mean']:.1f}×，而安踏仅 {anta['pe26']:.1f}×，"
       f"较同业中位数折价约 {(1-anta['pe26']/s26['median'])*100:.0f}%——安踏是全表中盈利仍正增长却被定价最低的标的之一。")
bullet(f"增长调整后更显低估：安踏 2026E PEG 约 {peg(anta['pe26'],anta['g26'])}，与亚玛芬（{peg(peers['亚玛芬 AS.N']['pe26'],peers['亚玛芬 AS.N']['g26'])}）、"
       f"adidas（{peg(peers['adidas ADS.DY']['pe26'],peers['adidas ADS.DY']['g26'])}）处于同一低档，显著优于李宁、特步（EPS 负增长，PEG 不具参考性）。")
bullet(f"隐含公允价值：以全同业 2026E PE 中位数（{s26['median']:.1f}×）乘以安踏 2026E EPS（{anta_e26:.2f} 元），"
       f"隐含股价约 {s26['median']*anta_e26:.1f} 元，较现价上行约 {(s26['median']*anta_e26/anta['price']-1)*100:.0f}%；"
       f"考虑 2027E 情景隐含约 {mn(pe27)*anta_e27:.1f} 元。合理中枢区间约 85–96 元（+22% 至 +38%）。")
bullet("核心矛盾：市场以 12.3× 的低 PE 实质定价了安踏 2027E EPS 仅 +1.8% 的悲观情形（Puma 权益法摊薄 + 主品牌/FILA 利润率修复待验证）。"
       "若 2027 年 Nike 收缩带来折扣缓解、主品牌流水转正，该预期最易被上修，估值修复弹性最大。")
bullet("下行保护：安踏当前绝对估值仅 12–14×，且净现金约 320 亿元、自由现金流强劲，低估值已提供较厚安全垫；即便维持当前倍数，下行空间有限。")

# ============================ 二、方法与同业选择 ============================
add_heading("二、估值方法与可比公司选择", 1)
para("相对估值（Relative Valuation / Comps）通过对标可比公司的市场倍数，对标的公司进行交叉定价。本报告：", space_after=4)
bullet("主指标：市盈率 P/E（2025A / 2026E / 2027E），最适用于盈利已转正、波动可控的消费品牌股。")
bullet("辅助指标：PEG（P/E ÷ EPS 增速），用于剔除“低 PE 低增长”的价值陷阱，衡量增长调整后的性价比。")
bullet("数据口径：价格与 EPS 取自国信证券亚玛芬 3Q26 点评（2026-11-18 收盘，价格已统一折算），无评级公司 EPS 为 Bloomberg 一致预期；亚玛芬为经调 EPS。")
para("可比公司分为两组，以兼顾全球品牌与中国本土品牌的估值体系差异：", space_after=4)
bullet("全球品牌同业：Nike（NKE.N）、adidas（ADS.DY）、Deckers（DECK.N，含 Hoka/UGG）、亚玛芬（AS.N，含始祖鸟/萨洛蒙/威尔胜，安踏持股 37.63%）。")
bullet("中国品牌同业：李宁（2331.HK）、特步国际（1368.HK）。二者与安踏同处港股、同受本土消费与价格战影响，是分母最直接的对照。")
para("注：亚玛芬为安踏联营公司，存在交叉持股，作同业比较时仅作为高端户外细分赛道估值参照，其溢价不直接计入安踏本体 PE。",
     size=9, italic=True, color=(0x88,0x44,0x44))

# ============================ 三、可比公司估值倍数表 ============================
add_heading("三、可比公司估值倍数表", 1)
headers = ["公司（代码）","股价\n(元)","EPS 25A","EPS 26E","EPS 27E","PE 25A","PE 26E","PE 27E","EPS增速\n26E","EPS增速\n27E"]
rows = []
order = ["亚玛芬 AS.N","Nike NKE.N","adidas ADS.DY","Deckers DECK.N","李宁 2331.HK","特步 1368.HK","安踏体育 2020.HK"]
for k in ["亚玛芬 AS.N","Nike NKE.N","adidas ADS.DY","Deckers DECK.N","李宁 2331.HK","特步 1368.HK"]:
    v=peers[k]
    rows.append([k, f"{v['price']:.2f}", f"{v['e25']:.2f}", f"{v['e26']:.2f}", f"{v['e27']:.2f}",
                 f"{v['pe25']:.1f}", f"{v['pe26']:.1f}", f"{v['pe27']:.1f}",
                 f"{v['g26']:+.1f}%", f"{v['g27']:+.1f}%"])
# subject row
a=anta
rows.append([a["name"], f"{a['price']:.2f}", f"{a['e25']:.2f}", f"{a['e26']:.2f}", f"{a['e27']:.2f}",
             f"{a['pe25']:.1f}", f"{a['pe26']:.1f}", f"{a['pe27']:.1f}",
             f"{a['g26']:+.1f}%", f"{a['g27']:+.1f}%"])
t = make_table(headers, rows,
    col_widths=[3.0,1.3,1.2,1.2,1.2,1.1,1.1,1.1,1.2,1.2])
# highlight subject row + 亚玛芬 row
for idx in (len(rows)-1,):
    for c in t.rows[idx].cells:
        set_cell_bg(c, "FFF2CC"); set_cell_font(c, bold=True, size=9, align="center" if c!=t.rows[idx].cells[0] else "left")
        if c==t.rows[idx].cells[0]: set_cell_font(c, bold=True, size=9, align="left")
para("注：安踏 2026E/2027E EPS 对应 +17.3%/+1.8% 增长；李宁、特步 2026E EPS 为负增长，其 PEG 不适用（n.m.）。",
     size=8.5, italic=True, color=(0x88,0x88,0x88))

# ============================ 四、相对估值分析 ============================
add_heading("四、相对估值分析", 1)

add_heading("4.1　P/E 水平与同业溢价/折价", 2)
para("将安踏与各同业组别的 2026E 前向市盈率比较，量化其相对折价：", space_after=4)
rows2 = [
    ["全同业（6家）", f"{s26['min']:.1f}", f"{s26['max']:.1f}", f"{s26['median']:.1f}", f"{s26['mean']:.1f}", f"{anta['pe26']:.1f}", f"{(1-anta['pe26']/s26['median'])*100:+.0f}%"],
    ["全球品牌（4家）", f"{min(global_pe26):.1f}", f"{max(global_pe26):.1f}", f"{mn(global_pe26):.1f}", f"{sum(global_pe26)/len(global_pe26):.1f}", f"{anta['pe26']:.1f}", f"{(1-anta['pe26']/mn(global_pe26))*100:+.0f}%"],
    ["中国品牌（2家）", f"{min(china_pe26):.1f}", f"{max(china_pe26):.1f}", f"{mn(china_pe26):.1f}", f"{sum(china_pe26)/len(china_pe26):.1f}", f"{anta['pe26']:.1f}", f"{(1-anta['pe26']/mn(china_pe26))*100:+.0f}%"],
    ["剔除特步（5家）", f"{min(core_pe26):.1f}", f"{max(core_pe26):.1f}", f"{mn(core_pe26):.1f}", f"{sum(core_pe26)/len(core_pe26):.1f}", f"{anta['pe26']:.1f}", f"{(1-anta['pe26']/mn(core_pe26))*100:+.0f}%"],
]
t2 = make_table(["可比组别","PE最低","PE最高","PE中位数","PE均值","安踏PE","安踏相对折价"],
    rows2, col_widths=[3.2,1.4,1.4,1.6,1.6,1.4,1.9])
para(f"解读：安踏 2026E {anta['pe26']:.1f}× 低于全同业中位数 {s26['median']:.1f}× 约 "
     f"{(1-anta['pe26']/s26['median'])*100:.0f}%，亦显著低于全球品牌中位数 {mn(global_pe26):.1f}×"
     f"（折价约 {(1-anta['pe26']/mn(global_pe26))*100:.0f}%）。相对中国品牌，安踏略高于李宁/特步中位数 "
     f"{mn(china_pe26):.1f}×，但因安踏 EPS 正增长而二者为负增长，表面上“更贵”实为质量溢价。", space_after=6)

add_heading("4.2　PEG：增长调整后的性价比", 2)
rows3 = []
for k in ["亚玛芬 AS.N","adidas ADS.DY","Deckers DECK.N","安踏体育 2020.HK","Nike NKE.N","李宁 2331.HK","特步 1368.HK"]:
    if k in peers:
        v=peers[k]; g=v['g26']
    else:
        v=a; g=a['g26']
    rows3.append([k, f"{v['pe26']:.1f}", f"{g:+.1f}%", peg(v['pe26'],g) if g>0 else "n.m.",
                  f"{v['pe27']:.1f}", f"{v['g27']:+.1f}%", peg(v['pe27'],v['g27']) if v['g27']>0 else "n.m."])
t3 = make_table(["公司","26E PE","26E增速","PEG(26E)","27E PE","27E增速","PEG(27E)"],
    rows3, col_widths=[3.0,1.4,1.6,1.6,1.4,1.6,1.6])
for idx in (3,):
    for c in t3.rows[idx].cells:
        set_cell_bg(c, "FFF2CC"); set_cell_font(c, bold=True, size=9, align="center" if c!=t3.rows[idx].cells[0] else "left")
para(f"解读：安踏 26E PEG ≈ {peg(anta['pe26'],anta['g26'])}，与亚玛芬（{peg(peers['亚玛芬 AS.N']['pe26'],peers['亚玛芬 AS.N']['g26'])}）、"
     f"adidas（{peg(peers['adidas ADS.DY']['pe26'],peers['adidas ADS.DY']['g26'])}）同处低档，说明其低 PE 由真实盈利增长支撑，"
     "而非价值陷阱。李宁、特步因 EPS 下滑 PEG 失效，Deckers 因增速仅 +1.2% 而 PEG 偏高。", space_after=6)

add_heading("4.3　关键对照：Nike 与 adidas", 2)
bullet(f"Nike（{peers['Nike NKE.N']['pe26']:.1f}×，2026E EPS -26.9%）：典型的“贵而弱”——市场在为其 2027 年后的复苏预付。安踏与 Nike 的 PE 差 "
       f"（{anta['pe26']:.1f}× vs {peers['Nike NKE.N']['pe26']:.1f}×）隐含市场认为 Nike 收缩的份额不会大比例流向安踏，这是需用 2027 年流水/折扣数据证伪的关键分歧。")
bullet(f"adidas（{peers['adidas ADS.DY']['pe26']:.1f}×，EPS 两年 +25%/+24%）：性价比标杆，证明市场愿为“走出调整期 + 双位数增长”付费。"
       f"若安踏 2027 年交出类似轨迹，估值中枢有向 15–19× 靠拢空间。")

# ============================ 五、隐含估值区间 ============================
add_heading("五、隐含估值区间（Implied Valuation）", 1)
para("将各同业倍数应用于安踏自身 EPS，得隐含股价。出于稳健，分别给出 2026E 与 2027E 两个盈利基准；"
     "安踏当前价 69.87 元作为参照。", space_after=4)
rows4 = [["情景","倍数基准","应用PE","安踏EPS","隐含股价(元)","较现价"]]
for name, pe, eps in scenarios:
    imp = pe*eps
    rows4.append([name, "26E" if eps==anta_e26 else "27E", f"{pe:.1f}×", f"{eps:.2f}",
                  f"{imp:.1f}", f"{(imp/anta['price']-1)*100:+.0f}%"])
rows4.append(["当前市场价","—","12.3×",f"{anta_e26:.2f}",f"{anta['price']:.2f}","—"])
t4 = make_table(rows4[0], rows4[1:], col_widths=[5.0,1.4,1.4,1.4,2.0,1.6])
for c in t4.rows[-1].cells:
    set_cell_bg(c, "E2EFDA"); set_cell_font(c, bold=True, size=9, align="center" if c!=t4.rows[-1].cells[0] else "left")
para("结论：以全同业 2026E PE 中位数/均值（约 16.9×）为锚，安踏合理隐含价值约 96 元（+38%）；以 2027E 同业中位数（14.8×）"
     "为锚约 86 元（+22%）。综合给出合理中枢区间 85–96 元。乐观情景（对标全球品牌中位数 20.9×）隐含约 119 元（+70%），"
     "需 2027 年利润率显著修复兑现；保守情景下即便维持 12–13×，下行亦有限（现价已处该区间）。", space_after=6)

# ============================ 六、结论与风险 ============================
add_heading("六、结论与风险提示", 1)
para("结论：", bold=True, space_after=2)
bullet("安踏当前 12.3× 2026E PE 定价的是“2027E EPS 仅 +1.8%”的悲观情形，相对全同业存在约 27% 的估值折价，且 PEG 处于可比组最低档，赔率偏向多头。")
bullet("合理隐含价值中枢约 85–96 元（较现价 +22% 至 +38%），若 2027 年折扣战缓和、主品牌流水转正，估值与盈利具备双击条件。")
bullet("下行保护较厚：绝对估值仅 12–14×，叠加约 320 亿元净现金与强劲自由现金流，即便预期落空，低估值亦提供安全垫。")

para("主要风险：", bold=True, space_after=2)
bullet("价值陷阱风险：若 Puma 权益法亏损超预期或价格战延续，2027E EPS 下修，则当前低 PE 实为“低盈利”的镜像。")
bullet("时间点分歧：中金认为 2027 年 1 月 Nike 收权后折扣边际缓解，Bloomberg 则认为清仓压力到 2H27 才缓解；缓解时点决定上半年主品牌流水能否转正（估值上修触发器）。")
bullet("FILA 库存：库销比 3Q26 升至接近 6 个月（头部最高），若 4Q 未回落，2027 年初或被迫加深折扣，拖累集团毛利率。")
bullet("其他品牌降速：迪桑特/可隆增速已从 65–70% 降至 25–30%，2027 年大概率继续下台阶，集团增长对高增引擎的依赖度上升。")
bullet("宏观需求：2026 年 11 月服装鞋帽社零仅 +0.8%，若 2027 年以旧换新补贴退坡挤占可选消费，大众价格带首当其冲。")

# ============================ 来源与免责 ============================
doc.add_paragraph()
add_heading("数据来源与免责声明", 1)
para("数据来源：国信证券《亚玛芬三季度收入利润表现均超预期，管理层再次上调全年指引》（2026-11-18，可比表）；"
     "中金公司《2027年度展望｜纺织服装珠宝》（2026-12-24）；工银国际《Consumer RSV in Nov.26 Review》（2026-12-15）；"
     "Bloomberg Intelligence 线上交易数据汇编（2026-02 至 11 月）。价格与 EPS 口径以国信证券可比表为准，亚玛芬为经调 EPS。",
     size=9, color=(0x66,0x66,0x66))
para("免责声明：本报告仅为基于公开数据的相对估值演练，不构成任何投资建议或要约。跨市场（美股/港股/欧股）价格折算差异未做精确调整，"
     "隐含股价仅作倍数敏感性参考；EPS 为一致预期，存在下修风险。投资者应独立判断并自担风险。",
     size=9, color=(0x66,0x66,0x66))

out = "/home/user/claude-code/安踏体育相对估值报告.docx"
doc.save(out)
print("SAVED:", out)
print("Peer 26E PE -> min %.1f max %.1f median %.2f mean %.2f" % (s26['min'],s26['max'],s26['median'],s26['mean']))
print("Peer 27E PE -> median %.2f mean %.2f" % (mn(pe27), s27['mean']))
for name, pe, eps in scenarios:
    print(f"  {name}: PE {pe:.1f} x EPS {eps:.2f} = {pe*eps:.1f}  ({(pe*eps/anta['price']-1)*100:+.0f}%)")
