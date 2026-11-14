#!/usr/bin/env python3
"""Build the 3-slide Relink deck in a Cathay Pacific colour theme (jade / slate / sand).

    python build_deck.py            # writes Relink-E097.pptx (+ preview PNGs if fonts are found)

Page designs follow three report-style references:
  slide 1  sky backdrop, two text blocks joined by a centre line, tagged entries, slogan between glows
  slide 2  "portfolio" diagram: linked header chips, tinted module panel, outlined side boxes, step tiles
  slide 3  overview table: grouped banners, colour-barred columns with photos, row labels, doughnut charts

All wording lives in content.json. Any string that starts with 〔 is an unfilled placeholder
and is drawn in grey (white on dark fills), so it is obvious what is missing.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from deckkit import Deck, H, TMP, W, is_ph

HERE = Path(__file__).resolve().parent
OUT = HERE / "Relink-E097.pptx"

CX, CW = 0.70, 11.93      # content column
CR = CX + CW

# ---- palette: jade #005D63 is Cathay's brand colour; the rest are supporting tones ----------
JADE = "005D63"
JADE_DARK = "00474C"
JADE_MID = "3F8583"
GOLD = "9A7B3C"
STEEL = "4C6272"
SLATE = "2D2D2D"
TEXT = "454545"
GREY = "6B6B6B"
LINE = "C9C2B2"
BAR = "BDB5A3"
SAND = "E9E3D3"
SAND_LIGHT = "F6F0E2"
MIST = "E1EDEB"
COOL = "E4EAF0"
LEAF = "EAF1E2"
PALE = "F7F5F0"
WHITE = "FFFFFF"
CATS = [JADE, JADE_MID, GOLD, STEEL]      # category colours for tags, columns and charts


# =============================================================================
# shared page furniture
# =============================================================================
def header(d, c, idx):
    m = c["meta"]
    d.text(CR - 6.6, 0.24, 6.2, 0.24, f'{m["code"]} {m["name"]}   |   {idx + 1}. {c["sections"][idx]}',
           size=9, color=GREY, align="r", anchor="m", ls=13)
    d.text(CR - 0.32, 0.20, 0.32, 0.32, str(idx + 1), size=13, color=SLATE, align="r", anchor="m", ls=18)


def page_title(d, x, text, w=5.0):
    d.text(x, 0.50, w, 0.58, text, size=30, color=JADE, font="light", anchor="m", ls=40)


def bullet_heading(d, x, y, text, w=3.0):
    d.dot(x + 0.06, y + 0.12, 0.12, JADE)
    d.text(x + 0.22, y, w, 0.24, text, size=12, bold=True, color=SLATE, anchor="m", ls=16)


def pill(d, x, y, w, h, text, fill, size=10):
    d.rect(x, y, w, h, fill=fill, radius=h / 2)
    d.text(x, y, w, h, text, size=size, bold=True, color=WHITE, align="c", anchor="m", ls=size + 3, ph=False)


# =============================================================================
# slide 1 - The Headline & The Problem (sky backdrop)
# =============================================================================
GLOW_X, GLOW_Y, GLOW_R = (1.85, 11.48), 6.12, 0.98


def sky_background():
    """Sky photo with a soft white veil over the text area and two glows for the bottom call-outs."""
    src = Image.open(HERE / "assets" / "sky.jpg").convert("RGB").resize((1920, 1080), Image.LANCZOS)
    w, h = src.size
    white = Image.new("RGB", src.size, "white")
    veil = Image.new("L", src.size, 0)
    vd = ImageDraw.Draw(veil)
    for yy in range(h):
        t = yy / h
        a = 95 if t < 0.55 else max(0.0, 95 * (1 - (t - 0.55) / 0.25))
        vd.line([(0, yy), (w, yy)], fill=int(a))
    src = Image.composite(white, src, veil)
    glow = Image.new("L", src.size, 0)
    gd = ImageDraw.Draw(glow)
    k = w / W
    for gx in GLOW_X:
        gd.ellipse([(gx - GLOW_R) * k, (GLOW_Y - GLOW_R) * k, (gx + GLOW_R) * k, (GLOW_Y + GLOW_R) * k], fill=240)
    src = Image.composite(white, src, glow.filter(ImageFilter.GaussianBlur(24)))
    out = TMP / "sky_background.jpg"
    src.save(out, quality=88)
    return out


def slide1(d, c):
    s = c["slide1"]
    d.new_slide()
    d.image(sky_background(), 0, 0, W, H, name="Sky background")
    header(d, c, 0)

    gx = W / 2                                   # centre line both blocks hang from
    d.line(gx, 0, gx, 4.85, WHITE, lw=2.5)

    # left block: the headline
    d.text(CX, 0.78, 3.0, 0.52, "The Headline", size=28, color=SLATE, font="light", anchor="m", ls=38)
    d.line(3.48, 1.06, gx, 1.06, SLATE)
    d.dot(gx, 1.06, 0.085, SLATE)
    d.text(CX, 1.44, 5.55, 1.56, s["headline"], size=26, bold=True, color=JADE_DARK, ls=37, name="Headline")
    d.text(CX, 3.10, 5.55, 0.62, s["subline"], size=14, color=SLATE, ls=21, name="Subline")
    px = CX
    for i, kw in enumerate(s["keywords"][:3]):
        pill(d, px, 3.96, 1.50, 0.30, kw, CATS[i], size=10.5)
        px += 1.65

    # right block: the problem, hung a little lower
    rx = 7.15
    d.dot(gx, 1.56, 0.085, SLATE)
    d.line(gx, 1.56, rx - 0.10, 1.56, SLATE)
    d.text(rx, 1.30, 3.2, 0.52, "The Problem", size=28, color=SLATE, font="light", anchor="m", ls=38)
    d.text(rx, 1.90, CR - rx, 0.55, s["problem_lead"], size=13, bold=True, color=SLATE, ls=19, name="Problem lead")
    y = 2.56
    for i, pr in enumerate(s["problems"][:3]):
        pill(d, rx, y + 0.02, 1.20, 0.26, pr["tag"], CATS[i])
        d.text(rx + 1.36, y, CR - rx - 1.36, 0.30, pr["title"], size=13, bold=True, color=SLATE, anchor="m", ls=18)
        d.text(rx + 1.36, y + 0.31, CR - rx - 1.36, 0.48, pr["body"], size=11.5, color=TEXT, ls=17)
        y += 0.76

    # bottom: who / how much in the glows, the consequence between them
    for gxi, circ in zip(GLOW_X, s["circles"][:2]):
        d.text(gxi - 0.85, GLOW_Y - 0.50, 1.70, 0.28, circ["label"], size=12, color=SLATE, align="c", anchor="m", ls=17)
        d.text(gxi - 0.85, GLOW_Y - 0.20, 1.70, 0.50, circ["value"], size=22, bold=True, color=JADE_DARK,
               align="c", anchor="m", ls=30)
    d.text(3.10, 5.02, W - 6.20, 0.94, s["impact"], size=24, color=JADE, font="light", align="c", anchor="m",
           ls=33, name="Impact")


# =============================================================================
# slide 2 - The Solution & The Demo (portfolio diagram)
# =============================================================================
def slide2(d, c):
    s = c["slide2"]
    mp = s["map"]
    d.new_slide()
    header(d, c, 1)
    lx, lr, rx = CX, 8.20, 8.75
    page_title(d, lx, "The Solution")
    page_title(d, rx, "The Demo", w=CR - rx)
    d.line(8.475, 0.62, 8.475, 6.95, LINE)
    d.text(lx, 1.20, lr - lx, 0.80, s["solution_lead"], size=12.5, color=TEXT, ls=19, name="Solution lead")
    d.text(rx, 1.20, CR - rx, 0.80, s["demo_lead"], size=12.5, color=TEXT, ls=19, name="Demo lead")

    # ---- solution map ---------------------------------------------------------
    bullet_heading(d, lx, 2.14, s["map_title"])
    chips = [(0.70, 2.20), (2.28, 5.35)]
    box_a, box_b = (5.62, 6.82), (6.94, 8.20)
    py0, py1 = 3.38, 6.45

    # connector: one line, a drop with a dot onto every linked part
    ly = 2.72
    drops = [sum(chips[0]) / 2, sum(chips[1]) / 2, sum(box_a) / 2, sum(box_b) / 2]
    d.line(drops[0], ly, drops[-1], ly, JADE, lw=1.0)
    for dx in drops:
        d.line(dx, ly, dx, 2.93, JADE, lw=1.0)
        d.dot(dx, 2.93, 0.085, JADE)
    lcx = (drops[1] + drops[2]) / 2
    d.rect(lcx - 0.95, ly - 0.13, 1.90, 0.26, fill=WHITE)
    d.text(lcx - 0.95, ly - 0.13, 1.90, 0.26, mp["link_label"], size=10.5, bold=True, color=JADE, align="c",
           anchor="m", ls=14)

    for (x0, x1), label in zip(chips, mp["scopes"][:2]):
        d.rect(x0, 3.02, x1 - x0, 0.28, fill=SAND)
        d.text(x0, 3.02, x1 - x0, 0.28, label, size=11, bold=True, color=SLATE, align="c", anchor="m", ls=15)
    for (x0, x1), key in ((box_a, "outputs"), (box_b, "reach")):
        d.text(x0 - 0.04, 3.00, x1 - x0 + 0.08, 0.32, mp[key]["title"], size=10.5, bold=True, color=JADE,
               align="c", anchor="m", ls=14)

    # tinted panel: one core capability above three supporting modules
    d.rect(0.70, py0, 4.65, py1 - py0, fill=PALE, name="Solution panel")
    core_y1 = 4.93
    d.rect(0.70, py0, 4.10, core_y1 - py0, fill=MIST)
    core = mp["core"]
    d.text(0.80, py0 + 0.12, 3.90, 0.24, core["tag"], size=11, color=TEXT, align="c", anchor="m", ls=15)
    d.text(0.80, py0 + 0.42, 3.90, 0.52, core["name"], size=22, bold=True, color=JADE, align="c", anchor="m", ls=30,
           name="Core module")
    d.text(0.90, py0 + 1.00, 3.70, 0.42, core["note"], size=10.5, color=GREY, align="c", ls=15)
    tiles = [(0.70, 2.20, SAND_LIGHT), (2.20, 3.50, COOL), (3.50, 4.80, LEAF)]
    for (x0, x1, tint), mod in zip(tiles, mp["modules"][:3]):
        d.rect(x0, core_y1, x1 - x0, py1 - core_y1, fill=tint)
        d.text(x0 + 0.08, core_y1 + 0.12, x1 - x0 - 0.16, 0.22, mod["tag"], size=10, color=TEXT, align="c",
               anchor="m", ls=14)
        d.text(x0 + 0.08, core_y1 + 0.38, x1 - x0 - 0.16, 0.52, mod["name"], size=13, bold=True, color=SLATE,
               align="c", anchor="m", ls=18)
        d.text(x0 + 0.08, core_y1 + 0.96, x1 - x0 - 0.16, 0.42, mod["note"], size=10, color=GREY, align="c", ls=14.5)
    d.rect(4.92, py0 + 0.14, 0.31, py1 - py0 - 0.28, fill=JADE_MID, name="Principle strip")
    d.text(4.92, py0 + 0.14, 0.31, py1 - py0 - 0.28, mp["principle"], size=10.5, bold=True, color=WHITE, align="c",
           anchor="m", ls=15, ph=False, vert=True)

    d.line(0.70, 6.68, 4.80, 6.68, SLATE, arrow="both")
    ax = mp["axis"]
    d.text(0.70, 6.74, 1.2, 0.22, ax[0], size=10, color=SLATE, anchor="m", ls=14)
    d.text(0.70, 6.74, 4.10, 0.22, ax[1], size=10, color=SLATE, align="c", anchor="m", ls=14)
    d.text(3.60, 6.74, 1.2, 0.22, ax[2], size=10, color=SLATE, align="r", anchor="m", ls=14)

    # outlined side boxes: what comes out, and how far it reaches
    (ax0, ax1), (bx0, bx1) = box_a, box_b
    d.rect(ax0, py0, ax1 - ax0, py1 - py0, line=JADE)
    iy = py0 + 0.24
    for item in mp["outputs"]["items"][:4]:
        d.rect(ax0 + 0.12, iy, ax1 - ax0 - 0.24, 0.52, fill=MIST, radius=0.07)
        d.text(ax0 + 0.16, iy, ax1 - ax0 - 0.32, 0.52, item, size=10, color=SLATE, align="c", anchor="m", ls=14)
        iy += 0.69
    d.rect(bx0, py0, bx1 - bx0, py1 - py0, line=JADE)
    d.text(bx0, 4.36, bx1 - bx0, 0.60, mp["reach"]["value"], size=21, bold=True, color=SLATE, align="c",
           anchor="m", ls=30, name="Reach value")
    d.text(bx0 + 0.10, 5.00, bx1 - bx0 - 0.20, 0.62, mp["reach"]["caption"], size=10, color=GREY, align="c", ls=14.5)

    # ---- demo -----------------------------------------------------------------
    tw = (CR - rx - 0.20) / 2
    for i, st in enumerate(s["demo_steps"][:4]):
        x = rx + (i % 2) * (tw + 0.20)
        y = 2.14 + (i // 2) * 1.14
        d.rect(x, y, tw, 0.30, fill=STEEL)
        d.text(x + 0.05, y, tw - 0.10, 0.30, f'{i + 1:02d}   {st["title"]}', size=10.5, bold=True, color=WHITE,
               align="c", anchor="m", ls=14, ph=False)
        d.rect(x, y + 0.30, tw, 0.70, line=LINE)
        d.text(x + 0.10, y + 0.30, tw - 0.20, 0.70, st["body"], size=10.5, color=TEXT, align="c", anchor="m", ls=15)

    bullet_heading(d, rx, 4.50, s["demo_title"], w=1.5)
    d.text(rx + 1.75, 4.50, CR - rx - 1.75, 0.24, [[("▶  ", {"color": JADE, "bold": True}), (s["demo_link"], {})]],
           size=10, color=TEXT, align="r", anchor="m", ls=14, name="Demo link")
    fy, fh, fw = 4.86, 2.09, CR - rx
    if s.get("demo_image") and (HERE / s["demo_image"]).exists():
        d.rect(rx, fy, fw, fh, fill=PALE, line=LINE)
        im = Image.open(HERE / s["demo_image"])
        r = min((fw - 0.1) / im.width, (fh - 0.1) / im.height)
        iw, ih = im.width * r, im.height * r
        d.image(HERE / s["demo_image"], rx + (fw - iw) / 2, fy + (fh - ih) / 2, iw, ih, name="Demo screenshot")
    else:
        d.rect(rx, fy, fw, fh, fill=PALE, line=BAR, dash=True, name="Demo screenshot frame")
        d.text(rx + 0.3, fy, fw - 0.6, fh, s["demo_image_hint"], size=11, color=GREY, align="c", anchor="m", ls=17)


# =============================================================================
# slide 3 - Benefits (overview table)
# =============================================================================
def slide3(d, c):
    s = c["slide3"]
    d.new_slide()
    header(d, c, 2)
    page_title(d, CX, "Benefits")

    n = 4
    x0 = 1.95
    cw = (CR - x0) / n

    # group banners over the columns they cover
    by, bh, col = 1.24, 0.40, 0
    for g in s["groups"]:
        span = g.get("span", 2)
        gx0 = x0 + col * cw + (0.05 if col else 0)
        gx1 = x0 + (col + span) * cw - (0.05 if col + span < n else 0)
        d.rect(gx0, by, gx1 - gx0, bh, line=JADE)
        d.rect(gx0 + 0.06, by + 0.06, 1.45, bh - 0.12, fill=JADE)
        d.text(gx0 + 0.06, by + 0.06, 1.45, bh - 0.12, g["label"], size=11, bold=True, color=WHITE, align="c",
               anchor="m", ls=15, spc=1.0, ph=False)
        d.text(gx0 + 1.60, by, gx1 - gx0 - 1.70, bh, g["tagline"], size=11.5, color=SLATE, align="c", anchor="m", ls=16)
        col += span

    ty, y_photo, photo_h = 1.84, 2.34, 0.98
    r1, r2, r3, r_end = 3.42, 4.27, 5.12, 6.55
    for yy in (r1, r2, r3, r_end):
        d.line(CX, yy, CR, yy, LINE)
    for i in range(n + 1):
        d.line(x0 + i * cw, ty, x0 + i * cw, r_end, LINE)
    for (ya, yb), label in zip(((r1, r2), (r2, r3), (r3, r_end)), s["rows"]):
        d.rect(CX, ya + 0.05, 0.07, yb - ya - 0.10, fill=BAR)
        d.text(CX + 0.17, ya + 0.10, x0 - CX - 0.25, 0.50, label, size=11, bold=True, color=SLATE, ls=15.5)

    for i, b in enumerate(s["benefits"][:n]):
        x, a = x0 + i * cw, CATS[i]
        ix, iw = x + 0.12, cw - 0.24
        d.rect(x + 0.04, ty, cw - 0.08, 0.07, fill=a)
        d.text(ix, ty + 0.11, iw, 0.34, b["title"], size=14, color=SLATE, align="c", anchor="m", ls=19)
        img = HERE / b["image"] if b.get("image") else None
        if img and img.exists():
            d.image(img, ix, y_photo, iw, photo_h, focus=tuple(b.get("focus", (0.5, 0.5))), radius=0.06,
                    name=f"Photo {i + 1}")
        else:
            d.rect(ix, y_photo, iw, photo_h, fill=PALE, line=BAR, dash=True)
            d.text(ix, y_photo, iw, photo_h, "〔待插入〕图片", size=10, color=GREY, align="c", anchor="m", ls=14)
        d.text(ix, r1 + 0.08, iw, 0.70, b["what"], size=11, color=TEXT, ls=16.5)
        points = [[("・", {"color": a, "bold": True}), (p, {})] for p in b.get("points", [])[:3]]
        if points:
            d.text(ix, r2 + 0.08, iw, 0.70, points, size=11, color=TEXT, ls=16.5)

        dd = 1.22
        dx, dy = x + (cw - dd) / 2, r3 + 0.10
        d.donut(dx, dy, dd, b.get("percent"), a, name=f"Metric chart {i + 1}")
        d.text(dx + 0.15, dy + 0.29, dd - 0.30, 0.17, b["metric_label"], size=8, color=GREY, align="c", anchor="m", ls=11)
        d.text(dx + 0.15, dy + 0.46, dd - 0.30, 0.30, b["metric"], size=15, bold=True, color=SLATE, align="c",
               anchor="m", ls=21, name=f"Metric {i + 1}")
        if b.get("metric_note"):
            d.text(dx + 0.15, dy + 0.76, dd - 0.30, 0.17, b["metric_note"], size=8, color=GREY, align="c",
                   anchor="m", ls=11)

    cy, chh = 6.70, 0.38
    d.rect(CX, cy, CW, chh, line=JADE, name="Bottom line")
    d.rect(CX + 0.06, cy + 0.06, 1.45, chh - 0.12, fill=JADE)
    d.text(CX + 0.06, cy + 0.06, 1.45, chh - 0.12, s["closing_label"], size=10, bold=True, color=WHITE, align="c",
           anchor="m", ls=14, spc=1.0, ph=False)
    d.text(CX + 1.65, cy, CW - 1.80, chh, s["closing"], size=12.5, bold=True, color=SLATE, align="c", anchor="m",
           ls=17, name="Closing")


def _walk(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v)
    else:
        yield o


def main():
    content = json.loads((HERE / "content.json").read_text(encoding="utf-8"))
    d = Deck()
    slide1(d, content)
    slide2(d, content)
    slide3(d, content)
    ok = d.save(OUT, HERE / "preview")
    todo = sum(1 for v in _walk(content) if is_ph(v))
    if todo:
        print(f"note: {todo} placeholder strings in content.json are still unfilled")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
