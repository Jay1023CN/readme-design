<p align="center"><picture><source media="(max-width: 600px)" srcset="assets/hero-mobile.jpg"><img src="assets/hero.jpg" width="100%" alt="同一个浇水应用的两份 README。改之前是一页标题和参数列表；改之后是一张阳光下的植物头图，加一句话：每天早上只告诉你一件事，今天该浇哪盆"></picture></p>

# readme-design

**一个 Claude Code 技能，把你的 README 改到别人愿意看下去。**

简体中文 · [English](README.en.md)

先对 Claude Code 说：

```text
安装这个技能：
github.com/Jay1023CN/readme-design
```

再打开你的项目，说：

```text
把这个仓库的 README 改好看
```

上面那份 README 的全文：[改之前](examples/jiaojiao/before.md)，[改之后](examples/jiaojiao/README.md)。

## 挑一个你喜欢的样子

<a href="examples/huancheng/README.md"><img src="examples/huancheng/hero.svg" width="100%" alt="换乘：一张地铁线路图，站名是拉代码、测试、打包、发布，列车在线上开"></a>

步骤多的项目，画成一张地铁图。车会开。

<a href="examples/yehang/README.md"><img src="examples/yehang/hero.jpg" width="100%" alt="夜航：深蓝夜色里一块磨砂玻璃，上面三个发光表盘"></a>

看数字的项目，做成夜里亮着的表盘。

<a href="examples/huozi/README.md"><img src="examples/huozi/hero.jpg" width="100%" alt="活字：一盘铅字里嵌着两枚黄铜字"></a>

跟文字有关的，名字就排进一盘铅字里。

**[看全部十八种](examples/README.md)**，每种都配一份完整的 README。看中了就说“照地铁图那张，给我的项目做头图”，名字、颜色和内容会换成你的。

## 它不是一次写完的

它先看你的项目，再做头图，你点头了才往下写。

想改得更细，就说“打分迭代 5 轮”。它每轮只改一两处，请一个没参与改稿的评审打分，变好就留下，变差就退回。你说丑，分数再高也重做。

[评分表和评审的提示词](references/iterate.md)都公开，可以直接拿去用。

## 用之前知道一下

- **不会自己提交。** 它改 README、往仓库里加图，你说了才提交。
- **十种风格只要 Chrome 或 Edge。** 另外八种要装 [Blender](https://www.blender.org/download/)，免费。
- **打分迭代更费额度。** 只想改几句话，就说“只改文字，不打分”。
- **样例是在 macOS 上做的。** Windows 和 Linux 还没试过，字体会不一样。

---

<sub>[手动安装和单独用脚本](references/manual.md) · [MIT](LICENSE) · 改完的 README 欢迎发到 [Issues](https://github.com/Jay1023CN/readme-design/issues)</sub>
