"""Small drawing layer over python-pptx.

Every primitive writes a real, editable PowerPoint object and, when CJK preview fonts are
available, also paints an approximation onto a Pillow canvas so the layout can be checked
without PowerPoint. PowerPoint remains the source of truth for fonts and line breaks.

Preview fonts: point PREVIEW_FONT_DIR at a folder containing NotoSansCJKsc-{Regular,Bold,Light}.otf.
"""
import os
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Emu, Inches, Pt

W, H = 13.333, 7.5          # 16:9, inches
S = 144                     # preview px per inch -> 1920x1080
PH = "A3A3A3"               # colour of unfilled placeholder text
TMP = Path(tempfile.gettempdir()) / "relink_deck_build"
TMP.mkdir(exist_ok=True)

FONTS = {  # (latin, east-asian)
    "sans": ("Microsoft YaHei", "Microsoft YaHei"),
    "light": ("Segoe UI Light", "Microsoft YaHei Light"),
    "head": ("Segoe UI", "Microsoft YaHei"),
}

FONT_DIR = Path(os.environ.get("PREVIEW_FONT_DIR", "/tmp/fonts"))
_PREVIEW_FILES = {
    ("sans", False): "NotoSansCJKsc-Regular.otf",
    ("sans", True): "NotoSansCJKsc-Bold.otf",
    ("light", False): "NotoSansCJKsc-Light.otf",
    ("light", True): "NotoSansCJKsc-Regular.otf",
    ("head", False): "NotoSansCJKsc-Regular.otf",
    ("head", True): "NotoSansCJKsc-Bold.otf",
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
    """Strings that start with 〔 are unfilled placeholders."""
    return isinstance(s, str) and s.startswith("〔")


def fit_image(path, w_in, h_in, focus=(0.5, 0.5), dpi=220):
    """Cover-crop an image to the box aspect around a focus point; returns a temp JPEG path."""
    src = Image.open(path).convert("RGB")
    sw, sh = src.size
    aspect = w_in / h_in
    if sw / sh > aspect:
        cw, ch = int(round(sh * aspect)), sh
    else:
        cw, ch = sw, int(round(sw / aspect))
    x0 = min(max(int(round(sw * focus[0] - cw / 2)), 0), sw - cw)
    y0 = min(max(int(round(sh * focus[1] - ch / 2)), 0), sh - ch)
    out = src.crop((x0, y0, x0 + cw, y0 + ch))
    tw = int(round(w_in * dpi))
    if tw != cw:
        out = out.resize((tw, int(round(h_in * dpi))), Image.LANCZOS)
    dst = TMP / f"{Path(path).stem}_{int(w_in * 100)}x{int(h_in * 100)}.jpg"
    out.save(dst, quality=90)
    return dst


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

    def rect(self, x, y, w, h, fill=None, line=None, lw=0.75, dash=False, radius=0.0, name=None):
        """Rectangle; radius (inches) > 0 gives rounded corners, radius >= h/2 gives a pill."""
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
        shp = self.slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        if radius:
            shp.adjustments[0] = min(0.5, radius / min(w, h))
        self._style(shp, fill, line, lw, dash)
        if name:
            shp.name = name
        if self.draw:
            box = [x * S, y * S, (x + w) * S, (y + h) * S]
            px = max(1, round(lw / 72 * S))
            rad = min(radius, min(w, h) / 2) * S
            if line and dash:
                if fill:
                    self.draw.rectangle(box, fill=rgb(fill))
                self._dashed_box(box, rgb(line), px)
            elif rad:
                self.draw.rounded_rectangle(box, radius=rad, fill=rgb(fill) if fill else None,
                                            outline=rgb(line) if line else None, width=px)
            else:
                self.draw.rectangle(box, fill=rgb(fill) if fill else None,
                                    outline=rgb(line) if line else None, width=px)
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

    def dot(self, cx, cy, d, fill, name=None):
        shp = self.slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - d / 2), Inches(cy - d / 2), Inches(d), Inches(d))
        self._style(shp, fill, None, 0, False)
        if name:
            shp.name = name
        if self.draw:
            self.draw.ellipse([(cx - d / 2) * S, (cy - d / 2) * S, (cx + d / 2) * S, (cy + d / 2) * S], fill=rgb(fill))
        return shp

    def line(self, x1, y1, x2, y2, color, lw=0.75, arrow=None):
        """Straight line. arrow: None | 'end' | 'both'."""
        ln = self.slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        ln.line.color.rgb = RGBColor.from_string(color)
        ln.line.width = Pt(lw)
        if arrow:
            ln_el = ln.line._get_or_add_ln()
            for tag in (("a:headEnd", "a:tailEnd") if arrow == "both" else ("a:tailEnd",)):
                el = OxmlElement(tag)
                el.set("type", "triangle")
                el.set("w", "med")
                el.set("len", "med")
                ln_el.append(el)
        if self.draw:
            px = max(1, round(lw / 72 * S))
            self.draw.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=rgb(color), width=px)
            if arrow:
                length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
                ux, uy = (x2 - x1) / length, (y2 - y1) / length
                a = 0.10
                ends = [(x2, y2, ux, uy)] + ([(x1, y1, -ux, -uy)] if arrow == "both" else [])
                for ex, ey, vx, vy in ends:
                    bx, by = ex - vx * a, ey - vy * a
                    pts = [(ex, ey), (bx - vy * a * 0.45, by + vx * a * 0.45), (bx + vy * a * 0.45, by - vx * a * 0.45)]
                    self.draw.polygon([(px_ * S, py_ * S) for px_, py_ in pts], fill=rgb(color))
        return ln

    def image(self, path, x, y, w, h, focus=None, radius=0.0, name=None):
        """Picture. With focus=(fx, fy) the source is cover-cropped to the box first."""
        if focus is not None:
            path = fit_image(path, w, h, focus)
        pic = self.slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        if radius:
            pic.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
            geom = pic._element.spPr.find(qn("a:prstGeom"))
            av = geom.find(qn("a:avLst"))
            if av is None:
                av = OxmlElement("a:avLst")
                geom.append(av)
            gd = OxmlElement("a:gd")
            gd.set("name", "adj")
            gd.set("fmla", f"val {int(min(0.5, radius / min(w, h)) * 100000)}")
            av.append(gd)
        if name:
            pic.name = name
        if self.draw:
            size = (int(round(w * S)), int(round(h * S)))
            src = Image.open(path)
            has_alpha = src.mode in ("RGBA", "LA") or "transparency" in src.info
            im = src.convert("RGBA" if has_alpha else "RGB").resize(size, Image.LANCZOS)
            mask = im.getchannel("A") if has_alpha else None      # translucent PNGs blend into the preview
            if radius:
                rmask = Image.new("L", size, 0)
                ImageDraw.Draw(rmask).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius * S, fill=255)
                mask = ImageChops.multiply(mask, rmask) if mask else rmask
            self.img.paste(im.convert("RGB"), (int(round(x * S)), int(round(y * S))), mask)
        return pic

    def donut(self, x, y, d, percent, color, rest="E7E2D6", hole=74, name=None):
        """Editable doughnut chart showing `percent` (0-100, or None for an empty ring)."""
        p = 0.0 if percent is None else max(0.0, min(100.0, float(percent)))
        data = CategoryChartData()
        data.categories = ["value", "rest"]
        data.add_series("share", (p, 100.0 - p))
        gf = self.slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(x), Inches(y), Inches(d), Inches(d), data)
        if name:
            gf.name = name
        chart = gf.chart
        chart.has_legend = False
        chart.has_title = False
        plot = chart.plots[0]
        plot.has_data_labels = False
        for idx, col in enumerate((color, rest)):
            pt = plot.series[0].points[idx]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = RGBColor.from_string(col)
            pt.format.line.fill.background()
        hs = plot._element.find(qn("c:holeSize"))
        if hs is not None:
            hs.set("val", str(hole))
        # let the ring fill the frame instead of PowerPoint's default padded layout
        plot_area = chart._chartSpace.chart.plotArea
        layout = plot_area.find(qn("c:layout"))
        if layout is None:
            layout = OxmlElement("c:layout")
            plot_area.insert(0, layout)
        for child in list(layout):
            layout.remove(child)
        ml = OxmlElement("c:manualLayout")
        for tag, val in (("c:layoutTarget", "inner"), ("c:xMode", "edge"), ("c:yMode", "edge"),
                         ("c:x", "0.02"), ("c:y", "0.02"), ("c:w", "0.96"), ("c:h", "0.96")):
            el = OxmlElement(tag)
            el.set("val", val)
            ml.append(el)
        layout.append(ml)
        if self.draw:
            m = d * 0.02
            box = [(x + m) * S, (y + m) * S, (x + d - m) * S, (y + d - m) * S]
            self.draw.ellipse(box, fill=rgb(rest))
            if p > 0:
                self.draw.pieslice(box, start=-90, end=-90 + 360 * p / 100, fill=rgb(color))
            r_in = (d - 2 * m) / 2 * hole / 100
            cx, cy = x + d / 2, y + d / 2
            self.draw.ellipse([(cx - r_in) * S, (cy - r_in) * S, (cx + r_in) * S, (cy + r_in) * S], fill="white")
        return gf

    # -- text -----------------------------------------------------------------
    def text(self, x, y, w, h, paras, size=10, color="454545", bold=False, font="sans", align="l",
             anchor="t", ls=None, spc=0.0, ph=True, vert=False, name=None):
        """paras: str | [str | [(text, {size,color,bold}), ...]].
        A str paragraph wraps; a list-of-runs paragraph is a single line.
        vert=True sets East-Asian vertical text (top to bottom)."""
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
        if vert:
            tf._txBody.find(qn("a:bodyPr")).set("vert", "eaVert")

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
                f.italic = False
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
            if vert:
                self._preview_vertical(x, y, w, h, norm, size, color, bold, font, spc, ph)
            else:
                self._preview_text(x, y, w, h, norm, size, color, bold, font, align, anchor, ls, spc, ph)
        return tb

    def _preview_vertical(self, x, y, w, h, norm, size, color, bold, font, spc, ph):
        txt = "".join(r[0] for runs, _ in norm for r in runs)
        fnt = pfont(font, bold, size)
        col = PH if (ph and is_ph(txt)) else color
        step = (size * 1.04 + spc) / 72 * S
        total = step * len(txt)
        if total > h * S + 2:
            self._warn(f"vertical text too long ({total / S:.2f}in > {h:.2f}in): {txt[:20]}")
        cy = y * S + (h * S - total) / 2
        cx = (x + w / 2) * S
        for ch in txt:
            self.draw.text((cx, cy + step / 2), ch, font=fnt, fill=rgb(col), anchor="mm")
            cy += step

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
    def save(self, out, preview_dir):
        self.prs.save(out)
        print(f"wrote {out.name}  ({len(self.prs.slides)} slides)")
        if self.previews:
            preview_dir.mkdir(exist_ok=True)
            for i, im in enumerate(self.previews, 1):
                im.save(preview_dir / f"slide-{i}.png", optimize=True)
            print(f"wrote {preview_dir.name}/slide-1..{len(self.previews)}.png (approximate rendering)")
        else:
            print("preview skipped: CJK preview fonts not found (set PREVIEW_FONT_DIR)")
        for wmsg in self.warnings:
            print("WARNING:", wmsg)
        return not self.warnings
