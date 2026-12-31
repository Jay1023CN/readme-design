#!/usr/bin/env python3
"""把浏览器记下的图形写成 SVG，字全部转成轮廓。

GitHub 上的 SVG 用不了自带字体，换台电脑字就变样。转成轮廓以后，在哪里看都一样，放大也不糊。
由 hero.py 调用，不用单独运行。要装 fonttools：pip install fonttools
"""
import glob
import logging
import os
import re
from functools import lru_cache
from html import escape

logging.getLogger("fontTools").setLevel(logging.ERROR)
MAC, NOTO, WIN = "/System/Library/", "/usr/share/fonts/**/", os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "")
FILES = {
    "PingFang SC": [MAC + "Fonts/PingFang.ttc", MAC + "AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/PingFang.ttc"],
    "Hiragino Sans GB": [MAC + "Fonts/Hiragino Sans GB.ttc"],
    "Songti SC": [MAC + "Fonts/Supplemental/Songti.ttc"],
    "Yuanti SC": [MAC + "AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Yuanti.ttc"],
    "Helvetica Neue": [MAC + "Fonts/HelveticaNeue.ttc"],
    "Avenir Next": [MAC + "Fonts/Avenir Next.ttc"],
    "Baskerville": [MAC + "Fonts/Supplemental/Baskerville.ttc"],
    "Microsoft YaHei UI": [WIN + "msyh*.ttc"], "SimSun": [WIN + "simsun.ttc"], "Segoe UI": [WIN + "segoeui*.ttf", WIN + "seguisb.ttf"], "Arial": [WIN + "arial*.ttf", MAC + "Fonts/Supplemental/Arial*.ttf"],
    "Georgia": [WIN + "georgia*.ttf", MAC + "Fonts/Supplemental/Georgia*.ttf"],
    "Noto Sans CJK SC": [NOTO + "NotoSansCJK*.ttc"], "Noto Serif CJK SC": [NOTO + "NotoSerifCJK*.ttc"], "DejaVu Sans": [NOTO + "DejaVuSans*.ttf"],
}
LAST = ["PingFang SC", "Hiragino Sans GB", "Microsoft YaHei UI", "Noto Sans CJK SC", "Arial", "DejaVu Sans"]


class NoFont(Exception):
    pass


@lru_cache(None)
def faces(family):
    from fontTools.ttLib import TTCollection, TTFont
    found = []
    for pattern in FILES.get(family, []):
        for file in sorted(glob.glob(pattern, recursive=True)):
            for font in TTCollection(file, lazy=True).fonts if file.endswith(".ttc") else [TTFont(file, lazy=True)]:
                name = font["name"].getDebugName(4) or ""
                if not name.startswith(family) or re.search("Italic|Condensed|Narrow|Oblique|Unicode", name) or not {"glyf", "CFF "} & set(font.keys()):
                    continue
                words = {"Thin": 200, "Light": 300, "Medium": 500, "Demi": 600, "Semibold": 600, "Bold": 700, "Heavy": 800, "Black": 900, "W3": 300, "W6": 600}
                found.append((next((v for k, v in words.items() if k in name and "Ultra" not in name), 100 if "Ultra" in name else 400), font, font.getBestCmap(), font.getGlyphSet()))
        if found:
            break
    return found


def glyph(char, stack, weight):
    for family in [*stack, *LAST]:
        options = sorted((abs(w - weight), i) for i, (w, _, cmap, _) in enumerate(faces(family)) if ord(char) in cmap)
        if options:
            _, font, cmap, glyphs = faces(family)[options[0][1]]
            return glyphs, cmap[ord(char)], font["head"].unitsPerEm
    raise NoFont(char)


def outline(t):
    """一行字的轮廓。x 是对齐点，y 是基线"""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    stack = [f.strip().strip("'\"") for f in t["family"].split(",")]
    items, width = [], 0
    for char in t["text"]:
        glyphs, name, em = glyph(char, stack, t["weight"])
        k = t["size"] / em
        items.append((glyphs, name, k, width))
        width += glyphs[name].width * k + t.get("spacing", 0) * t["size"]
    left = t["x"] - {"center": width / 2, "right": width}.get(t["align"], 0)
    paths = []
    for glyphs, name, k, x in items:
        pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, left + x, t["y"])))
        paths.append(pen.getCommands())
    return "".join(paths)


def write(page, label):
    """page 来自 flat.html：defs、body 和要转轮廓的字"""
    body = re.sub(r"@@(\d+)@@", lambda m: outline(page["texts"][int(m[1])]), page["body"])
    w, h = page["size"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(label)}</title>'
            f'<defs>{page["defs"]}</defs>{page["style"]}{body}</svg>\n')
