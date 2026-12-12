# Fonts

`wqy0.otf` / `wqy1.otf` are **WenQuanYi Micro Hei** (proportional / mono),
extracted from `wqy-microhei.ttc` so ReportLab can register them as TTFs.

- Upstream: https://github.com/anthonyfok/fonts-wqy-microhei
- Licence: Apache License 2.0 (with a GPLv3 alternative; see the upstream
  `LICENSE_Apache2.txt` and `LICENSE_GPLv3.txt`).
- Used by `build_cjk_note.py` to typeset the Chinese FIN3004 revision note.
  The generated PDF embeds a subset of the font, which the Apache-2.0 terms permit.

These files are committed because the PDF cannot be rebuilt without them.
