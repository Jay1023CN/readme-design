<p align="center"><img src="hero.jpg" width="100%" alt="口袋矿工：一块切开的体素矿洞，矿工在晶体之间挖矿"></p>

# 口袋矿工

**给周末做小游戏的人：一个文件，就是一个游戏。**

```lua
function update()
  if btn("right") then x = x + 1 end
  if hit(x, y, GEM) then score = score + 1; sfx(1) end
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

<p align="center"><img src="tiles.jpg" width="100%" alt="九个 16 × 16 的图块和一条 16 色调色板"></p>

| 画面 | 颜色 | 图块 | 声音 |
|:-:|:-:|:-:|:-:|
| 200 × 100 | 16 种 | 256 个 | 4 声道 |

就这么多。少，才做得完。

## 第一个下午

<p align="center"><img src="cave.jpg" width="100%" alt="矿工站在矿洞里，身边是青色和粉色的晶体"></p>

1. `./pocket new 我的游戏`，得到一个能走动的小人
2. 按 `F1` 画图块，按 `F2` 写声音
3. `./pocket export`，导出一个网页发给朋友

卡住了就打开 `examples/`，每个例子都不超过 100 行。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。</sub>
