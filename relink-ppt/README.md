# Relink 3 页 PPT

当前版本是 `Relink-E097-v3.pptx`：大图、留白、两行式标题和渐变卡片的版式，强调色用国泰的翡翠绿 `#005D63`。
未使用国泰的 logo 和官方图片（商标与版权），配图均为 AI 生成、无品牌标识。

| 页 | 内容 | 版式 |
| --- | --- | --- |
| 1 | The Headline & The Problem | 全幅停机坪照片；左侧两行标题、小图和一句话标题；右侧带横线的痛点栏和半透明提示卡 |
| 2 | The Solution & The Demo | 浅色底加一条大弧线；左侧标题和三行图标条目；右侧 Demo 大图框和浮动的流程卡 |
| 3 | Benefits | 淡化的航站楼照片；标题和概述；四张渐变数据卡；右下角一句话收尾 |

## 文件

| 文件 | 说明 |
| --- | --- |
| `Relink-E097-v3.pptx` | 成品（当前版本），16:9。文字都是可编辑文本框；背景、卡片和图标是图片 |
| `Relink-E097-v2.pptx`、`Relink-E097.pptx` | 前两版（报告式版式），留作对照；当前脚本不再生成它们 |
| `content.json` | 全部文案。以 `〔` 开头的字符串是未填的占位符，生成时显示为灰色 |
| `build_deck.py` | 三页的版式 |
| `deckkit.py` | 绘图层：同时写入 pptx 并画近似预览图 |
| `make_icons.py` | 从 Material Icons Round 字体（Apache-2.0）生成 `assets/icons/` 里的图标，只在新增图标时需要 |
| `assets/` | 配图和图标。`v3_*.jpg` 与 `thumb_gate.jpg` 用于当前版本，其余是前两版的配图 |
| `preview/` | 用 Pillow 画的近似预览图，字体与换行以 PowerPoint 实际效果为准 |

## 重新生成

```bash
pip install python-pptx pillow
python build_deck.py
```

改完 `content.json` 后重新运行即可；文字放不下时脚本会打印 `WARNING` 并以非零状态退出。

- 颜色：`meta.accent` 是强调色，`meta.accent_soft` 是卡片和背景用的浅色。
- 标题：每页的 `title` 是两行，第一行粗体强调色，第二行细体。
- 第 1 页：`problems` 最多 4 项，每行两项。
- 第 2 页 Demo 截图：把图片放进 `assets/`，把 `slide2.demo_image` 设成相对路径（例如 `"assets/demo.png"`），截图会完整显示在白色框里；为 `null` 时显示占位照片。
- 图标：`icon` 填 `assets/icons/` 里的文件名（不带 `.png`），例如 `link`、`sync`、`insights`、`schedule`、`groups`、`verified`。
- 第 3 页背景：`slide3.crop` 可以指定照片的裁剪框 `[左, 上, 右, 下]`（像素）。

预览图需要 Noto CJK 字体，用 `PREVIEW_FONT_DIR` 指向字体目录；找不到字体时只生成 pptx。
