<p align="center"><img src="hero.jpg" width="100%" alt="Grumble：桌上一页提交记录，被红笔批得很惨，得了 38 分"></p>

# Grumble

**一个 git 钩子。提交信息写得没人看得懂，它就拦下来，再告诉你该补什么。**

```console
$ git commit -m "update"

  啥？
  改了 3 个文件，都在 src/login/。
  说说：login 里修了什么？
```

## 请它进门

从 Releases 下载 `grumble`，放进你的仓库，运行一次：

```bash
./grumble install
```

只管当前仓库，从下一次提交开始。赶时间就用 `git commit --no-verify` 溜过去，它不记仇。

## 挑个脾气

<p align="center"><img src="moods.jpg" width="100%" alt="三种脾气：grumpy 说“更新了个啥”，polite 说“能再具体一点吗”，silent 只给省略号"></p>

写进仓库里的 `.grumble.toml`：

```toml
# grumpy、polite 或 silent
mood = "grumpy"
min_length = 8
ignore = ["Merge*", "Revert*"]
```

## 怎样才不挨骂

说清楚**改了什么**，再说一句**为什么**。

<p align="center"><img src="pass.jpg" width="100%" alt="写清楚的提交信息得了 98 分，批语：像话"></p>

检查全在本机做，提交内容不会发到任何地方。

用 Go 写成，只依赖 git。MIT 许可证。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。改之前长这样：[before.md](before.md)</sub>
