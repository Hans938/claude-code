# Relink 3 页 PPT

国泰航空配色主题：翡翠绿 `#005D63` 为主色，配石墨灰文字、暖沙色线条，以及浅翡翠、沙金、灰蓝三个分类色。
标题用细体无衬线字。未使用国泰的 logo 和官方图片（商标与版权），配图均为 AI 生成、无品牌标识。

三页的版式分别参考三张报告页的设计：

| 页 | 内容 | 版式 |
| --- | --- | --- |
| 1 | The Headline & The Problem | 天空背景；左右两块文字挂在中线上；带彩色标签的条目；底部光晕与一句话 |
| 2 | The Solution & The Demo | 方案全景图（连线、分区色块、竖条、描边框）；演示步骤四宫格与截图框 |
| 3 | Benefits | 总览表：分组横条、带色条和配图的列、左侧行标题、环形图 |

## 文件

| 文件 | 说明 |
| --- | --- |
| `Relink-E097.pptx` | 成品，16:9；文字是可编辑文本框，环形图是可编辑图表 |
| `content.json` | 全部文案。以 `〔` 开头的字符串是未填的占位符，生成时显示为灰色（深色底上为白色） |
| `build_deck.py` | 三页的版式 |
| `deckkit.py` | 绘图层：同时写入 pptx 并画近似预览图 |
| `assets/` | 配图 |
| `preview/` | 用 Pillow 画的近似预览图，字体与换行以 PowerPoint 实际效果为准 |

## 重新生成

```bash
pip install python-pptx pillow
python build_deck.py
```

改完 `content.json` 后重新运行即可。

- 第 2 页 Demo 截图：把图片放进 `assets/`，把 `slide2.demo_image` 设成相对路径（例如 `"assets/demo.png"`）。
- 第 3 页配图：改每列的 `image`；`focus` 是裁剪中心（0–1）。
- 第 3 页环形图：`percent` 填 0–100 的数字，`metric` 是圆心显示的文字；`percent` 为 `null` 时是空环。

预览图需要 Noto CJK 字体，用 `PREVIEW_FONT_DIR` 指向字体目录；找不到字体时只生成 pptx。
