# 图片源码

- `grumble`、`moods`、`pass`、`comma`、`table`、`keys`、`tide`、`bar`、`sounds`、`mix`、`tiles`、`forces`：用浏览器打开 `.html`，窗口设成 1600 宽、高度见文件开头，截图即可。
- `plants`、`voxel`、`truss`、`today`：先用 Blender 渲染，再打开同名 `.html` 叠文字。
- 首页头图：`hero.py` 渲染，`readme-hero.html` 叠文字。

```bash
blender -b -P scenes.py -- "$PWD/plants-raw.png" 1600 800 64 plants
blender -b -P scenes.py -- "$PWD/voxel-raw.png" 1600 800 64 voxel
blender -b -P scenes.py -- "$PWD/truss-raw.png" 1600 800 64 truss
blender -b -P scenes.py -- "$PWD/fig.png" 520 640 64 plants:fig
blender -b -P scenes.py -- "$PWD/can.png" 760 560 64 plants:can
blender -b -P scenes.py -- "$PWD/cave.png" 1600 720 64 voxel:cave
blender -b -P scenes.py -- "$PWD/close.png" 1600 640 64 truss:c
blender -b -P hero.py -- "$PWD/desktop.png" 1600 800 160 desktop
```

`plants:` 后面还可以是 `pilea` 或 `snake`。在 macOS、Blender 5.2 上用过；文字用系统字体，其他系统上会变样。
