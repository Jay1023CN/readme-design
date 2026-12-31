# 图片源码

头图、纸条、近景都由配置生成，不在这里。在仓库根目录运行：

```bash
python3 scripts/hero.py examples/tide/hero.json examples/tide/hero.jpg
```

这里放的是手画的正文配图，改完用同一个脚本导出：

```bash
python3 scripts/render.py examples/_src/sounds.html examples/tide/sounds.jpg 1600 420
```

| 文件 | 尺寸 | 用在 |
|:--|:--|:--|
| `bar.html`、`sounds.html` | 1600 × 420 | 潮汐 |
| `mix.html` | 1600 × 560 | 潮汐 |
| `keys.html` | 1600 × 460 | Comma |
| `table.html` | 1600 × 720 | Comma |
| `forces.html` | 1600 × 720 | Beamline |
| `tiles.html` | 1600 × 520 | 口袋矿工 |
| `steps.html` | 1600 × 470 | 口袋矿工 |
| `screen.html` | 1600 × 960 | 口袋矿工的像素画，地址后加 `#1`、`#2`、`#3` 是三个阶段 |

`steps.html` 要先把三个阶段截成 `px1.png`、`px2.png`、`px3.png`，和它放在一起。

## 首页的图

1. 把每份样例 README 截成 1248 宽，放到 `t-名字/desktop-light.png`。
2. 截出上半截 1248 × 1560，存成 `pages/名字.png`。
3. 渲染，再在浏览器里叠字：

```bash
blender -b -P hero.py -- "$PWD/pages" "$PWD/d.png" 1600 800 140 d
blender -b -P hero.py -- "$PWD/pages" "$PWD/m.png" 800 900 140 m
```

然后截 `readme-hero.html#d`，手机版是 `#m`，英文版加 `-en`。

“改之前、改之后”那张截 `before-after.html`，尺寸 1600 × 1120。茶杯那张用 `steep.json` 生成。

“榫卯”的盒子由 `box.py` 算出坐标：`python3 box.py ../sunmao`。
