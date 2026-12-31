<p align="center"><img src="hero.jpg" width="100%" alt="驿站：一版邮票，大票上是一只飞鸟，小票是备份完成、有人留言等六种通知"></p>

# 驿站

**电脑上的事办完了，给你的手机寄一封信。**

```bash
curl -d "备份完成" https://你的地址/home
```

手机响一下，就这样。脚本、路由器、智能插座，能发网页请求的都能寄。

## 开一间自己的

```bash
./yizhan serve --port 8080
```

打开它给的网页，用手机扫码，这台手机就能收信了。

## 信怎么走

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="flow-dark.svg"><img src="flow-light.svg" width="560" alt="脚本寄信到驿站，先对口令，再看邮票：平时马上送到手机，贴了夜里不响的留到早上 8 点"></picture></p>

信只经过你自己的机器。手机收到以后，服务器上的那份就删掉。

## 贴哪张邮票

<p align="center"><img src="quiet.jpg" width="100%" alt="四张邮票：普通、留意、马上看、夜里不响"></p>

```bash
curl -H "Stamp: 马上看" \
  -d "硬盘快满了" https://你的地址/home
```

| 邮票 | 手机会怎样 |
|:--|:--|
| 普通 | 安静地出现在通知里 |
| 留意 | 响一声 |
| 马上看 | 一直响，直到你点开 |
| 夜里不响 | 等到早上 8 点再送 |

不贴，就按普通寄。

## 锁好门

放到公网之前，先设一个口令：`./yizhan passwd`。没有口令，知道地址的人都能给你寄信。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。流程图用 [Archify](https://github.com/tt-a1i/archify) 画，再换成邮票的颜色。</sub>
