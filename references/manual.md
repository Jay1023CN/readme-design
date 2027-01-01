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
python3 $S/check.py README.md
python3 $S/render.py README.md shots --offline
```

`check.py` 查本地链接、缺图、缺 alt 和图片体积。外链确定可以对外访问时，再加 `--online`。`render.py` 截出电脑、手机、浅色、深色四张图。默认使用 GitHub Markdown API，需要已登录的 `gh`，会把 README 文字发送给 GitHub。只在内容已公开或获准外传时使用默认模式。

### 离线预览

首次安装可选依赖（只用于离线 Markdown 预览，不影响其他出图或检查脚本）：

```bash
python3 -m pip install markdown-it-py nh3
python3 $S/render.py README.md shots --offline
```

离线模式保留常见 Markdown、表格、删除线、`picture` 和仓库内本地图片（无 Git 仓库时限 README 所在目录及子目录）；不调用 GitHub API 或请求远程图片与字体，不执行 README 中的脚本，外链徽章可能留空。其布局近似 GitHub，不表示和正式页面像素一致。HTML 头图仍沿用原来的浏览器渲染路径。

如果自动找不到浏览器，可以指定已有的 Chrome、Edge 或 Chromium：

```bash
README_DESIGN_BROWSER="/path/to/chrome" python3 $S/render.py README.md shots --offline
```

Windows PowerShell 使用 `$env:README_DESIGN_BROWSER = "C:\Program Files\Google\Chrome\Application\chrome.exe"`（改成你的实际路径）。
