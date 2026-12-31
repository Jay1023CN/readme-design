<p align="center"><img src="hero.jpg" width="100%" alt="Comma：满屏 CSV 数据里浮现出一个红色的巨大逗号"></p>

# Comma

**在终端里翻大 CSV。文件再大，第一屏也马上出来。**

```bash
./comma orders.csv
```

只有一个文件。从 Releases 下载 `comma`，不用安装就能跑。

<p align="center"><img src="table.jpg" width="100%" alt="按 total 从大到小排好的表格，缺数的一行标成红色"></p>

缺数、错列的行标红，**不会悄悄丢掉**。

## 五个键，够了

<p align="center"><img src="keys.jpg" width="100%" alt="斜杠搜索，s 排序，f 筛选，w 另存，q 退出"></p>

## 为什么不用等

先读屏幕上要显示的那几行，剩下的在后台慢慢建索引。

- **原文件**只读，永远不改。
- **编码**自动识别，认错了用 `--encoding` 指定。
- **引号没闭合**，直接指出是哪一行。

## 不打开界面也能用

```bash
./comma orders.csv \
  --where "total > 500" > big.csv
```

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。</sub>
