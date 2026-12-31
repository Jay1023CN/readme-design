# 图片源码

头图、纸条、近景都由配置生成，不在这里。在仓库根目录运行：

```bash
python3 scripts/hero.py examples/tide/hero.json examples/tide/hero.svg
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

桌面头图由 [readme-cover.html](readme-cover.html) 生成。在浏览器打开后按 1440 × 620 截图，导出为 `assets/readme-cover.jpg`。英文版打开 `readme-cover.html#en`，导出为 `assets/readme-cover.en.jpg`。

手机头图是 `readme-hero.html`，把两份 README 的手机截图并排放。先截图，再导出：

```bash
cd examples/_src
python3 ../../scripts/render.py ../jiaojiao/before.md n-b 400 3200
python3 ../../scripts/render.py ../jiaojiao/README.md n-a 400 3200
```

英文版截 `before.en.md` 到 `n-be`，`README.en.md` 到 `n-ae`。然后用浏览器截 `readme-hero.html#m`（英文版 `#m-en`），800 × 1220。

茶杯那张用 `steep.json` 生成。

“榫卯”的盒子由 `box.py` 算出坐标：`python3 box.py ../sunmao`。
