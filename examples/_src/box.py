#!/usr/bin/env python3
"""画一只拆开的指接盒子，写成蓝图风格的配置：python3 box.py 输出目录"""
import json
import math
import sys
from pathlib import Path

W, D, H, T = 300, 220, 200, 24  # 宽、深、高、板厚
view = [0, 0, 1]


def iso(x, y, z):
    return (view[0] + (x - y) * math.cos(math.pi / 6) * view[2], view[1] + ((x + y) / 2 - z) * view[2])


def outline(a, b, na, nb, cut):
    """带齿的矩形。cut 为真时，角上那一格是缺口"""
    def side(length, n):
        s = length / n
        return [(u, T if (i + cut) % 2 else 0) for i in range(n) for u in (i * s, (i + 1) * s)]
    sides = [[(u, h) for u, h in side(a, na)], [(a - h, v) for v, h in side(b, nb)], [(a - u, b - h) for u, h in side(a, na)], [(h, b - v) for v, h in side(b, nb)]]
    if cut:  # 两边都是缺口的角，收成一个点
        for i, corner in enumerate([(a - T, T), (a - T, b - T), (T, b - T), (T, T)]):
            sides[i][-1] = corner
            sides[(i + 1) % 4].pop(0)
    return [p for s in sides for p in s]


def plate(points, place):
    front, back = [place(u, v, 0) for u, v in points], [place(u, v, T) for u, v in points]
    path = lambda q: "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in q) + "Z"
    ties = "".join(f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}" for a, b in zip(front, back))
    return [dict(path=path(back), solid=True, width=2), dict(path=ties, width=2), dict(path=path(front), solid=True, width=4)], front + back


def draw():
    parts = [plate(outline(W, D, 7, 5, 1), lambda u, v, t: iso(u - 40, v - 40, H + 95 - t)),
             plate(outline(D, H, 5, 5, 1), lambda u, v, t: iso(W + 60 - t, D - u, v)),
             plate(outline(W, H, 7, 5, 0), lambda u, v, t: iso(u, D + 60 - t, v))]
    return [d for p, _ in parts for d in p], [q for _, pts in parts for q in pts]


_, pts = draw()
xs, ys = [p[0] for p in pts], [p[1] for p in pts]
k = 640 / (max(ys) - min(ys))
view[:] = [1130 - (min(xs) + max(xs)) / 2 * k, 385 - (min(ys) + max(ys)) / 2 * k, k]
drawing, _ = draw()
line = lambda a, b, text: [round(n) for n in (*iso(*a), *iso(*b))] + [text]
dims = [line((0, D + 105, 0), (W, D + 105, 0), str(W)), line((-45, D + 105, 0), (-45, D + 105, H), str(H)), line((W + 105, D, 0), (W + 105, 0, 0), str(D))]
base = dict(style="blueprint", name="榫卯", drawing=drawing, dims=dims)
out = Path(sys.argv[1])


def corner():
    """近看一个角：右边那块板插进去一半"""
    w, d, t, tooth, n, gap = 560, 430, 74, 96, 5, 46
    p = lambda x, y, z: ((x - y) * math.cos(math.pi / 6), (x + y) / 2 - z)
    path = lambda *q: "M" + "L".join("%.0f %.0f" % p(*c) for c in q) + "Z"
    face = lambda q, **k: dict(path=path(*q), solid=True, width=5, **k)
    top, items = n * tooth, []
    a, b, side = w - t, d - t, w + gap
    items += [face([(0, b, top), (a, b, top), (a, d, top), (0, d, top)]), face([(a + gap, 0, top), (side, 0, top), (side, b, top), (a + gap, b, top)])]
    for i in range(n):
        z, up, ours = i * tooth, (i + 1) * tooth, i % 2 == 0
        if ours:  # 左边这块板的齿，用重点色
            items += [face([(w, b, z), (w, d, z), (w, d, up), (w, b, up)], fill="#d9a860"), face([(a, b, up), (w, b, up), (w, d, up), (a, d, up)], fill="#f3c37a")]
        else:
            items += [face([(a + gap, d, z), (side, d, z), (side, d, up), (a + gap, d, up)]), face([(a + gap, b, up), (side, b, up), (side, d, up), (a + gap, d, up)])]
    front, right = [(0, d, 0)], [(side, 0, 0)]
    for i in range(n):
        front += [(w if i % 2 == 0 else a, d, i * tooth), (w if i % 2 == 0 else a, d, (i + 1) * tooth)]
        right += [(side, b if i % 2 == 0 else d, i * tooth), (side, b if i % 2 == 0 else d, (i + 1) * tooth)]
    items += [face(front + [(0, d, top)]), face(right + [(side, 0, top)])]
    return items, p(w, d, top * .55)


teeth, (cx, cy) = corner()
(out / "hero.json").write_text(json.dumps(base, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
close = {**base, "title": None, "dims": [], "trace": False, "size": [1600, 640], "drawing": teeth, "view": [round(cx), round(cy) - 50, .92]}
(out / "close.json").write_text(json.dumps(close, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
