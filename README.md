# readme-design

**用 Claude Code 打磨 GitHub README。** 从项目里找画面，梳理首屏和安装路径，再用独立评分挑出值得留下的版本。

[安装](#安装与使用) · [设计样例](#设计样例) · [工作流程](#工作流程) · [English](README.en.md)

<picture>
<source media="(max-width: 600px)" srcset="assets/hero-mobile.jpg">
<img src="assets/readme-cover.jpg" width="100%" alt="虚构项目浇浇的 README 改版对照。左边是功能清单，右边用植物插画和一句话告诉读者今天该浇哪盆。">
</picture>

[阅读改版前](examples/jiaojiao/before.md) → [阅读改版后](examples/jiaojiao/README.md)

## 安装与使用

先对 Claude Code 说：

```text
安装这个技能：
github.com/Jay1023CN/readme-design
```

然后在目标项目里说「把这个仓库的 README 改好看」。也可以输入 `/readme-design` 来调用技能。

[手动安装、更新和单独使用检查脚本](references/manual.md)

## 设计样例

点开图片读完整的 README。示例项目均为虚构。

<a href="examples/huancheng/README.md"><img src="examples/huancheng/hero.svg" width="100%" alt="换乘：一张地铁线路图，站名是拉代码、测试、打包、发布，列车在线上开"></a>

<p align="center">
<a href="examples/yehang/README.md"><img src="examples/yehang/hero.jpg" width="48%" alt="夜航：深蓝夜色里一块磨砂玻璃，上面三个发光表盘"></a>
<a href="examples/huozi/README.md"><img src="examples/huozi/hero.jpg" width="48%" alt="活字：一盘铅字里嵌着两枚黄铜字"></a>
</p>

**[看全部十八种风格](examples/README.md)**。看中了就说「照地铁图那张，给我的项目做头图」，技能会用你的项目名、颜色和内容生成。配色、字体和制作方法见[风格目录](references/styles.md)。

## 工作流程

1. **读项目，定首屏。** 找到读者最需要知道的事，从项目素材里选头图，确认后再写整页。
2. **小步改稿，看实际渲染。** 想精修就说「打分迭代 5 轮」。每轮改一两处，在桌面和手机宽度下检查浅色和深色版。
3. **独立评分，由你定稿。** 没参与改稿的评审按 100 分表评分，退步就回退。[评分表和评审提示词](references/iterate.md)可以直接复用。

## 使用须知

- 技能会编辑 README、添加图片。在你要求时才提交。
- 十种风格只要 Chrome 或 Edge，另八种需要免费的 [Blender](https://www.blender.org/download/)。
- 私有或未公开的 README 可以用 [离线预览](references/manual.md#离线预览)，不把文字发送给 GitHub。
- 打分迭代会多用额度。只想改文案，可以说「只改文字，不打分」。
- 样例在 macOS 上制作。Windows 和 Linux 尚未验证，字体会有差异。

---

[MIT](LICENSE) · [在 Issues 分享你的改版](https://github.com/Jay1023CN/readme-design/issues) · [English](README.en.md)
