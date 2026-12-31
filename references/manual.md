# 手动安装和单独用脚本

[回首页](../README.md)

## 手动安装

```bash
mkdir -p ~/.claude/skills
cd ~/.claude/skills
git clone https://github.com/Jay1023CN/readme-design
```

新开一个会话，输入 `/readme-design`，能看到它就装好了。更新时在那个目录里运行 `git pull`。

## 自己出一张头图

每张头图背后都是一份配置。这是给泡茶计时器 steep 做的：

<img src="../assets/reuse.jpg" width="100%" alt="深褐色底上，用一排排米色线条刻出的热茶杯，左上角写着 steep">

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

```bash
S=~/.claude/skills/readme-design/scripts
python3 $S/hero.py --new lines > hero.json
python3 $S/hero.py hero.json hero.jpg
```

第一条给你一份能直接出图的配置，改掉名字和颜色再跑第二条。每种风格能改什么，看[风格目录](styles.md)。

想存成会动的 `.svg`，先 `pip install fonttools`。三维风格要 Blender 4.2 以上。

## 检查和截图

```bash
python3 $S/check.py README.md --online
python3 $S/render.py README.md shots
```

`check.py` 查坏链接、缺图、缺 alt 和图片体积。`render.py` 截出电脑、手机、浅色、深色四张图；它要登录过的 `gh`，会把 README 发给 GitHub 转成网页。
