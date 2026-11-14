#!/usr/bin/env python3
"""Build the 3-slide Relink deck: presentation layout (full-width 16:9, large type) in a
Cathay Pacific colour theme (jade / slate / sand).

    python build_deck.py            # writes Relink-E097.pptx (+ preview PNGs if fonts are found)

All wording lives in content.json. Any string that starts with 〔 is treated as
an unfilled placeholder and is drawn in grey, so it is obvious what is missing.

Preview PNGs are an approximation drawn with Pillow (PowerPoint is the source of
truth). They need CJK fonts; point PREVIEW_FONT_DIR at a folder that contains
NotoSansCJKsc-{Regular,Bold,Light}.otf.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.dml import MSO_LINE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "Relink-E097.pptx"

# ---- page geometry (inches) -------------------------------------------------
W, H = 13.333, 7.5
CX, CW = 0.70, 11.93      # content column (full width)
CR = CX + CW

# ---- palette (Cathay Pacific: jade #005D63 is the brand colour; the rest are supporting tones)
JADE = "005D63"
JADE_MID = "3F8583"
BRONZE = "8C7A4F"
SLATE = "2D2D2D"
DARK = "2D2D2D"
TEXT = "454545"
GREY = "6B6B6B"
LINE = "A69F8F"
BAR = "C9C2B2"
PALE = "F7F5F0"
MIST = "E8F1F0"           # light jade tint
MIST_LINE = "6FA3A2"
WHITE = "FFFFFF"
PH = "A3A3A3"             # unfilled placeholder text

FONTS = {  # (latin, east-asian)
    "sans": ("Microsoft YaHei", "Microsoft YaHei"),
    "light": ("Segoe UI Light", "Microsoft YaHei Light"),   # headings: light geometric sans, as in Cathay material
}

# ---- preview ----------------------------------------------------------------
S = 144  # px per inch -> 1920x1080
FONT_DIR = Path(os.environ.get("PREVIEW_FONT_DIR", "/tmp/fonts"))
_PREVIEW_FILES = {
    ("sans", False): "NotoSansCJKsc-Regular.otf",
    ("sans", True): "NotoSansCJKsc-Bold.otf",
    ("light", False): "NotoSansCJKsc-Light.otf",
    ("light", True): "NotoSansCJKsc-Regular.otf",
}


def _find_preview_fonts():
    found = {}
    for key, fname in _PREVIEW_FILES.items():
        hits = list(FONT_DIR.rglob(fname)) if FONT_DIR.exists() else []
        if not hits:
            return None
        found[key] = str(hits[0])
    return found


PREVIEW_FONTS = _find_preview_fonts()
_font_cache = {}


def pfont(kind, bold, size_pt):
    key = (kind, bool(bold), round(size_pt * 2))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(PREVIEW_FONTS[(kind, bool(bold))], int(round(size_pt / 72 * S)))
    return _font_cache[key]


def rgb(hexstr):
    return tuple(int(hexstr[i:i + 2], 16) for i in (0, 2, 4))


def is_ph(s):
    return isinstance(s, str) and s.startswith("〔")


def _tokens(s):
    out, buf = [], ""
    for ch in s:
        if ord(ch) > 0x2E7F:          # CJK & full-width: breakable anywhere
            if buf:
                out.append(buf)
                buf = ""
            out.append(ch)
        elif ch == " ":
            out.append(buf + ch)
            buf = ""
        else:
            buf += ch
    if buf:
        out.append(buf)
    return out


def _wrap(s, font, max_px, spc_px=0.0):
    lines, cur, cur_w = [], "", 0.0
    for tok in _tokens(s):
        tw = font.getlength(tok) + spc_px * len(tok)
        if cur and cur_w + tw > max_px:
            lines.append(cur.rstrip())
            cur, cur_w = tok, tw
        else:
            cur, cur_w = cur + tok, cur_w + tw
    if cur:
        lines.append(cur.rstrip())
    return lines or [""]


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.blank = self.prs.slide_layouts[6]
        self.previews = []
        self.warnings = []
        self.slide = None
        self.img = None
        self.draw = None

    # -- slides ---------------------------------------------------------------
    def new_slide(self):
        self.slide = self.prs.slides.add_slide(self.blank)
        if PREVIEW_FONTS:
            self.img = Image.new("RGB", (int(W * S), int(H * S)), "white")
            self.draw = ImageDraw.Draw(self.img)
            self.previews.append(self.img)
        return self.slide

    def _warn(self, msg):
        self.warnings.append(f"slide {len(self.prs.slides)}: {msg}")

    # -- shapes ---------------------------------------------------------------
    def _style(self, shp, fill, line, lw, dash):
        shp.shadow.inherit = False
        if fill:
            shp.fill.solid()
            shp.fill.fore_color.rgb = RGBColor.from_string(fill)
        else:
            shp.fill.background()
        if line:
            shp.line.color.rgb = RGBColor.from_string(line)
            shp.line.width = Pt(lw)
            if dash:
                shp.line.dash_style = MSO_LINE.DASH
        else:
            shp.line.fill.background()

    def rect(self, x, y, w, h, fill=None, line=None, lw=0.75, dash=False, name=None):
        shp = self.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        self._style(shp, fill, line, lw, dash)
        if name:
            shp.name = name
        if self.draw:
            box = [x * S, y * S, (x + w) * S, (y + h) * S]
            px = max(1, round(lw / 72 * S))
            if fill:
                self.draw.rectangle(box, fill=rgb(fill))
            if line and not dash:
                self.draw.rectangle(box, outline=rgb(line), width=px)
            elif line:
                self._dashed_box(box, rgb(line), px)
        return shp

    def _dashed_box(self, box, color, px, on=10, off=7):
        x0, y0, x1, y1 = box
        for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            length = abs(bx - ax) + abs(by - ay)
            dx, dy = (bx - ax) / length, (by - ay) / length
            t = 0
            while t < length:
                e = min(t + on, length)
                self.draw.line([ax + dx * t, ay + dy * t, ax + dx * e, ay + dy * e], fill=color, width=px)
                t += on + off

    def oval(self, x, y, w, h, fill, name=None):
        shp = self.slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
        self._style(shp, fill, None, 0, False)
        if name:
            shp.name = name
        if self.draw:
            self.draw.ellipse([x * S, y * S, (x + w) * S, (y + h) * S], fill=rgb(fill))
        return shp

    def line(self, x1, y1, x2, y2, color=LINE, lw=0.75):
        ln = self.slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        ln.line.color.rgb = RGBColor.from_string(color)
        ln.line.width = Pt(lw)
        if self.draw:
            self.draw.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=rgb(color), width=max(1, round(lw / 72 * S)))
        return ln

    def chevron(self, x, yc, w=0.24, h=0.62, fill=SLATE):
        """Solid right-pointing triangle used as the flow arrow."""
        pts = [(x, yc - h / 2), (x + w, yc), (x, yc + h / 2)]
        fb = self.slide.shapes.build_freeform(Inches(pts[0][0]), Inches(pts[0][1]))
        fb.add_line_segments([(Inches(px), Inches(py)) for px, py in pts[1:]], close=True)
        shp = fb.convert_to_shape()
        self._style(shp, fill, None, 0, False)
        if self.draw:
            self.draw.polygon([(px * S, py * S) for px, py in pts], fill=rgb(fill))
        return shp

    def image(self, path, x, y, w, h, name=None):
        pic = self.slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            pic.name = name
        if self.draw:
            im = Image.open(path).convert("RGB").resize((int(round(w * S)), int(round(h * S))), Image.LANCZOS)
            self.img.paste(im, (int(round(x * S)), int(round(y * S))))
        return pic

    # -- text -----------------------------------------------------------------
    def text(self, x, y, w, h, paras, size=10, color=TEXT, bold=False, font="sans", align="l",
             anchor="t", ls=None, spc=0.0, italic=False, ph=True, name=None):
        """paras: str | [str | [(text, {size,color,bold}), ...]].
        A str paragraph wraps; a list-of-runs paragraph is a single line."""
        if isinstance(paras, str):
            paras = [paras]
        ls = ls or round(size * 1.5, 1)
        latin, ea = FONTS[font]

        tb = self.slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            tb.name = name
        tf = tb.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Emu(0)
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]

        norm = []
        for para in paras:
            runs = [(para, {})] if isinstance(para, str) else list(para)
            norm.append((runs, isinstance(para, str)))

        for i, (runs, _) in enumerate(norm):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
            p.line_spacing = Pt(runs[0][1].get("ls", ls))
            for txt, st in runs:
                r = p.add_run()
                r.text = txt
                f = r.font
                f.size = Pt(st.get("size", size))
                f.bold = st.get("bold", bold)
                f.italic = italic
                c = st.get("color", color)
                if ph and is_ph(txt):
                    c = PH
                f.color.rgb = RGBColor.from_string(c)
                f.name = latin
                rPr = r._r.get_or_add_rPr()
                latin_el = rPr.find(qn("a:latin"))
                ea_el = OxmlElement("a:ea")
                ea_el.set("typeface", ea)
                latin_el.addnext(ea_el)
                cs_el = OxmlElement("a:cs")
                cs_el.set("typeface", latin)
                ea_el.addnext(cs_el)
                if spc:
                    rPr.set("spc", str(int(spc * 100)))

        if self.draw:
            self._preview_text(x, y, w, h, norm, size, color, bold, font, align, anchor, ls, spc, ph)
        return tb

    def _preview_text(self, x, y, w, h, norm, size, color, bold, font, align, anchor, ls, spc, ph):
        spc_px = spc / 72 * S
        max_px = w * S
        lines = []  # (segments[(text, font, color)], width_px, line_height_px, size_px)
        for runs, wraps in norm:
            p_ls = runs[0][1].get("ls", ls) / 72 * S
            if wraps:
                txt, st = runs[0]
                fnt = pfont(font, st.get("bold", bold), st.get("size", size))
                col = PH if (ph and is_ph(txt)) else st.get("color", color)
                # wrap a little tighter than the real box: PowerPoint's fonts differ from the preview's
                for ln in _wrap(txt, fnt, max_px * 0.95, spc_px):
                    lw_ = fnt.getlength(ln) + spc_px * len(ln)
                    lines.append(([(ln, fnt, col)], lw_, p_ls, st.get("size", size) / 72 * S))
            else:
                segs, tot, big = [], 0.0, 0.0
                for txt, st in runs:
                    fnt = pfont(font, st.get("bold", bold), st.get("size", size))
                    col = PH if (ph and is_ph(txt)) else st.get("color", color)
                    segs.append((txt, fnt, col))
                    tot += fnt.getlength(txt) + spc_px * len(txt)
                    big = max(big, st.get("size", size) / 72 * S)
                if tot > max_px:
                    self._warn(f"single-line text too wide ({tot / S:.2f}in > {w:.2f}in): {''.join(r[0] for r in runs)[:30]}")
                lines.append((segs, tot, p_ls, big))

        total_h = sum(l[2] for l in lines)
        if total_h > h * S + 2:
            first = lines[0][0][0][0]
            self._warn(f"text overflows its box ({total_h / S:.2f}in > {h:.2f}in): {first[:24]}")
        top = y * S
        if anchor == "m":
            top += (h * S - total_h) / 2
        elif anchor == "b":
            top += h * S - total_h
        for segs, lw_, lh, size_px in lines:
            if align == "c":
                cx = x * S + (max_px - lw_) / 2
            elif align == "r":
                cx = x * S + max_px - lw_
            else:
                cx = x * S
            base = top + lh * 0.5 + size_px * 0.36   # approximate baseline of an exact-spaced line
            for txt, fnt, col in segs:
                if spc_px:
                    for ch in txt:
                        self.draw.text((cx, base), ch, font=fnt, fill=rgb(col), anchor="ls")
                        cx += fnt.getlength(ch) + spc_px
                else:
                    self.draw.text((cx, base), txt, font=fnt, fill=rgb(col), anchor="ls")
                    cx += fnt.getlength(txt)
            top += lh

    # -- output ---------------------------------------------------------------
    def save(self):
        self.prs.save(OUT)
        print(f"wrote {OUT.relative_to(HERE)}  ({len(self.prs.slides)} slides)")
        if self.previews:
            pdir = HERE / "preview"
            pdir.mkdir(exist_ok=True)
            for i, im in enumerate(self.previews, 1):
                im.save(pdir / f"slide-{i}.png", optimize=True)
            print(f"wrote preview/slide-1..{len(self.previews)}.png (approximate rendering)")
        else:
            print("preview skipped: CJK preview fonts not found (set PREVIEW_FONT_DIR)")
        for wmsg in self.warnings:
            print("WARNING:", wmsg)
        return not self.warnings


# =============================================================================
# shared page furniture
# =============================================================================
def footer(d, c, idx):
    m, n = c["meta"], len(c["sections"])
    y = 7.06
    d.line(CX, y, CR, y, color=BAR)
    d.rect(CX, y + 0.165, 0.26, 0.035, fill=JADE)
    # project wordmark; swap in an official logo here if you have the rights to use one
    d.text(CX + 0.36, y + 0.06, 3.5, 0.25,
           [[(m["name"], {"color": JADE, "bold": True}), ("    " + m["code"], {"color": GREY})]],
           size=10, anchor="m", ls=14, spc=1.5)
    d.text(CR - 6.2, y + 0.06, 5.4, 0.25, c["sections"][idx], size=10, color=GREY, align="r", anchor="m", ls=14)
    d.text(CR - 0.7, y + 0.06, 0.7, 0.25, f"{idx + 1} / {n}", size=10, bold=True, color=DARK, align="r",
           anchor="m", ls=14)


def page_title(d, text, y=0.48):
    d.text(CX, y, 9.0, 0.72, text, size=34, color=JADE, font="light", anchor="m", ls=46, name="Title")


def section_title(d, y, text):
    d.text(CX, y, 9.0, 0.55, text, size=27, color=JADE, font="light", anchor="m", ls=36)


def lead(d, y, text, name):
    d.text(CX, y, CW, 0.66, text, size=16, color=TEXT, ls=23, name=name)


# =============================================================================
# slide 1 - The Headline & The Problem
# =============================================================================
def hero_photo(w_in, h_in):
    """Crop the apron photo to the tail and rear fuselage, for the panel beside the headline."""
    src = Image.open(HERE / "assets" / "hero.jpg").convert("RGB")
    sw, sh = src.size
    x0 = int(sw * 0.385)
    cw_px = sw - x0
    ch_px = int(round(cw_px * h_in / w_in))
    bottom = int(sh * 0.78)
    top = max(0, bottom - ch_px)
    photo = src.crop((x0, top, sw, top + ch_px)).resize((cw_px * 2, ch_px * 2), Image.LANCZOS)
    out = Path(tempfile.gettempdir()) / "relink_hero_photo.jpg"   # build artefact, embedded into the pptx
    photo.save(out, quality=90)
    return out


def slide1(d, c):
    s = c["slide1"]
    d.new_slide()

    # headline: jade panel on the left, photo on the right
    ph_h, pw = 3.75, 6.20
    d.rect(0, 0, pw, ph_h, fill=JADE, name="Headline panel")
    d.image(hero_photo(W - pw, ph_h), pw, 0, W - pw, ph_h, name="Hero photo")
    tw = pw - CX - 0.40
    d.text(CX, 0.55, tw, 0.24, "THE HEADLINE", size=11, bold=True, color=WHITE, ls=15, spc=2.5, ph=False)
    d.line(CX, 0.90, CX + 0.60, 0.90, color=WHITE, lw=1.5)
    d.text(CX, 1.03, tw, 1.70, s["headline"], size=28, bold=True, color=WHITE, ls=40, ph=False, name="Headline")
    d.text(CX, 2.85, tw, 0.64, s["subline"], size=15, color=WHITE, ls=22, ph=False, name="Subline")

    # problem: three pain points and what they cost
    section_title(d, 3.98, "The Problem")
    y0 = 4.74
    gap = 0.40
    cw_ = (CW - 2 * gap) / 3
    for i, pr in enumerate(s["problems"][:3]):
        x = CX + i * (cw_ + gap)
        d.rect(x, y0, cw_, 0.045, fill=BAR)
        d.text(x, y0 + 0.12, 0.62, 0.42, f"{i + 1:02d}", size=24, color=JADE, font="light", anchor="m", ls=30)
        d.text(x + 0.66, y0 + 0.12, cw_ - 0.66, 0.42, pr["title"], size=18, bold=True, color=DARK, anchor="m", ls=26)
        d.text(x, y0 + 0.62, cw_, 0.86, pr["body"], size=14, color=TEXT, ls=20)

    iy, ih, lw_ = 6.34, 0.58, 1.55
    d.rect(CX, iy, lw_, ih, fill=JADE, name="Impact label")
    d.text(CX, iy, lw_, ih, s["impact_label"], size=11, bold=True, color=WHITE, align="c", anchor="m", ls=15,
           spc=2.5, ph=False)
    d.rect(CX + lw_, iy, CW - lw_, ih, fill=MIST)
    d.text(CX + lw_ + 0.28, iy, CW - lw_ - 0.50, ih, s["impact"], size=15, bold=True, color=DARK, anchor="m",
           ls=22, name="Impact")
    footer(d, c, 0)


# =============================================================================
# slide 2 - The Solution & The Demo
# =============================================================================
def slide2(d, c):
    s = c["slide2"]
    d.new_slide()
    page_title(d, "The Solution")
    lead(d, 1.26, s["solution_lead"], "Solution lead")

    gap = 0.60
    bw = (CW - 2 * gap) / 3
    y0, y1 = 2.10, 3.88
    for i, st in enumerate(s["flow"][:3]):
        x = CX + i * (bw + gap)
        core = i == 1
        d.rect(x, y0, bw, y1 - y0, fill=JADE if core else PALE, line=None if core else BAR)
        d.text(x + 0.22, y0 + 0.15, bw - 0.44, 0.22, st["tag"], size=11, bold=True, color=WHITE if core else JADE,
               anchor="m", ls=15, spc=2.5, ph=not core)
        d.text(x + 0.22, y0 + 0.44, bw - 0.44, 0.38, st["title"], size=18, bold=True,
               color=WHITE if core else DARK, anchor="m", ls=26, ph=not core)
        d.text(x + 0.22, y0 + 0.88, bw - 0.44, 0.84, st["body"], size=14, color=WHITE if core else TEXT, ls=20,
               ph=not core)
        if i < 2:
            d.chevron(x + bw + (gap - 0.26) / 2, (y0 + y1) / 2, w=0.26, h=0.66, fill=JADE)

    section_title(d, 4.06, "The Demo")
    fy, fh, fw = 4.72, 2.20, 4.20
    if s.get("demo_image") and (HERE / s["demo_image"]).exists():
        d.rect(CX, fy, fw, fh, fill=PALE, line=BAR)
        im = Image.open(HERE / s["demo_image"])
        r = min((fw - 0.1) / im.width, (fh - 0.1) / im.height)
        iw, ih = im.width * r, im.height * r
        d.image(HERE / s["demo_image"], CX + (fw - iw) / 2, fy + (fh - ih) / 2, iw, ih, name="Demo screenshot")
    else:
        d.rect(CX, fy, fw, fh, fill=PALE, line=LINE, dash=True, name="Demo screenshot frame")
        d.text(CX + 0.3, fy, fw - 0.6, fh, s["demo_image_hint"], size=13, color=GREY, align="c", anchor="m", ls=20)

    sx = CX + fw + 0.40
    sw = CR - sx
    row = 0.62
    for i, st in enumerate(s["demo_steps"][:3]):
        y = fy + i * row
        d.line(sx, y, CR, y, color=BAR)
        d.text(sx, y + 0.08, 0.60, 0.46, f"{i + 1:02d}", size=22, color=JADE, font="light", anchor="m", ls=30)
        d.text(sx + 0.70, y + 0.07, sw - 0.70, 0.27, st["title"], size=15, bold=True, color=DARK, anchor="m", ls=19)
        d.text(sx + 0.70, y + 0.34, sw - 0.70, 0.23, st["body"], size=13, color=TEXT, anchor="m", ls=16.5)
    d.line(sx, fy + 3 * row, CR, fy + 3 * row, color=BAR)
    ly, lh = fy + fh - 0.30, 0.30
    d.rect(sx, ly, sw, lh, fill=MIST)
    d.text(sx + 0.16, ly, sw - 0.32, lh,
           [[("▶  " + s["demo_link_label"] + "   ", {"color": JADE, "bold": True}), (s["demo_link"], {})]],
           size=12, color=TEXT, anchor="m", ls=17, name="Demo link")
    footer(d, c, 1)


# =============================================================================
# slide 3 - Benefits
# =============================================================================
def slide3(d, c):
    s = c["slide3"]
    d.new_slide()
    page_title(d, "Benefits")
    lead(d, 1.26, s["lead"], "Benefits lead")

    accents = [JADE, JADE_MID, BRONZE]
    gap = 0.40
    cw_ = (CW - 2 * gap) / 3
    y0, y1 = 2.12, 5.50
    for i, b in enumerate(s["benefits"][:3]):
        x = CX + i * (cw_ + gap)
        a = accents[i]
        d.rect(x, y0, cw_, y1 - y0, line=BAR)
        d.rect(x, y0, cw_, 0.08, fill=a)
        ix, iw = x + 0.24, cw_ - 0.48
        d.text(ix, y0 + 0.26, iw, 0.24, b["who"], size=12, bold=True, color=a, anchor="m", ls=16)
        runs = [(b["metric"], {"size": 46, "bold": True, "color": a, "ls": 60})]
        if b.get("unit"):
            runs.append((" " + b["unit"], {"size": 16, "color": GREY}))
        d.text(ix, y0 + 0.56, iw, 0.90, [runs], size=46, anchor="m", ls=60, name=f"Metric {i + 1}")
        d.line(ix, y0 + 1.60, ix + iw, y0 + 1.60, color=BAR)
        d.text(ix, y0 + 1.74, iw, 0.38, b["title"], size=18, bold=True, color=DARK, anchor="m", ls=26)
        d.text(ix, y0 + 2.22, iw, 1.12, b["body"], size=14, color=TEXT, ls=20)

    cy, chh = 5.74, 1.16
    d.rect(CX, cy, CW, chh, fill=JADE, name="Bottom line")
    d.text(CX, cy + 0.15, CW, 0.22, s["closing_label"].upper(), size=11, bold=True, color=WHITE, align="c",
           anchor="m", ls=15, spc=2.5, ph=False)
    d.text(CX + 0.6, cy + 0.40, CW - 1.2, 0.70, s["closing"], size=19, bold=True, color=WHITE, align="c",
           anchor="m", ls=25, ph=False, name="Closing")
    footer(d, c, 2)


def main():
    content = json.loads((HERE / "content.json").read_text(encoding="utf-8"))
    d = Deck()
    slide1(d, content)
    slide2(d, content)
    slide3(d, content)
    ok = d.save()
    todo = sum(1 for v in _walk(content) if is_ph(v))
    if todo:
        print(f"note: {todo} placeholder strings in content.json are still unfilled")
    sys.exit(0 if ok else 1)


def _walk(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v)
    else:
        yield o


if __name__ == "__main__":
    main()
