#!/usr/bin/env python3
"""给现成的 SVG 换颜色，让它和头图是一套。

  python3 recolor.py flow.svg                          看它用了哪些颜色
  python3 recolor.py flow.svg flow.svg colors.json     照着 {"#旧颜色": "#新颜色"} 换
  python3 recolor.py flow.svg flow.svg colors.json 10,30,400,350   顺便裁掉四周的空白：左、上、宽、高
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HEX = re.compile(r"#[0-9a-fA-F]{6}\b|rgba?\([^)]*\)")


def key(color):
    return re.sub(r"\s", "", color).lower()


def main():
    if len(sys.argv) not in (2, 4, 5):
        sys.exit(__doc__)
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    parts = re.split(r"(base64,[A-Za-z0-9+/=]+)", text)  # 内嵌的字体和图片不碰
    used = Counter(key(c) for p in parts[::2] for c in HEX.findall(p))
    if len(sys.argv) == 2:
        for color, n in used.most_common():
            print(f"{n:4}  {color}")
        return
    new = {key(a): b for a, b in json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")).items()}
    if set(new) - set(used):
        print("图里没有这些颜色：" + "、".join(sorted(set(new) - set(used))))
    parts[::2] = [HEX.sub(lambda m: new.get(key(m[0]), m[0]), p) for p in parts[::2]]
    if len(sys.argv) == 5:
        x, y, w, h = sys.argv[4].split(",")
        head = re.search(r"<svg[^>]*>", parts[0])[0]
        cut = re.sub(r'viewBox="[^"]*"', f'viewBox="{x} {y} {w} {h}"', re.sub(r'\s(width|height)="[^"]*"', "", head))
        parts[0] = parts[0].replace(head, cut.replace("<svg", f'<svg width="{w}" height="{h}"', 1), 1)
    Path(sys.argv[2]).write_text("".join(parts), encoding="utf-8")
    print(f"换了 {len(set(new) & set(used))} 种颜色：{sys.argv[2]}")


if __name__ == "__main__":
    main()
