<p align="center"><img src="hero.jpg" width="100%" alt="活字：满盘灰色铅字里，嵌着两枚黄铜大字"></p>

# 活字

**网页上用到哪些汉字，就只加载哪些。**

一套中文字体常常有好几兆。一个首页真正用到的，可能只有几百个字。

```bash
./huozi site/ --font Serif.otf
```

它读一遍 `site/` 里的网页，挑出用过的字，装进一个小字体文件，再写好 `font.css`。

```html
<link rel="stylesheet" href="font.css">
```

## 只拣用得上的

<p align="center"><img src="close.jpg" width="100%" alt="近看两枚黄铜活字，周围是没有用到的铅字"></p>

| 放在哪里的字 | 找得到吗 |
|:--|:--|
| 网页和模板里写好的 | 找得到 |
| 脚本里写好的 | 找得到 |
| 用户输入的、接口返回的 | 找不到，用 `--also` 补上 |

```bash
./huozi site/ --font Serif.otf \
  --also 常用字.txt
```

漏掉的字会用系统字体显示，不会变成方框。

## 用之前看一眼许可证

有些字体不允许修改或裁剪。活字会把字体里写的许可证念给你听，**能不能用，得你自己确认。**

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。</sub>
