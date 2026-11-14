#!/usr/bin/env python3
"""Build the 3-slide Relink deck: airy photo-led pages in a Cathay Pacific jade accent.

    python build_deck.py            # writes Relink-E097-v3.pptx (+ preview PNGs if fonts are found)

Page designs:
  slide 1  full-bleed apron photo; two-line title, thumbnail + headline on the left,
           a ruled grid of problems and a frosted call-out on the right
  slide 2  pale page with a large arc; title and three icon rows on the left,
           a big demo frame with a floating step card on the right
  slide 3  washed-out terminal photo; title and summary, four gradient stat cards, closing line

Backgrounds, cards and icons are pictures; every piece of text is an editable text box.
All wording lives in content.json. Any string that starts with 〔 is an unfilled placeholder
and is drawn in grey, so it is obvious what is missing. meta.accent / meta.accent_soft set the colours.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from deckkit import Deck, H, TMP, W, is_ph

HERE = Path(__file__).resolve().parent
OUT = HERE / "Relink-E097-v3.pptx"

MX = 0.62                 # page margin
RX = W - MX               # right edge of the content area

INK = "1F2A2C"
GREY = "6A7679"
HAIR = "C3D0D0"
WHITE = "FFFFFF"
ACCENT = "005D63"         # replaced from content.json in main()
SOFT = "5FB0A9"


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(h, t):
    """Blend a hex colour towards white; t=0 keeps it, t=1 is white."""
    return "".join(f"{round(c + (255 - c) * t):02X}" for c in rgb(h))


# =============================================================================
# generated pictures: cards, icons, backgrounds
# =============================================================================
DPI = 200
PAD = 0.30                # transparent margin around a card that holds its shadow


def _diag_mask(size, power):
    """0 at the top-left corner rising to 255 at the bottom-right."""
    m = Image.new("L", (2, 2))
    m.putdata([0, 128, 128, 255])
    m = m.resize(size, Image.BILINEAR)
    return m.point(lambda v: round(255 * (v / 255) ** power))


def card_png(w, h, radius=0.14, c0=WHITE, c1=None, alpha=1.0, shadow=0.26, power=2.2):
    """Rounded card with a white-to-tint diagonal fill, hairline white edge and soft shadow."""
    c1 = c1 or c0
    key = f"card_{round(w * 100)}_{round(h * 100)}_{round(radius * 100)}_{c0}_{c1}_{round(alpha * 100)}_{round(shadow * 100)}"
    out = TMP / f"{key}.png"
    cw, ch, p = round(w * DPI), round(h * DPI), round(PAD * DPI)
    size = (cw + 2 * p, ch + 2 * p)
    box = [p, p, p + cw - 1, p + ch - 1]
    rad = min(radius, min(w, h) / 2) * DPI

    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    if shadow:
        sm = Image.new("L", size, 0)
        dy = round(0.07 * DPI)
        ImageDraw.Draw(sm).rounded_rectangle([box[0], box[1] + dy, box[2], box[3] + dy], radius=rad,
                                             fill=round(255 * shadow))
        sm = sm.filter(ImageFilter.GaussianBlur(0.085 * DPI))
        sh = Image.new("RGBA", size, rgb(mix(ACCENT, 0.25)) + (0,))
        sh.putalpha(sm)
        canvas = Image.alpha_composite(canvas, sh)

    body = Image.composite(Image.new("RGB", size, rgb(c1)), Image.new("RGB", size, rgb(c0)), _diag_mask(size, power))
    bm = Image.new("L", size, 0)
    ImageDraw.Draw(bm).rounded_rectangle(box, radius=rad, fill=round(255 * alpha))
    if alpha < 1 and shadow:       # keep the shadow from showing through a translucent card
        hole = Image.new("L", size, 0)
        ImageDraw.Draw(hole).rounded_rectangle(box, radius=rad, fill=255)
        canvas.putalpha(Image.composite(Image.new("L", size, 0), canvas.getchannel("A"), hole))
    body = body.convert("RGBA")
    body.putalpha(bm)
    canvas = Image.alpha_composite(canvas, body)
    edge = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(edge).rounded_rectangle(box, radius=rad, outline=(255, 255, 255, 215), width=max(2, DPI // 90))
    canvas = Image.alpha_composite(canvas, edge)
    canvas.save(out)
    return out


def card(d, x, y, w, h, name=None, **kw):
    d.image(card_png(w, h, **kw), x - PAD, y - PAD, w + 2 * PAD, h + 2 * PAD, name=name or "Card")


def icon(d, name, x, y, size, color=None):
    """Tint a black-on-transparent icon from assets/icons and place it."""
    color = color or ACCENT
    src = HERE / "assets" / "icons" / f"{name}.png"
    if not src.exists():
        d._warn(f"icon not found: {name}")
        return
    out = TMP / f"icon_{name}_{color}.png"
    a = Image.open(src).getchannel("A")
    im = Image.new("RGBA", a.size, rgb(color) + (0,))
    im.putalpha(a)
    im.save(out)
    d.image(out, x, y, size, size, name=f"Icon {name}")


BW, BH = 1920, 1080


def _field(fn, size=(BW, BH)):
    """Smooth 0-255 mask from fn(u, v) in 0..1 (u, v are fractions of width and height)."""
    gw, gh = 48, 27
    m = Image.new("L", (gw, gh))
    m.putdata([round(255 * min(1.0, max(0.0, fn((i + 0.5) / gw, (j + 0.5) / gh)))) for j in range(gh) for i in range(gw)])
    return m.resize(size, Image.BICUBIC)


def bg_hero(path):
    """Full-bleed photo with a light haze over the upper left, where the text sits."""
    src = Image.open(path).convert("RGB").resize((BW, BH), Image.LANCZOS)
    haze = _field(lambda u, v: 0.42 * max(0.0, 1 - v / 0.68) * (1 - 0.35 * u))
    out = TMP / "bg_hero.jpg"
    Image.composite(Image.new("RGB", src.size, "white"), src, haze).save(out, quality=90)
    return out


def bg_arc():
    """Pale tinted page with one large arc."""
    k = 2
    size = (BW * k, BH * k)
    im = Image.composite(Image.new("RGB", size, rgb(mix(SOFT, 0.74))), Image.new("RGB", size, rgb(mix(SOFT, 0.90))),
                         _field(lambda u, v: (u * 0.6 + v * 0.4) ** 1.4, size))
    s = size[0] / W
    cx, cy, r = 16.90, 5.25, 11.03
    ImageDraw.Draw(im).ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                               outline=rgb(mix(ACCENT, 0.45)), width=3 * k)
    out = TMP / "bg_arc.jpg"
    im.resize((BW, BH), Image.LANCZOS).save(out, quality=92)
    return out


def bg_faded(path, crop, photo_h=5.6):
    """Photo across the top of the page, fading to white towards the left and the bottom."""
    ph_px = round(BH * photo_h / H)
    photo = Image.open(path).convert("RGB").crop(crop).resize((BW, ph_px), Image.LANCZOS)
    im = Image.new("RGB", (BW, BH), "white")
    im.paste(photo, (0, 0))

    def white(u, v):
        down = min(1.0, max(0.0, (v - 0.40) / 0.28))
        left = 0.86 * max(0.0, 1 - u / 0.50)
        return 1 - (1 - down) * (1 - left)

    out = TMP / "bg_faded.jpg"
    Image.composite(Image.new("RGB", im.size, "white"), im, _field(white)).save(out, quality=90)
    return out


# =============================================================================
# shared page furniture
# =============================================================================
def kicker(d, c, s, align="l"):
    m = c["meta"]
    txt = f'{m["code"]}  /  {m["name"]}  /  {s["kicker"]}'
    x = MX if align == "l" else RX - 6.0
    d.text(x, 0.38, 6.0, 0.22, txt, size=8, color=INK, align=align, anchor="m", ls=11, spc=0.6, name="Kicker")


def title(d, x, y, lines, size=40):
    """Two-line title: bold accent word(s) over a light line."""
    lh = size * 1.2 / 72
    d.text(x, y, 7.0, lh, lines[0], size=size, bold=True, color=ACCENT, font="head", anchor="m", ls=size * 1.2,
           name="Title")
    d.text(x, y + lh - 0.04, 7.0, lh, lines[1], size=size, color=INK, font="light", anchor="m", ls=size * 1.2,
           name="Title light")
    return y + 2 * lh - 0.04


def small_label(d, x, y, text, w=3.0, color=None, align="l"):
    d.text(x, y, w, 0.22, text, size=8.5, bold=True, color=color or ACCENT, align=align, anchor="m", ls=12, spc=1.2,
           ph=False)


# =============================================================================
# slide 1 - The Headline & The Problem
# =============================================================================
def slide1(d, c):
    s = c["slide1"]
    d.new_slide()
    d.image(bg_hero(HERE / s["image"]), 0, 0, W, H, name="Background")
    kicker(d, c, s)

    # left: title, thumbnail, headline
    d.line(0.86, 1.30, 0.86, 4.72, mix(INK, 0.72), lw=0.5)
    x = 1.12
    y = title(d, x, 1.22, s["title"])
    ty = y + 0.30
    th = s["thumb"]
    card(d, x, ty, 1.06, 1.50, radius=0.09, name="Thumb shadow")
    d.image(HERE / th["image"], x, ty, 1.06, 1.50, focus=tuple(th.get("focus", (0.5, 0.5))), radius=0.09,
            name="Thumbnail")
    hx, hw = x + 1.36, 4.35
    d.text(hx, ty - 0.03, hw, 0.76, s["headline"], size=18, color=INK, ls=27, name="Headline")
    d.text(hx, ty + 0.78, hw, 0.42, s["subline"], size=10.5, color=GREY, ls=15, name="Subline")
    kw = s["keywords"][:3]
    kwid = hw / len(kw)
    for i, k in enumerate(kw):
        kx = hx + i * kwid
        if i:
            d.line(kx - 0.10, ty + 1.25, kx - 0.10, ty + 1.50, INK, lw=0.5)
        d.text(kx, ty + 1.27, kwid - 0.20, 0.22, k, size=10, color=INK, anchor="m", ls=14)

    # right: the problem as a ruled grid, then a frosted call-out
    gx, gw = 7.15, RX - 7.15
    small_label(d, gx, 1.36, s["problem_label"])
    cw2 = gw / 2
    rows = [s["problems"][i:i + 2] for i in range(0, min(len(s["problems"]), 4), 2)]
    gy = 1.74
    for row in rows:
        for j, p in enumerate(row):
            px = gx + j * cw2
            d.text(px, gy, cw2 - 0.25, 0.26, p["title"], size=12.5, bold=True, color=INK, anchor="m", ls=17)
            d.text(px, gy + 0.29, cw2 - 0.25, 0.22, p["note"], size=9.5, color=GREY, anchor="m", ls=13)
        d.line(gx, gy + 0.68, RX, gy + 0.68, mix(INK, 0.70), lw=0.5)
        gy += 0.86

    cy = gy + 0.14
    card(d, gx, cy, 3.45, 1.18, radius=0.07, alpha=0.60, shadow=0.0, name="Call-out")
    d.text(gx + 0.24, cy + 0.17, 2.97, 0.56, s["impact"], size=13, bold=True, color=ACCENT, anchor="m", ls=19,
           name="Impact")
    d.text(gx + 0.24, cy + 0.78, 2.97, 0.22, s["impact_note"], size=8.5, color=GREY, anchor="m", ls=12)


# =============================================================================
# slide 2 - The Solution & The Demo
# =============================================================================
def slide2(d, c):
    s = c["slide2"]
    d.new_slide()
    d.image(bg_arc(), 0, 0, W, H, name="Background")
    kicker(d, c, s, align="r")

    # left: title, summary, three modules
    y = title(d, MX, 0.74, s["title"])
    d.text(MX, y + 0.20, 4.0, 0.36, s["subtitle"], size=18, color=INK, anchor="m", ls=25, name="Subtitle")
    d.text(MX, y + 0.74, 3.95, 0.66, s["lead"], size=10.5, color=GREY, ls=15.5, name="Lead")
    for i, m in enumerate(s["modules"][:3]):
        cy = 4.20 + i * 0.96
        dd = 0.66
        card(d, MX, cy - dd / 2, dd, dd, radius=dd / 2, c1=mix(SOFT, 0.45), name=f"Icon disc {i + 1}")
        icon(d, m["icon"], MX + 0.17, cy - 0.16, 0.32)
        d.text(MX + 0.96, cy - 0.27, 2.35, 0.26, m["name"], size=12.5, bold=True, color=INK, anchor="m", ls=17)
        d.text(MX + 0.96, cy + 0.02, 2.35, 0.22, m["note"], size=9.5, color=GREY, anchor="m", ls=13)
        d.text(MX + 3.40, cy - 0.27, 0.40, 0.26, f"{i + 1:02d}", size=10, color=INK, anchor="m", ls=14)
    d.line(MX + 3.95, 3.80, MX + 3.95, 6.52, mix(INK, 0.80), lw=0.5)

    # right: demo lead above a large frame with a floating step card
    fx, fy, fw, fh = 4.95, 2.56, RX - 4.95, 4.26
    lx = 7.10
    small_label(d, lx, 1.32, s["demo_label"])
    d.text(lx + 1.6, 1.32, RX - lx - 1.6, 0.22,
           [[("▶  ", {"color": ACCENT, "bold": True}), (s["demo_link"], {})]],
           size=9.5, color=GREY, align="r", anchor="m", ls=13, name="Demo link")
    d.text(lx, 1.62, RX - lx, 0.66, s["demo_lead"], size=11, color=INK, ls=16.5, name="Demo lead")

    kx, kw_, kh = 10.02, 2.28, 3.14
    ky = fy + (fh - kh) / 2
    card(d, fx, fy, fw, fh, radius=0.06, name="Demo frame")
    shot = s.get("demo_image")
    if shot and (HERE / shot).exists():
        im = Image.open(HERE / shot)
        aw, ah = kx - fx - 0.50, fh - 0.50
        r = min(aw / im.width, ah / im.height)
        iw, ih = im.width * r, im.height * r
        d.image(HERE / shot, fx + 0.25 + (aw - iw) / 2, fy + (fh - ih) / 2, iw, ih, name="Demo screenshot")
    else:
        d.image(HERE / s["placeholder_image"], fx, fy, fw, fh, focus=(0.5, 0.5), radius=0.06, name="Demo placeholder photo")
        card(d, fx + 0.28, fy + fh - 0.66, 3.10, 0.38, radius=0.19, alpha=0.80, shadow=0.0, name="Hint pill")
        d.text(fx + 0.28, fy + fh - 0.66, 3.10, 0.38, s["demo_image_hint"], size=9.5, color=GREY, align="c",
               anchor="m", ls=13)

    card(d, kx, ky, kw_, kh, radius=0.07, c1=mix(SOFT, 0.50), alpha=0.94, name="Flow card")
    d.text(kx + 0.24, ky + 0.24, kw_ - 0.48, 0.20, s["flow_label"], size=8, color=GREY, anchor="m", ls=11, spc=0.8)
    d.text(kx + 0.24, ky + 0.46, kw_ - 0.48, 0.28, s["flow_title"], size=13, bold=True, color=INK, anchor="m", ls=18)
    for i, st in enumerate(s["steps"][:3]):
        sy = ky + 1.02 + i * 0.68
        d.dot(kx + 0.29, sy + 0.09, 0.07, mix(ACCENT, 0.35))
        d.text(kx + 0.46, sy, kw_ - 0.70, 0.18, f"STEP {i + 1:02d}", size=7.5, color=GREY, anchor="m", ls=10, spc=0.5)
        d.text(kx + 0.46, sy + 0.20, kw_ - 0.70, 0.40, st, size=10, color=INK, ls=14)


# =============================================================================
# slide 3 - Benefits
# =============================================================================
def slide3(d, c):
    s = c["slide3"]
    d.new_slide()
    d.image(bg_faded(HERE / s["image"], tuple(s.get("crop", (0, 105, 1300, 651)))), 0, 0, W, H, name="Background")
    kicker(d, c, s)

    y = title(d, MX, 0.86, s["title"])
    d.text(MX, y + 0.20, 5.0, 0.36, s["subtitle"], size=18, color=INK, anchor="m", ls=25, name="Subtitle")
    d.text(MX, y + 0.72, 4.3, 0.44, s["lead"], size=10.5, color=GREY, ls=15.5, name="Lead")
    for i, p in enumerate(s["points"][:2]):
        py = y + 1.30 + i * 0.27
        d.dot(MX + 0.05, py + 0.11, 0.06, mix(ACCENT, 0.35))
        d.text(MX + 0.22, py, 4.1, 0.22, p, size=10, color=INK, anchor="m", ls=14)

    cards = s["cards"][:4]
    cw_, chh, gap, cy = 2.05, 1.78, 0.30, 4.52
    for i, k in enumerate(cards):
        cx = MX + i * (cw_ + gap)
        card(d, cx, cy, cw_, chh, radius=0.13, c1=mix(SOFT, 0.30), name=f"Benefit card {i + 1}")
        d.text(cx + 0.22, cy + 0.18, cw_ - 0.44, 0.48, k["value"], size=26, color=INK, font="light", anchor="m", ls=34,
               name=f"Benefit value {i + 1}")
        d.text(cx + 0.22, cy + 0.74, cw_ - 0.44, 0.22, k["title"], size=10.5, bold=True, color=INK, anchor="m", ls=14)
        d.text(cx + 0.22, cy + 0.98, cw_ - 0.44, 0.38, k["note"], size=9.5, color=GREY, ls=13.5)
        icon(d, k["icon"], cx + 0.22, cy + chh - 0.40, 0.24, color=mix(ACCENT, 0.30))
    end = MX + len(cards) * (cw_ + gap) - gap
    d.line(MX, 6.76, end, 6.76, mix(ACCENT, 0.55), lw=1.0)

    tx = end + 0.62
    d.text(tx, cy + 0.50, RX - tx, 0.60, s["closing"], size=14, bold=True, color=INK, ls=21, name="Closing")
    d.text(tx, cy + 1.18, RX - tx, 0.40, s["closing_note"], size=9, color=GREY, ls=13)


# =============================================================================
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
    global ACCENT, SOFT
    content = json.loads((HERE / "content.json").read_text(encoding="utf-8"))
    ACCENT = content["meta"].get("accent", ACCENT).lstrip("#").upper()
    SOFT = content["meta"].get("accent_soft", SOFT).lstrip("#").upper()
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
