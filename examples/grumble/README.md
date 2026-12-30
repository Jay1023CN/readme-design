<p align="center"><img src="hero.jpg" width="100%" alt="Grumble：一页提交记录，被红笔批得很惨，得了 38 分"></p>

# Grumble

**一个 git 钩子。提交信息写得没人看得懂，它就拦下来，再告诉你该补什么。**

```console
$ git commit -m "update"

  啥？
  改了 3 个文件，都在 src/login/。
  试试：修复登录页在 Safari 下白屏
```

## 请它进门

```bash
./grumble install
```

只管当前仓库，从下一次提交开始。赶时间就用 `git commit --no-verify` 溜过去，它不记仇。

## 挑个脾气

<p align="center"><img src="moods.jpg" width="100%" alt="三种脾气：grumpy 说“更新了个啥”，polite 说“能再具体一点吗”，silent 只给省略号"></p>

写进仓库里的 `.grumble.toml`：

```toml
mood = "grumpy"               # 或 polite、silent
min_length = 8
ignore = ["Merge*", "Revert*"]
```

## 怎样才不挨骂

说清楚**改了什么**，再说一句**为什么**。

<p align="center"><img src="pass.jpg" width="100%" alt="写清楚的提交信息得了 98 分，批语：像话"></p>

检查全在本机做，提交内容不会发到任何地方。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。改之前长这样：[before.md](before.md)</sub>
