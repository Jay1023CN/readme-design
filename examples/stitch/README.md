<p align="center"><img src="hero.jpg" width="100%" alt="Stitch：一块深蓝色毛线织物，名字是一针一针织出来的"></p>

# Stitch

**把几张截图缝成一张长图，重复的部分自动对齐。**

```bash
./stitch 1.png 2.png -o 3.png
```

<p align="center"><img src="sum.jpg" width="100%" alt="毛线织出的算式：1 加 2 等于 3"></p>

## 截图时留一点重叠

往下滚的时候，让上一张的末尾留在下一张的开头，有几行字就够。它靠这几行认出该从哪里接。

找不到重叠，它会停下来告诉你是哪两张，不会硬接。

## 一整个文件夹

```bash
./stitch chat/*.png -o chat.png
```

按文件名排序。顺序不对，就把文件名直接按顺序写出来。

| 想要 | 加上 |
|:--|:--|
| 去掉每张顶上的状态栏 | `--trim-top 120` |
| 横着接 | `--row` |
| 先看接在哪里 | `--dry-run` |

## 图不会离开你的电脑

它不联网。原图只读，结果写进新文件。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。</sub>
