<p align="center"><img src="hero.jpg" width="100%" alt="Beamline：一座深色细杆搭成的拱桥模型，中间压着黄铜砝码，拱顶一根红色杆件被压弯"></p>

# Beamline

**二维桁架计算库。给出形状和荷载，它算出每根杆的内力，并指出最危险的一根。**

```python
from beamline import Truss

t = Truss.arch(
    span=40, rise=7.2,   # m
    panels=10,
)
t.load("B5", fy=-120)    # kN
r = t.solve()

r.worst      # T5–T6，受压 167.1 kN
r.draw("bridge.svg")
```

把 `beamline.py` 放进项目就能用，不依赖别的库。

## 一眼看懂受力

<p align="center"><img src="forces.jpg" width="100%" alt="内力图：上弦受压为红色，下弦受拉为蓝色，线越粗力越大"></p>

线越粗，力越大。上面的例子里，拱顶两根弦杆最吃力：

| 杆件 | 内力 | |
|:--|--:|:--|
| T5–T6、T4–T5 | −167.1 kN | 受压 |
| B4–B5、B5–B6 | +138.9 kN | 受拉 |
| T4–B5、B5–T6 | +55.5 kN | 受拉 |

两端支座各承担 60 kN，加起来正好是 120。

## 先说好哪里不能信它

<p align="center"><img src="close.jpg" width="100%" alt="近看拱顶那根被压弯的红色杆件"></p>

压杆会不会像图里这样突然弯掉，它算不出来。

- **算得了**：静定和超静定平面桁架、支座沉降、温度变化。
- **算不了**：压杆失稳、节点刚度、疲劳、动力响应。

它找得到最吃力的杆，判断不了这根杆会不会先失稳。**不能代替结构工程师的复核。**

## 约定

长度用 m，力用 kN；向右、向上为正，受拉为正。

---

<sub>[readme-design](../../README.md) 的样例。项目是虚构的，命令只作演示；内力数字是按图上的结构真算出来的。</sub>
