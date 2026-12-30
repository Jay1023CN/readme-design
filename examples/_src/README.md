# 图片源码

不用 Blender 的：`grumble`、`moods`、`pass`、`comma`、`table`、`keys`、`tide`、`bar`、`sounds`、`mix`、`tiles`、`forces`。高度见各文件开头。

```bash
python3 ../../scripts/render.py tide.html tide.png 1600 800
```

要 Blender 的：先渲染，再用同样的命令导出 `plants`、`console`、`truss`、`today`、`steps` 五个 `.html`，文字是在那一步叠上去的。

```bash
r() { blender -b -P scenes.py -- "$PWD/$1" $2 $3 64 $4; }
r plants-raw.png 1600 800 plants
r today-raw.png 1600 560 plants:today
r fig.png 520 640 plants:fig
r pilea.png 520 640 plants:pilea
r snake.png 520 640 plants:snake
r console-raw.png 1600 800 console
r s1.png 960 600 console:s1
r s2.png 960 600 console:s2
r s3.png 960 600 console:s3
r truss-raw.png 1600 800 truss
r close.png 1600 640 truss:c
```

首页头图：

```bash
blender -b -P hero.py -- "$PWD/desktop.png" 1600 800 160 desktop
blender -b -P hero.py -- "$PWD/mobile.png" 800 900 160 mobile
```

再在浏览器里打开 `readme-hero.html#d`（手机版 `#m`，英文加 `-en`）截图。

在 macOS、Blender 5.2 上用过。文字用系统字体，其他系统上会变样。
