<p align="center"><img src="hero.svg" width="100%" alt="换乘：一张地铁图，拉代码、测试、打包、发布是站名"></p>

# 换乘

**把一串脚本画成一条线。哪一站断了，就从哪一站接着跑。**

<p><img src="section-1.svg" width="100%" alt="画一条线"></p>

```yaml
# line.yml
发布线:
  - 拉代码: git pull
  - 装依赖: npm ci
  - 检查: npm run lint
  - 测试: npm test
  - 签名: ./sign.sh
  - 打包: npm run build
  - 发布: ./deploy.sh
```

```bash
./huancheng run 发布线
```

一站一条命令，从上往下开。

<p><img src="section-2.svg" width="100%" alt="断了从断的地方接"></p>

<p align="center"><img src="retry.jpg" width="100%" alt="一条线开到“打包”断了，后面的发布还是灰色"></p>

```bash
./huancheng resume
```

前面跑过的不重来。想从别的站上车，就写 `--from 测试`。

两条线用到同一站时，只跑一次，这就是换乘。

<p><img src="section-3.svg" width="100%" alt="坐上第一班"></p>

1. 把 `huancheng` 放进项目，`chmod +x huancheng`
2. `./huancheng new`，它会照着你的项目写好第一条线
3. `./huancheng map`，在浏览器里看整张图

它不管定时。要每晚自己跑，就把 `./huancheng run 发布线` 交给系统的计划任务。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令和数字只作演示。</sub>
