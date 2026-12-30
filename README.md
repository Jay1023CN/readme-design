<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.jpg"><img src="assets/hero.jpg" width="100%" alt="把 README 改好看：一张旧 README 被卷起，露出底下重新设计过的那张"></picture></p>

# readme-design

**一个 Claude Code 技能：把你的 README 改得好看、好懂，每改一版都打分，只留下变好的。**

简体中文 · [English](README.en.md)

## 六种风格，六份完整的 README

<p align="center">
<a href="examples/jiaojiao/README.md"><img src="assets/page-jiaojiao.jpg" width="49%" alt="浇浇：阳光静物"></a>
<a href="examples/pocket-mine/README.md"><img src="assets/page-pocket-mine.jpg" width="49%" alt="口袋矿工：掌机世界"></a>
<a href="examples/grumble/README.md"><img src="assets/page-grumble.jpg" width="49%" alt="Grumble：红笔批改"></a>
<a href="examples/tide/README.md"><img src="assets/page-tide.jpg" width="49%" alt="潮汐：线刻版画"></a>
<a href="examples/comma/README.md"><img src="assets/page-comma.jpg" width="49%" alt="Comma：数据排成的海报"></a>
<a href="examples/beamline/README.md"><img src="assets/page-beamline.jpg" width="49%" alt="Beamline：实体模型"></a>
</p>

点开任意一张，从头读到尾。项目是虚构的，头图、配图、文字、语气是一整套。每种风格的做法写在[风格目录](references/styles.md)里。

## 改之前，改之后

同一个虚构的小工具。左边该有的标题一个不少，看完却记不住；右边一眼就知道它会骂人。

<p align="center">
<a href="examples/grumble/before.md"><img src="assets/page-before.jpg" width="49%" alt="改之前：一份套模板的 README"></a>
<a href="examples/grumble/README.md"><img src="assets/page-grumble.jpg" width="49%" alt="改之后：红笔批改风格的 README"></a>
</p>

看原文：[改之前](examples/grumble/before.md)，[改之后](examples/grumble/README.md)。

## 装上就用

对 Claude Code 说这句话就能装上：

```text
安装这个技能：
github.com/Jay1023CN/readme-design
```

然后打开你的项目，说：

```text
打磨一下这个仓库的 README，打分迭代 5 轮
```

想自己动手装：

```bash
git clone https://github.com/Jay1023CN/readme-design ~/.claude/skills/readme-design
```

新开一个会话，输入 `/readme-design`，能看到它就装好了。更新时在那个目录里 `git pull`。

## 它怎么改

1. **先看项目。** 能不能跑、界面长什么样、谁会来看。
2. **先出头图。** 从项目自己的东西里找画面，你点头了再往下做。
3. **一轮只改一两处。** 看电脑和手机宽度的真实渲染，不只看源码。
4. **换人打分。** 没参与改稿的评审按 100 分表挑毛病，变差就退回上一版。
5. **你来拍板。** 你说丑，分数再高也重做。

| 自明 | 首屏 | 结构 | 安装 | 质感 | 语言 | 事实 |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 20 | 20 | 15 | 15 | 10 | 10 | 10 |

评审的提示词和完整流程在[打分迭代](references/iterate.md)里，可以直接复制。

## 用之前知道一下

- 它会改 README、加图片，并把每一版存进 `iterations/`。它默认不提交，你说了才提交。
- 多轮迭代会多用一些额度。只想改几句话，就说“只改文字，不打分”。
- 其中三种三维风格要装 Blender，另外三种只要有浏览器。
- 分数只用来在几版里挑一版，不保证涨 star。

两个能单独用的脚本。`check.py` 查坏链接、缺图、缺 alt 和图片体积；`render.py` 一次截出电脑、手机、浅色、深色四张图，需要登录过的 `gh` 和 Chrome 或 Edge。

```bash
python3 ~/.claude/skills/readme-design/scripts/check.py README.md --online
python3 ~/.claude/skills/readme-design/scripts/render.py README.md shots
```

---

<sub>[MIT](LICENSE) · 欢迎把你改完的 README 发到 [Issues](https://github.com/Jay1023CN/readme-design/issues)</sub>
