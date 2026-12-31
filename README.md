# readme-design

**用 Claude Code 打磨 GitHub README。** 从项目里找画面，梳理首屏和安装路径，再用独立评分挑出值得留下的版本。

[安装](#安装与使用) · [设计样例](#设计样例) · [工作流程](#工作流程) · [English](README.en.md)

<a href="#设计样例"><img src="assets/readme-cover.jpg" width="100%" alt="虚构项目浇浇的 README 改版对照：左边是功能清单，右边用一张植物插画和一句话告诉读者今天该浇哪盆"></a>

[阅读改版前](examples/jiaojiao/before.md) → [阅读改版后](examples/jiaojiao/README.md)

## 安装与使用

在终端安装到 Claude Code 的个人技能目录：

```bash
git clone https://github.com/Jay1023CN/readme-design ~/.claude/skills/readme-design
```

也可以对 Claude Code 说「安装这个技能：github.com/Jay1023CN/readme-design」。安装后，在目标项目开一个新会话，输入 `/readme-design`，再给出任务：

```text
打磨一下这个仓库的 README，打分迭代 5 轮。
```

更新技能时，在安装目录运行 `git pull`。

## 设计样例

点开图片读完整的 README。六个项目都是虚构的，每个示例都有一套头图、配图和文案。

<p align="center">
<a href="examples/jiaojiao/README.md"><img src="examples/jiaojiao/hero.jpg" width="48%" alt="浇浇 · 阳光静物"></a>
<a href="examples/pocket-mine/README.md"><img src="examples/pocket-mine/hero.jpg" width="48%" alt="口袋矿工 · 掌机世界"></a>
</p>

<p align="center">
<a href="examples/grumble/README.md"><img src="examples/grumble/hero.jpg" width="48%" alt="Grumble · 红笔批改"></a>
<a href="examples/tide/README.md"><img src="examples/tide/hero.jpg" width="48%" alt="潮汐 · 线刻版画"></a>
</p>

<p align="center">
<a href="examples/comma/README.md"><img src="examples/comma/hero.jpg" width="48%" alt="Comma · 数据海报"></a>
<a href="examples/beamline/README.md"><img src="examples/beamline/hero.jpg" width="48%" alt="Beamline · 实体模型"></a>
</p>

每种风格的配色、字体和制作方法见[风格目录](references/styles.md)。静物、掌机和实体模型需要 Blender，其余三种可以用浏览器制作。

## 工作流程

1. **读项目，定首屏。** 找到读者最需要知道的事和最该点的入口，从项目自己的素材里选头图，确认后再做整页。
2. **小步改稿，看实际渲染。** 每轮改一两处，用电脑和手机宽度检查浅色及深色版。
3. **独立评分，由你定稿。** 没参与改稿的评审按 100 分表评分。退步就回退，最终选哪一版由你决定。评审提示词和权重见[打分迭代](references/iterate.md)。

多轮迭代会消耗更多额度，每版稿件会存进 `iterations/`。想快速改几句，可以说「只改文字，不打分」。技能只在你要求时提交改动。评分用于比较稿件。

## 单独使用检查脚本

`check.py` 检查链接、图片、替代文本和图片体积。 `render.py` 导出电脑和手机的浅色、深色截图，需要已登录的 `gh` 和 Chrome、Chromium 或 Edge。

```bash
python3 ~/.claude/skills/readme-design/scripts/check.py README.md --online
python3 ~/.claude/skills/readme-design/scripts/render.py README.md shots
```

---

[MIT](LICENSE) · [在 Issues 分享你的改版](https://github.com/Jay1023CN/readme-design/issues) · [English](README.en.md)
