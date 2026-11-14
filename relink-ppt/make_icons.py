#!/usr/bin/env python3
"""Render the icon set in assets/icons/ from the Material Icons Round font (Apache-2.0).

Only needed to add icons; the PNGs are committed. Usage:
    python make_icons.py MaterialIconsRound-Regular.otf MaterialIconsRound-Regular.codepoints [name ...]

Icons are black on transparent; build_deck.py tints them to the accent colour.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEFAULT = ["link", "sync", "hub", "insights", "schedule", "visibility", "groups", "cloud", "flight", "bolt",
           "verified", "trending_up", "savings", "favorite", "security", "speed", "touch_app", "smartphone",
           "public", "thumb_up", "autorenew", "route"]
PX = 256


def main():
    font_path, cp_path, *names = sys.argv[1:]
    codes = dict(line.split() for line in Path(cp_path).read_text().splitlines() if line.strip())
    font = ImageFont.truetype(font_path, PX)
    out = Path(__file__).resolve().parent / "assets" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for name in names or DEFAULT:
        mask = Image.new("L", (PX, PX), 0)
        ImageDraw.Draw(mask).text((PX / 2, PX / 2), chr(int(codes[name], 16)), font=font, fill=255, anchor="mm")
        icon = Image.new("RGBA", (PX, PX), (0, 0, 0, 0))
        icon.putalpha(mask)
        icon.save(out / f"{name}.png", optimize=True)
    print(f"wrote {len(names or DEFAULT)} icons to {out}")


if __name__ == "__main__":
    main()
