<p align="center"><img src="hero.jpg" width="100%" alt="口袋矿工：一台灰白色掌机，屏幕里是像素画的夜晚，木屋下面藏着一座矿洞"></p>

# 口袋矿工

**周末就能做完一个像素小游戏的引擎。一个文件，就是一个小世界。**

```lua
function update()
  if btn("right") then x = x + 1 end
  if hit(x, y, GEM) then sfx(1) end
end

function draw()
  map(cave)
  spr(MINER, x, y)
end
```

```bash
./pocket mine.lua
```

保存文件，画面立刻跟着变。

## 你的全部家当

<p align="center"><img src="tiles.jpg" width="100%" alt="九种方块和道具，一条 16 色调色板"></p>

| 屏幕 | 颜色 | 方块 | 声音 |
|:-:|:-:|:-:|:-:|
| 200 × 120 | 16 种 | 64 种 | 4 声道 |

就这么多。少，才做得完。

## 第一个下午

<p align="center"><img src="steps.jpg" width="100%" alt="三步：会走的小人，画几种方块，挖出一座矿"></p>

1. `./pocket new 我的游戏`，得到一个会走的小人
2. 按 `F1` 画方块，摆出房子和树
3. 往下挖，藏几颗晶体，再用 `./pocket export` 导出网页发给朋友

卡住了就打开 `examples/`，每个例子都不超过 100 行。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。</sub>
