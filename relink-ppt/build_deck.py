#!/usr/bin/env python3
"""Build the 3-slide Relink deck in a Cathay Pacific colour theme (jade / slate / sand).

    python build_deck.py            # writes Relink-E097-v2.pptx (+ preview PNGs if fonts are found)

Page designs follow three report-style references:
  slide 1  sky backdrop; two blocks hung from a centre line, each with a heading, bold summary, tagged
           entries and numbered thumbnails; slogan between two glows above the aircraft
  slide 2  text columns over a "portfolio" diagram: linked header chips, blended module panel, two axes,
           outlined side boxes; header tiles and a screenshot frame on the right
  slide 3  overview table: grouped banners, colour-barred columns with photos, row labels, doughnut
           charts and a chip row

All wording lives in content.json. Any string that starts with 〔 is an unfilled placeholder
and is drawn in grey (white on dark fills), so it is obvious what is missing.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from deckkit import Deck, H, TMP, W, is_ph

HERE = Path(__file__).resolve().parent
OUT = HERE / "Relink-E097-v2.pptx"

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
CLAY = "A8664A"
CATS = [JADE, JADE_MID, GOLD, STEEL, CLAY]      # category colours for tags, columns and charts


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
# slide 1 - The Headline & The Problem (sky backdrop, two "chapter" blocks)
# =============================================================================
GLOW_X, GLOW_Y, GLOW_R = (1.85, 11.48), 6.12, 0.98


def sky_background():
    """Sky photo with a light veil over the text area and two glows for the bottom call-outs."""
    src = Image.open(HERE / "assets" / "sky.jpg").convert("RGB").resize((1920, 1080), Image.LANCZOS)
    w, h = src.size
    white = Image.new("RGB", src.size, "white")
    veil = Image.new("L", src.size, 0)
    vd = ImageDraw.Draw(veil)
    for yy in range(h):
        t = yy / h
        a = 62 if t < 0.60 else max(0.0, 62 * (1 - (t - 0.60) / 0.22))
        vd.line([(0, yy), (w, yy)], fill=int(a))
    src = Image.composite(white, src, veil)
    glow = Image.new("L", src.size, 0)
    gd = ImageDraw.Draw(glow)
    k = w / W
    for gx in GLOW_X:
        gd.ellipse([(gx - GLOW_R) * k, (GLOW_Y - GLOW_R) * k, (gx + GLOW_R) * k, (GLOW_Y + GLOW_R) * k], fill=245)
    src = Image.composite(white, src, glow.filter(ImageFilter.GaussianBlur(24)))
    out = TMP / "sky_background.jpg"
    src.save(out, quality=88)
    return out


def story_block(d, x, w, y, title, summary, sum_size, sum_ls, sum_h, sum_color, entries, thumbs, thumb_h, first_no):
    """Heading, bold summary, tagged entry list and a row of numbered thumbnails."""
    d.text(x, y, 3.3, 0.52, title, size=28, color=SLATE, font="light", anchor="m", ls=38)
    sy = y + 0.62
    d.text(x, sy, w, sum_h, summary, size=sum_size, bold=True, color=sum_color, ls=sum_ls)

    ey = sy + sum_h + 0.12
    key_w = 0.40 if any(e.get("key") for e in entries) else 0.0
    for i, e in enumerate(entries):
        ry = ey + i * 0.29
        if e.get("tag"):
            pill(d, x, ry + 0.02, 1.10, 0.21, e["tag"], CATS[i % len(CATS)], size=8.5)
        if e.get("key"):
            d.text(x + 1.22, ry, key_w, 0.25, e["key"], size=10.5, bold=True, color=SLATE, anchor="m", ls=14)
        tx = x + 1.22 + key_w
        d.text(tx, ry, x + w - tx, 0.25, e["text"], size=10.5, color=SLATE, anchor="m", ls=14)

    ty = ey + len(entries) * 0.29 + 0.13
    gap = 0.10
    tw = (w - gap * (len(thumbs) - 1)) / len(thumbs)
    for i, th in enumerate(thumbs):
        tx = x + i * (tw + gap)
        d.image(HERE / th["image"], tx, ty, tw, thumb_h, focus=tuple(th.get("focus", (0.5, 0.5))),
                name=f"Thumb {first_no + i}")
        d.dot(tx + tw - 0.14, ty + thumb_h - 0.14, 0.18, SLATE)
        d.text(tx + tw - 0.23, ty + thumb_h - 0.23, 0.18, 0.18, str(first_no + i), size=7.5, bold=True, color=WHITE,
               align="c", anchor="m", ls=10)
        if th.get("caption"):
            d.text(tx, ty + thumb_h + 0.04, tw, 0.30, th["caption"], size=7.5, color=SLATE, ls=10.5)
    return ty + thumb_h


def slide1(d, c):
    s = c["slide1"]
    d.new_slide()
    d.image(sky_background(), 0, 0, W, H, name="Sky background")
    header(d, c, 0)

    gx = W / 2                                   # centre line both blocks hang from
    d.line(gx, 0, gx, 4.95, WHITE, lw=2.5)

    ly = 0.72
    d.line(3.48, ly + 0.30, gx, ly + 0.30, SLATE)
    d.dot(gx, ly + 0.30, 0.085, SLATE)
    story_block(d, CX, 5.55, ly, "The Headline", s["headline"], 19, 27, 0.76, JADE_DARK,
                s["headline_points"][:4], s["headline_thumbs"][:4], 0.86, 1)

    rx, ry = 7.15, 1.16                          # the right block hangs a little lower
    d.dot(gx, ry + 0.28, 0.085, SLATE)
    d.line(gx, ry + 0.28, rx - 0.10, ry + 0.28, SLATE)
    story_block(d, rx, CR - rx, ry, "The Problem", s["problem_lead"], 12.5, 18.5, 0.78, SLATE,
                s["problems"][:4], s["problem_thumbs"][:3], 0.92, len(s["headline_thumbs"][:4]) + 1)

    # bottom: who / how much in the glows, the consequence between them
    for gxi, circ in zip(GLOW_X, s["circles"][:2]):
        d.text(gxi - 0.85, GLOW_Y - 0.52, 1.70, 0.28, circ["label"], size=12, color=SLATE, align="c", anchor="m", ls=17)
        d.text(gxi - 0.85, GLOW_Y - 0.22, 1.70, 0.50, circ["value"], size=22, bold=True, color=JADE_DARK,
               align="c", anchor="m", ls=30)
        if circ.get("note"):
            d.text(gxi - 0.85, GLOW_Y + 0.28, 1.70, 0.26, circ["note"], size=11, color=SLATE, align="c", anchor="m", ls=15)
    d.text(3.10, 5.04, W - 6.20, 0.94, s["impact"], size=25, color=JADE, font="light", align="c", anchor="m",
           ls=33, name="Impact")


# =============================================================================
# slide 2 - The Solution & The Demo (portfolio diagram)
# =============================================================================
def panel_gradient(w_in, h_in, split_y, splits_x):
    """Soft blended tints: one zone above, three below (cf. the gradient matrix in the reference)."""
    k = 150
    w, h = int(w_in * k), int(h_in * k)
    pad = 60
    im = Image.new("RGB", (w + 2 * pad, h + 2 * pad), "#DCEBE8")
    dr = ImageDraw.Draw(im)
    ys = pad + int(split_y * k)
    xs = [0] + [pad + int(v * k) for v in splits_x] + [w + 2 * pad]
    for (xa, xb), col in zip(zip(xs, xs[1:]), ("#F7E8CB", "#DAE5F3", "#E2F0D6")):
        dr.rectangle([xa, ys, xb, h + 2 * pad], fill=col)
    im = im.filter(ImageFilter.GaussianBlur(30)).crop((pad, pad, pad + w, pad + h))
    out = TMP / "panel_gradient.png"
    im.save(out)
    return out


def slide2(d, c):
    s = c["slide2"]
    mp = s["map"]
    d.new_slide()
    header(d, c, 1)
    lx, lr, rx = CX, 8.20, 8.75
    page_title(d, lx, "The Solution")
    page_title(d, rx, "The Demo", w=CR - rx)
    d.line(8.475, 0.62, 8.475, 6.95, LINE)

    # text columns across the top
    colw = (lr - lx - 0.30) / 2
    for i, col in enumerate(s["solution_cols"][:2]):
        x = lx + i * (colw + 0.30)
        d.text(x, 1.20, colw, 0.22, col["label"], size=11, bold=True, color=JADE, anchor="m", ls=15)
        d.text(x, 1.45, colw, 0.70, col["text"], size=11, color=TEXT, ls=16.5)
    d.text(rx, 1.20, CR - rx, 0.95, s["demo_lead"], size=11, color=TEXT, ls=16.5, name="Demo lead")

    # ---- solution map ---------------------------------------------------------
    bullet_heading(d, lx, 2.26, s["map_title"])
    chips = [(0.70, 2.10), (2.18, 5.05)]
    box_a, box_b = (5.78, 6.90), (6.98, 8.20)
    py0, py1 = 3.42, 6.44

    # connector: one line, a drop with a dot onto every linked part
    ly = 2.80
    drops = [sum(chips[0]) / 2, sum(chips[1]) / 2, sum(box_a) / 2, sum(box_b) / 2]
    d.line(drops[0], ly, drops[-1], ly, JADE, lw=1.0)
    for dx in drops:
        d.line(dx, ly, dx, 2.99, JADE, lw=1.0)
        d.dot(dx, 2.99, 0.085, JADE)
    lcx = (drops[1] + drops[2]) / 2
    d.rect(lcx - 0.95, ly - 0.13, 1.90, 0.26, fill=WHITE)
    d.text(lcx - 0.95, ly - 0.13, 1.90, 0.26, mp["link_label"], size=10.5, bold=True, color=JADE, align="c",
           anchor="m", ls=14)

    for (x0, x1), label in zip(chips, mp["scopes"][:2]):
        d.rect(x0, 3.07, x1 - x0, 0.27, fill=SAND)
        d.text(x0, 3.07, x1 - x0, 0.27, label, size=11, bold=True, color=SLATE, align="c", anchor="m", ls=15)
    for (x0, x1), key in ((box_a, "outputs"), (box_b, "reach")):
        d.text(x0 - 0.04, 3.04, x1 - x0 + 0.08, 0.32, mp[key]["title"], size=10.5, bold=True, color=JADE,
               align="c", anchor="m", ls=14)

    # blended panel: one core capability above three supporting modules
    px0, px1 = 0.70, 4.50
    core_y1 = 4.95
    tiles = [(0.70, 2.10), (2.10, 3.30), (3.30, 4.50)]
    d.rect(px0, py0, 5.05 - px0, py1 - py0, fill=PALE, name="Solution panel")
    d.image(panel_gradient(px1 - px0, py1 - py0, core_y1 - py0, [t[1] - px0 for t in tiles[:2]]),
            px0, py0, px1 - px0, py1 - py0, name="Panel tint")
    core = mp["core"]
    d.text(px0 + 0.10, py0 + 0.13, px1 - px0 - 0.20, 0.24, core["tag"], size=11, color=TEXT, align="c", anchor="m", ls=15)
    d.text(px0 + 0.10, py0 + 0.44, px1 - px0 - 0.20, 0.52, core["name"], size=22, bold=True, color=JADE, align="c",
           anchor="m", ls=30, name="Core module")
    d.text(px0 + 0.20, py0 + 1.02, px1 - px0 - 0.40, 0.42, core["note"], size=10.5, color=GREY, align="c", ls=15)
    for (x0, x1), mod in zip(tiles, mp["modules"][:3]):
        d.text(x0 + 0.08, core_y1 + 0.12, x1 - x0 - 0.16, 0.22, mod["tag"], size=10, color=TEXT, align="c",
               anchor="m", ls=14)
        d.text(x0 + 0.08, core_y1 + 0.38, x1 - x0 - 0.16, 0.52, mod["name"], size=13, bold=True, color=SLATE,
               align="c", anchor="m", ls=18)
        d.text(x0 + 0.08, core_y1 + 0.95, x1 - x0 - 0.16, 0.42, mod["note"], size=10, color=GREY, align="c", ls=14.5)
    d.rect(4.62, py0 + 0.14, 0.31, py1 - py0 - 0.28, fill=JADE_MID, name="Principle strip")
    d.text(4.62, py0 + 0.14, 0.31, py1 - py0 - 0.28, mp["principle"], size=10.5, bold=True, color=WHITE, align="c",
           anchor="m", ls=15, ph=False, vert=True)

    # axes: flow along the bottom, a second dimension up the side
    d.line(px0, 6.66, px1, 6.66, SLATE, arrow="both")
    ax = mp["axis"]
    d.text(px0, 6.72, 1.2, 0.22, ax[0], size=10, color=SLATE, anchor="m", ls=14)
    d.text(px0, 6.72, px1 - px0, 0.22, ax[1], size=10, color=SLATE, align="c", anchor="m", ls=14)
    d.text(px1 - 1.2, 6.72, 1.2, 0.22, ax[2], size=10, color=SLATE, align="r", anchor="m", ls=14)
    vx0, vx1 = 5.10, 5.70
    vcx = (vx0 + vx1) / 2
    va = mp["vaxis"]
    d.text(vx0, py0, vx1 - vx0, 0.22, va[0], size=10, color=SLATE, align="c", anchor="m", ls=14)
    d.line(vcx, py0 + 0.28, vcx, py1 - 0.28, SLATE, arrow="both")
    d.text(vx0, py1 - 0.22, vx1 - vx0, 0.22, va[2], size=10, color=SLATE, align="c", anchor="m", ls=14)
    vmid = (py0 + py1) / 2
    d.rect(vx0, vmid - 0.16, vx1 - vx0, 0.32, fill=WHITE)
    d.text(vx0, vmid - 0.16, vx1 - vx0, 0.32, va[1], size=9.5, color=SLATE, align="c", anchor="m", ls=13)

    # outlined side boxes: what comes out, and how far it reaches
    (ax0, ax1), (bx0, bx1) = box_a, box_b
    d.rect(ax0, py0, ax1 - ax0, py1 - py0, line=JADE)
    iy = py0 + 0.22
    for item in mp["outputs"]["items"][:4]:
        d.rect(ax0 + 0.12, iy, ax1 - ax0 - 0.24, 0.52, fill=MIST, radius=0.07)
        d.text(ax0 + 0.16, iy, ax1 - ax0 - 0.32, 0.52, item, size=10, color=SLATE, align="c", anchor="m", ls=14)
        iy += 0.69
    d.rect(bx0, py0, bx1 - bx0, py1 - py0, line=JADE)
    d.text(bx0, vmid - 0.50, bx1 - bx0, 0.60, mp["reach"]["value"], size=20, bold=True, color=SLATE, align="c",
           anchor="m", ls=28, name="Reach value")
    d.text(bx0 + 0.10, vmid + 0.12, bx1 - bx0 - 0.20, 0.62, mp["reach"]["caption"], size=10, color=GREY, align="c",
           ls=14.5)

    # ---- demo -----------------------------------------------------------------
    tw = (CR - rx - 0.20) / 2
    for i, st in enumerate(s["demo_steps"][:4]):
        x = rx + (i % 2) * (tw + 0.20)
        y = 2.26 + (i // 2) * 1.12
        d.rect(x, y, tw, 0.30, fill=STEEL)
        d.text(x + 0.05, y, tw - 0.10, 0.30, f'{i + 1:02d}   {st["title"]}', size=10.5, bold=True, color=WHITE,
               align="c", anchor="m", ls=14, ph=False)
        d.rect(x, y + 0.30, tw, 0.68, line=LINE)
        d.text(x + 0.10, y + 0.30, tw - 0.20, 0.68, st["body"], size=10.5, color=TEXT, align="c", anchor="m", ls=15)

    bullet_heading(d, rx, 4.56, s["demo_title"], w=1.5)
    d.text(rx + 1.75, 4.56, CR - rx - 1.75, 0.24, [[("▶  ", {"color": JADE, "bold": True}), (s["demo_link"], {})]],
           size=10, color=TEXT, align="r", anchor="m", ls=14, name="Demo link")
    fy, fw = 4.90, CR - rx
    fh = 6.94 - fy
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

    benefits = s["benefits"][:5]
    n = len(benefits)
    x0 = 1.95
    cw = (CR - x0) / n

    # group banners over the columns they cover
    by, bh, col = 1.22, 0.38, 0
    for g in s["groups"]:
        span = g.get("span", 2)
        gx0 = x0 + col * cw + (0.05 if col else 0)
        gx1 = x0 + (col + span) * cw - (0.05 if col + span < n else 0)
        d.rect(gx0, by, gx1 - gx0, bh, line=JADE)
        d.rect(gx0 + 0.06, by + 0.06, 1.35, bh - 0.12, fill=JADE)
        d.text(gx0 + 0.06, by + 0.06, 1.35, bh - 0.12, g["label"], size=10.5, bold=True, color=WHITE, align="c",
               anchor="m", ls=14, spc=1.0, ph=False)
        d.text(gx0 + 1.50, by, gx1 - gx0 - 1.60, bh, g["tagline"], size=11, color=SLATE, align="c", anchor="m", ls=15)
        col += span

    ty, y_photo, photo_h = 1.76, 2.22, 0.80
    rows_y = [3.10, 3.90, 4.62, 6.06, 6.60]       # row tops, then the table bottom
    for yy in rows_y:
        d.line(CX, yy, CR, yy, LINE)
    for i in range(n + 1):
        d.line(x0 + i * cw, ty, x0 + i * cw, rows_y[-1], LINE)
    for ya, yb, label in zip(rows_y, rows_y[1:], s["rows"]):
        d.rect(CX, ya + 0.05, 0.07, yb - ya - 0.10, fill=BAR)
        d.text(CX + 0.17, ya + 0.09, x0 - CX - 0.25, 0.42, label, size=11, bold=True, color=SLATE, ls=15.5)
    r1, r2, r3, r4 = rows_y[:4]

    for i, b in enumerate(benefits):
        x, a = x0 + i * cw, CATS[i % len(CATS)]
        ix, iw = x + 0.12, cw - 0.24
        d.rect(x + 0.04, ty, cw - 0.08, 0.07, fill=a)
        d.text(ix, ty + 0.10, iw, 0.32, b["title"], size=13, color=SLATE, align="c", anchor="m", ls=18)
        img = HERE / b["image"] if b.get("image") else None
        if img and img.exists():
            d.image(img, ix, y_photo, iw, photo_h, focus=tuple(b.get("focus", (0.5, 0.5))), name=f"Photo {i + 1}")
        else:
            d.rect(ix, y_photo, iw, photo_h, fill=PALE, line=BAR, dash=True)
            d.text(ix, y_photo, iw, photo_h, "〔待插入〕图片", size=10, color=GREY, align="c", anchor="m", ls=14)
        d.text(ix, r1 + 0.07, iw, 0.66, b["what"], size=10.5, color=TEXT, ls=15.5)
        points = [[("・", {"color": a, "bold": True}), (p, {})] for p in b.get("points", [])[:3]]
        if points:
            d.text(ix, r2 + 0.06, iw, 0.62, points, size=10.5, color=TEXT, ls=15)

        dd = 1.26
        dx, dy = x + (cw - dd) / 2, r3 + 0.09
        d.donut(dx, dy, dd, b.get("percent"), a, name=f"Metric chart {i + 1}")
        d.text(dx + 0.15, dy + 0.30, dd - 0.30, 0.17, b["metric_label"], size=8, color=GREY, align="c", anchor="m", ls=11)
        d.text(dx + 0.15, dy + 0.47, dd - 0.30, 0.30, b["metric"], size=15, bold=True, color=SLATE, align="c",
               anchor="m", ls=21, name=f"Metric {i + 1}")
        if b.get("metric_note"):
            d.text(dx + 0.15, dy + 0.78, dd - 0.30, 0.17, b["metric_note"], size=8, color=GREY, align="c",
                   anchor="m", ls=11)

        chips = b.get("chips", [])[:2]
        if chips:
            chw = (iw - 0.08 * (len(chips) - 1)) / len(chips)
            for j, ch in enumerate(chips):
                chx = ix + j * (chw + 0.08)
                d.rect(chx, r4 + 0.14, chw, 0.26, line=a, radius=0.13)
                d.text(chx, r4 + 0.14, chw, 0.26, ch, size=9, bold=True, color=a, align="c", anchor="m", ls=12)

    cy, chh = 6.71, 0.37
    d.rect(CX, cy, CW, chh, line=JADE, name="Bottom line")
    d.rect(CX + 0.06, cy + 0.06, 1.35, chh - 0.12, fill=JADE)
    d.text(CX + 0.06, cy + 0.06, 1.35, chh - 0.12, s["closing_label"], size=9.5, bold=True, color=WHITE, align="c",
           anchor="m", ls=13, spc=1.0, ph=False)
    d.text(CX + 1.55, cy, CW - 1.70, chh, s["closing"], size=12, bold=True, color=SLATE, align="c", anchor="m",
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
