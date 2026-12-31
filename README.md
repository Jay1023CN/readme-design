<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.jpg"><img src="assets/hero.jpg" width="100%" alt="把 README 改好看：一桌打印出来的 README，每张风格都不一样：活字、邮票、剪纸湖底、线刻的海"></picture></p>

# readme-design

**一个 Claude Code 技能：把你的 README 改得好看、好懂。挑一种风格照着做，每改一版都打分，只留下变好的。**

简体中文 · [English](README.en.md)

对 Claude Code 说这句话就能装上：

```text
安装这个技能：
github.com/Jay1023CN/readme-design
```

装好以后，打开你的项目，说：

```text
打磨一下这个仓库的 README，
打分迭代 5 轮
```

<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/before-after-mobile.jpg"><img src="assets/before-after.jpg" width="100%" alt="同一个项目，左边是改之前的 README，全是文字和参数表；右边是改之后，头图、一句话、今天该浇哪盆，一眼看懂"></picture></p>

同一个项目，[改之前](examples/jiaojiao/before.md)和[改之后](examples/jiaojiao/README.md)。

## 十八种风格，十八份完整的 README

**有浏览器就能做。** 前六张是会动的 SVG，存成 SVG 要先 `pip install fonttools`。

<p align="center">
<a href="examples/wangui/README.md"><img src="examples/wangui/hero.svg" width="49%" alt="晚归：远山"></a> <a href="examples/manzhuan/README.md"><img src="examples/manzhuan/hero.svg" width="49%" alt="慢转：唱片"></a>
<a href="examples/tide/README.md"><img src="examples/tide/hero.svg" width="49%" alt="潮汐：线刻版画"></a> <a href="examples/huancheng/README.md"><img src="examples/huancheng/hero.svg" width="49%" alt="换乘：地铁线路图"></a>
<a href="examples/sunmao/README.md"><img src="examples/sunmao/hero.svg" width="49%" alt="榫卯：蓝图"></a> <a href="examples/lianxing/README.md"><img src="examples/lianxing/hero.svg" width="49%" alt="连星：星图"></a>
<a href="examples/yizhan/README.md"><img src="examples/yizhan/hero.jpg" width="49%" alt="驿站：邮票"></a> <a href="examples/yehang/README.md"><img src="examples/yehang/hero.jpg" width="49%" alt="夜航：夜色玻璃"></a>
<a href="examples/dieyin/README.md"><img src="examples/dieyin/hero.jpg" width="49%" alt="叠印：套色印刷"></a> <a href="examples/comma/README.md"><img src="examples/comma/hero.jpg" width="49%" alt="Comma：数据海报"></a>
</p>

**还要装 [Blender](https://www.blender.org/download/)，免费。**

<p align="center">
<a href="examples/jiaojiao/README.md"><img src="examples/jiaojiao/hero.jpg" width="49%" alt="浇浇：阳光静物"></a> <a href="examples/huozi/README.md"><img src="examples/huozi/hero.jpg" width="49%" alt="活字：黄铜活字"></a>
<a href="examples/depths/README.md"><img src="examples/depths/hero.jpg" width="49%" alt="深浅：剪纸地形"></a> <a href="examples/pocket-mine/README.md"><img src="examples/pocket-mine/hero.jpg" width="49%" alt="口袋矿工：掌机"></a>
<a href="examples/stitch/README.md"><img src="examples/stitch/hero.jpg" width="49%" alt="Stitch：毛线编织"></a> <a href="examples/sql-nights/README.md"><img src="examples/sql-nights/hero.jpg" width="49%" alt="七夜：书架"></a>
<a href="examples/beamline/README.md"><img src="examples/beamline/hero.jpg" width="49%" alt="Beamline：实体模型"></a> <a href="examples/grumble/README.md"><img src="examples/grumble/hero.jpg" width="49%" alt="Grumble：红笔批改"></a>
</p>

点开任意一张，都是一份从头到尾的 README：头图、配图、文字、语气是一整套。项目是虚构的。

## 看中哪张，就照着做一张

每张头图背后都是一份配置。比如给一个泡茶计时器，用“潮汐”的线刻风格，放进一个茶杯剪影：

<p align="center"><img src="assets/reuse.jpg" width="100%" alt="深褐色底上，用一排排米色线条刻出的热茶杯，左上角写着 steep"></p>

```json
{
  "style": "lines",
  "name": "steep",
  "image": "cup.svg",
  "ink": "#2b2622",
  "paper": "#f0e6d2",
  "bar": false,
  "size": [1600, 640]
}
```

不用自己写。告诉 Claude Code“照‘潮汐’那张，给我的项目做头图”，它会填好配置、出图、拿给你看。每种风格能改什么，写在[风格目录](references/styles.md)里。

流程图也能做成同一套：[驿站](examples/yizhan/README.md)把四步画成四枚邮票。流程有分支时，这个技能用 [Archify](https://github.com/tt-a1i/archify) 排版，再换成[头图的颜色](examples/_src/flow/flow-light.svg)。

## 自己动手装

不想让 Claude 代劳，就在终端里运行：

```bash
mkdir -p ~/.claude/skills
cd ~/.claude/skills
git clone https://github.com/Jay1023CN/readme-design
```

新开一个会话，输入 `/readme-design`，能看到它就装好了。更新时在那个目录里 `git pull`。

## 它怎么改

1. **先看项目。** 能不能跑、界面长什么样、谁会来看。
2. **先出头图。** 从项目自己的东西里找画面，你点头了再往下做。
3. **一轮只改一两处。** 看电脑和手机宽度的真实渲染，不只看源码。
4. **换人打分。** 没参与改稿的评审按 100 分表挑毛病，变差就退回上一版。
5. **你来拍板。** 你说丑，分数再高也重做。

100 分这样分：看得懂 20，第一屏 20，顺序 15，装得上 15，好看 10，说人话 10，不夸大 10。

评审的提示词和完整流程在[打分迭代](references/iterate.md)里，可以直接复制。

## 用之前知道一下

- 它会改 README、加图片，并把每一版存进 `iterations/`。它默认不提交，你说了才提交。
- 多轮迭代会多用一些额度。只想改几句话，就说“只改文字，不打分”。
- 三维风格要 Blender 4.2 以上，其余只要 Chrome 或 Edge；想存成会动的 SVG，再装一个 `fonttools`。
- 样例在 macOS 上生成。换到 Windows 或 Linux，字体会换成相近的，出图后看一眼。
- 分数只用来在几版里挑一版，不保证涨 star。

三个能单独用的脚本。`hero.py` 按配置出头图、配图、章节条和按钮；`check.py` 查坏链接、缺图、缺 alt 和图片体积；`render.py` 一次截出电脑、手机、浅色、深色四张图，需要登录过的 `gh` 和 Chrome 或 Edge。

```bash
S=~/.claude/skills/readme-design/scripts
python3 $S/hero.py hero.json hero.jpg
python3 $S/check.py README.md --online
python3 $S/render.py README.md shots
```

---

<sub>[MIT](LICENSE) · 欢迎把你改完的 README 发到 [Issues](https://github.com/Jay1023CN/readme-design/issues)</sub>
