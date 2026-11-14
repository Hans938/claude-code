# Relink 3 页 PPT

演示版式：全幅 16:9、大字号、每页一条主线，底部是页脚（项目字标 + 页码）。

国泰航空配色主题：翡翠绿 `#005D63` 为主色，配石墨灰文字和暖沙色线条，标题用细体无衬线字。
未使用国泰的 logo（商标），页脚左侧是 RELINK 字标，需要时可自行替换。

| 文件 | 说明 |
| --- | --- |
| `Relink-E097.pptx` | 成品，16:9，所有文字都是可编辑文本框 |
| `content.json` | 全部文案。以 `〔` 开头的字符串是未填的占位符，生成时显示为灰色 |
| `build_deck.py` | 生成脚本 |
| `assets/hero.jpg` | 第 1 页横幅图（AI 生成，翡翠绿尾翼，无品牌标识） |
| `preview/` | 用 Pillow 画的近似预览图，字体与换行以 PowerPoint 实际效果为准 |

## 重新生成

```bash
pip install python-pptx pillow
python build_deck.py
```

改完 `content.json` 后重新运行即可。第 2 页的 Demo 截图：把图片放进 `assets/`，再把
`slide2.demo_image` 设成相对路径（例如 `"assets/demo.png"`）。

预览图需要 Noto CJK 字体，用 `PREVIEW_FONT_DIR` 指向字体目录；找不到字体时只生成 pptx。
