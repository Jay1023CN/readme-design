#!/usr/bin/env python3
"""用一份配置生成头图。

  python3 hero.py --new device > hero.json    先要一份可以改的配置
  python3 hero.py hero.json hero.jpg          出图
  python3 hero.py hero.json hero.svg          lines、transit、record、stars、hills、blueprint、章节条和按钮能存成 SVG，字转成轮廓
  python3 hero.py hero.json hero.jpg --draft  先看小样，快几倍

只要 Chrome、Edge 或 Chromium：
  lines 线刻版画  data 数据海报  stamps 邮票  transit 线路图
  glass 夜色玻璃  riso 套色印刷  record 唱片  stars 星图
  hills 远山  blueprint 蓝图
还要 Blender 4.2 以上：
  still 阳光静物  device 掌机  paper 红笔批改  model 实体模型
  contour 剪纸地形  knit 毛线  shelf 书架  type 活字
每种风格都能再出成套的章节条和按钮：
  {"style": "glass", "shot": "section", "text": "下载安装", "step": [1, 3]}
  {"style": "glass", "shot": "button", "text": "下载 macOS 版", "note": "Apple 芯片"}
配置里的文件路径从配置文件所在的目录算起。每个字段的意思见 references/styles.md。
"""
import base64
import glob
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from render import browser, capture, dump  # noqa: E402
import svg  # noqa: E402

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
SANS = "'Avenir Next','Segoe UI','PingFang SC','Microsoft YaHei UI','Noto Sans CJK SC',sans-serif"
SONG = "'Songti SC','Noto Serif CJK SC','Source Han Serif SC',SimSun,Georgia,serif"
ROUND = "'Yuanti SC','Hiragino Maru Gothic ProN','Arial Rounded MT Bold','PingFang SC','Noto Sans CJK SC',sans-serif"
HEI = "'PingFang SC','Microsoft YaHei UI','Noto Sans CJK SC',sans-serif"
HELV = "'Helvetica Neue',Arial,'PingFang SC','Noto Sans CJK SC',sans-serif"

# 每种风格的默认值。用户的配置只写要改的。
STYLES = {
    "still": dict(name="名字", wall="#b7c0c2", things=["can", "pilea", "fig", "snake"], camera=[3.0, 2.68, 54],
                  title=dict(x=196, y=112, size=128, weight=300, font=ROUND, color="#2b3432", spacing=.04, max=620)),
    "device": dict(name="名字", screen="screen.png", pixel=False, background="#66788a", body="#e4e0d8", accent="#c4412f",
                   title=dict(x=90, y=92, size=108, weight=500, font=SANS, color="#f1ece2", max=470)),
    "paper": dict(name="名字", desk="#75828c", pen="#c8201a", score=38,
                  lines=[dict(id="9f2c1e0", text="update", mark="circle", note="啥?")], title=None),
    "model": dict(name="名字", background="#aeb7bf", bar="#2c3138", joint="#c79a4e", accent="#c01a08", nodes=[], bars=[], red=[],
                  title=dict(x=92, y=92, size=112, weight=500, font=SANS, color="#1e242b", spacing=-.03, max=900)),
    "lines": dict(name="名字", peak=.685, ink="#10243b", paper="#f0e2cb", mid="#96b8cd", deep="#2c547c", image="", invert=False, box=[.68, .53, .5, .8], bar=True, clock="周四 23:40", icon="", iconBox=24,
                  title=dict(x=92, y=122, size=138, weight=700, font=SONG, vertical=True)),
    "data": dict(name="名字", source="data.csv", symbol=",", symbolFont="Georgia,'Songti SC',serif", mark=",", accent="#d2301c", paper="#fcfcfa", dim="#b4b6ba",
                 title=dict(x=92, y=560, size=148, weight=500, font=HELV, color="#15161a", spacing=-.045, max=720)),
    "contour": dict(name="名字", seed=4, colors=["#dfe3dc", "#c9d3cb", "#b0c2ba", "#93b0ab", "#759a9b", "#56828a", "#3b6877", "#264f63", "#173a4e"], accent="#d1452b", route=[],
                    title=dict(x=92, y=96, size=128, weight=500, font=SANS, color="#24434f", max=620)),
    "knit": dict(name="名字", colors=["#27405a", "#ece4d6", "#c4573f"], nameColor=1, grid=[96, 58], weight=600, font=HEI,
                 motif=[".....1.....", "....1.1....", "...1.2.1...", "..1.222.1..", ".1.22122.1.", "..1.222.1..", "...1.2.1...", "....1.1....", ".....1....."], title=None),
    "shelf": dict(name="名字", color="#2c4a42", ink="#e6d5a8", books=["第一章", "第二章", "第三章", "第四章", "第五章", "第六章"], shelf="#6b4a34", wall="#7d8a8c",
                  bookColors=["#2f4a5c", "#c9b48c", "#4d5f4c", "#7a4a38", "#d8d0bf", "#33424a", "#a3763f", "#5b6f7a"], title=None),
    "type": dict(name="名字", text="把常用的字都排进来", fontfile="", metal="#9ba1a8", accent="#c2a266", nameInk="#1d2024", title=None),
    "stamps": dict(name="名字", flow=False, value="80", art="bird", color="#8c2f2a", desk="#b9bfc1", postInk="#22303c", postmark="2026\n12.31", postRing="",
                   stamps=[dict(art="sun", label="早上", value="10", color="#b9762c"), dict(art="hill", label="出门", value="20", color="#3f5f4e"), dict(art="letter", label="来信", value="30", color="#2f4d6b"),
                           dict(art="house", label="到家", value="40", color="#7a4b3a"), dict(art="moon", label="晚安", value="50", color="#2b3350"), dict(art="sea", label="周末", value="60", color="#2f6a72")], title=None),
    "transit": dict(name="名字", paper="#f7f7f4", ink="#1c2126", width=30, unit=100, origin=[100, 100], labelSize=44, trains=130, lines=[dict(color="#b5442f", path=[[0, 5], [4, 5], [6, 3], [14, 3]])],
                    stops=[dict(at=[2, 5], label="起点"), dict(at=[8, 3], label="换乘", big=True), dict(at=[12, 3], label="终点")],
                    title=dict(x=92, y=84, size=132, weight=600, font=HELV, color="#1c2126", spacing=-.02, max=760)),
    "glass": dict(name="名字", background="#0b1a2a", glow=["#1d5f86", "#1f4f6b"], dials=[dict(label="项目一", value=38, note="说明", color="#6cc3ff"), dict(label="项目二", value=64, note="说明", color="#ffa06a"), dict(label="项目三", value=82, note="说明", color="#c39bff")],
                  title=dict(x=92, y=72, size=132, weight=600, font=SANS, color="#ffffff", spacing=-.02, max=1400)),
    "record": dict(name="名字", disc=[1040, 400, 330], tracks=[4, 3, 6, 5, 2, 4], side="A 面", arm=True, names=[], now=None, playing="#e8794f", list=1060, labelSize=54, background="#d9aaa0", ink="#3b1f27", label="#d9572f", label2="#efd9b8", seed=7,
                   title=dict(x=92, y=84, size=160, weight=600, font=HELV, color="#3b1f27", spacing=-.01, max=560)),
    "hills": dict(name="名字", sky=["#7f9bb0", "#f4d9c3"], sun=[1130, 300, 78], sunColor="#fbeedd", far="#a7afbd", near="#22324a", layers=6, trees=True, seed=3, birds=[704, 216], clouds=[[800, 160, 170], [1376, 240, 120]],
                  title=dict(x=92, y=84, size=148, weight=500, font=SONG, color="#ffffff", spacing=.04, max=700)),
    "blueprint": dict(name="名字", paper="#2b5275", ink="#e9f0f3", accent="#f3c37a", drawing=[{"path": "M1010 250H1290V550H1010Z"}, {"path": "M1150 320a80 80 0 1 0 .1 0Z"}], dims=[[1010, 610, 1290, 610, "280"]], trace=True, view=[800, 400, 1], labelSize=54,
                      title=dict(x=92, y=84, size=140, weight=500, font=HELV, color="#e9f0f3", spacing=.02, max=620)),
    "stars": dict(name="名字", focus=None, sky="#231a30", star="#f6ead6", grid="#8d7fa6", accent="#e8a48c", pole=[1180, -120], dust=1500, view=[800, 400, 1], labelSize=40, seed=5,
                  stars=[dict(at=[720, 560], size=8), dict(at=[900, 380], size=13, label="甲"), dict(at=[1130, 300], size=8), dict(at=[1290, 470], size=11, label="乙"), dict(at=[1080, 600], size=10, label="丙")], links=[[0, 1], [1, 2], [2, 3], [3, 4], [4, 1]],
                  title=dict(x=92, y=84, size=140, weight=300, font=HELV, color="#f6ead6", spacing=.02, max=620)),
    "riso": dict(name="名字", seed=1, paper="#f3efe6", inks=["#e8574a", "#f2b63c", "#2f5fa5"], title=dict(x=92, y=84, size=148, weight=700, font=HELV, color="#24437a", spacing=-.02, max=640)),
}
# 章节条和按钮的配色，跟着各自的头图
KITS = {
    "still": dict(background="#cfd3cd", ink="#2b3432", accent="#a8705c", button="#2f5044", font=ROUND), "device": dict(background="#3b4a59", ink="#f1ece2", accent="#c4412f"),
    "paper": dict(background="#f3f1ea", ink="#1c1e22", accent="#c8201a", button="#1c1e22"), "model": dict(background="#dde2e6", ink="#1e242b", accent="#c0281a", button="#2c3138"),
    "lines": dict(background="#10243b", ink="#f0e2cb", accent="#96b8cd", motif="waves", font=SONG), "data": dict(background="#15161a", ink="#ffffff", accent="#d2301c", button="#d2301c"),
    "contour": dict(background="#dfe6e2", ink="#24434f", accent="#3b6877", button="#264f63"), "knit": dict(background="#27405a", ink="#ece4d6", accent="#c4573f"),
    "shelf": dict(background="#2c4a42", ink="#e6d5a8", accent="#c9b48c", font=SONG), "type": dict(background="#d5d8dc", ink="#1d2024", accent="#c08a3c", button="#1d2024", font=SONG),
    "stamps": dict(background="#8c2f2a", ink="#f6f2e8", accent="#f6f2e8", font=SONG), "transit": dict(background="#f7f7f4", ink="#1c2126", accent="#b5442f", motif="line", button="#1c2126", radius=0),
    "glass": {"background": "#0b1a2a", "from": "#17405c", "to": "#17405c", "button": "#2b78ad", "button2": "#2b78ad", "ink": "#ffffff", "accent": "#6cc3ff", "motif": "ring"},
    "record": dict(background="#d9aaa0", ink="#3b1f27", accent="#d9572f", button="#3b1f27"), "hills": dict(background="#22324a", ink="#ffffff", accent="#f4d9c3", font=SONG), "blueprint": dict(background="#2b5275", ink="#e9f0f3", accent="#f3c37a"),
    "stars": dict(background="#231a30", ink="#f6ead6", accent="#e8a48c", button="#4a3763"),
    "riso": dict(background="#f3efe6", ink="#24437a", accent="#f2b63c", accent2="#e8574a", button="#2f5fa5", motif="discs"),
}
THREE_D = {"still", "device", "paper", "model", "contour", "knit", "shelf", "type"}
FONTS = ["/System/Library/Fonts/Supplemental/Songti.ttc", "/System/Library/Fonts/PingFang.ttc", r"C:\Windows\Fonts\simsun.ttc", r"C:\Windows\Fonts\msyh.ttc",
         "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]


def fail(text):
    sys.exit(f"出不了图：{text}")


def blender():
    found = [os.environ.get("BLENDER"), shutil.which("blender")]
    found += sorted(glob.glob("/Applications/Blender*.app/Contents/MacOS/Blender"), reverse=True)
    found += sorted(glob.glob(r"C:\Program Files\Blender Foundation\*\blender.exe"), reverse=True)
    for path in found:
        if path and Path(path).exists():
            return path
    fail("这种风格要用 Blender，没找到。从 blender.org 安装，或改用 lines、data；装在别处就设环境变量 BLENDER")


def load(path):
    try:
        user = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"没有这个配置文件：{path}")
    except json.JSONDecodeError as e:
        fail(f"{path.name} 第 {e.lineno} 行不是合法的 JSON：{e.msg}")
    style = user.get("style")
    if style not in STYLES:
        fail(f"style 要写成其中一种：{'、'.join(STYLES)}")
    if user.get("shot") in ("section", "button"):
        if not user.get("text"):
            fail("章节条和按钮要写 text")
        kit = {**KITS[style], **user.get("kit", {})}
        if user["shot"] == "button" and kit.get("button") and style in ("paper", "still", "data", "contour", "type", "transit", "riso", "model", "record"):
            kit = {**kit, "ink": "#ffffff"}
        return {"style": "kit", "shot": user["shot"], "text": user["text"], "note": user.get("note", ""), "step": user.get("step", [0, 0]), "kit": kit, "title": None,
                "size": user.get("size", [1600, 180] if user["shot"] == "section" else [640, 180])}
    known = {"style", "title", "size", "shot", "notes", "detail", "camera"} | set(STYLES[style])
    if set(user) - known:
        fail(f"不认识的字段：{'、'.join(sorted(set(user) - known))}")
    c = {**STYLES[style], **user}
    c["size"] = user.get("size", [1600, 800])
    base = STYLES[style]["title"]
    if base is None or user.get("title", 0) is None:
        c["title"] = None
    else:
        c["title"] = {**base, "text": c["name"], **(user.get("title") or {})}
        lead = {"record": "ink", "blueprint": "ink", "transit": "ink", "stars": "star"}.get(style)
        if lead in user and "color" not in (user.get("title") or {}):  # 换了字色，名字跟着换
            c["title"]["color"] = c[lead]
        if style == "lines":
            c["title"].setdefault("color", c["paper"])
            if "vertical" not in (user.get("title") or {}):  # 只有中日文适合竖排
                c["title"]["vertical"] = bool(re.fullmatch(r"[\u3040-\u30ff\u3400-\u9fff]{2,4}", c["name"]))
    for key, value in c.items():
        for color in re.findall(r"#\w+", value) if isinstance(value, str) else []:
            if key not in ("name", "symbol", "mark", "text") and not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
                fail(f"{key} 的颜色要写成 #rrggbb，现在是 {color}")

    def local(name):
        file = (path.parent / name).resolve()
        return str(file) if file.exists() else fail(f"找不到文件 {name}（从 {path.parent} 算起）")
    if style == "device":
        c["screen"] = local(c["screen"])
    if style == "data":
        rows = [x.strip() for x in Path(local(c["source"])).read_text(encoding="utf-8", errors="replace").splitlines()[:400]]
        c["rows"], c["joiner"] = [x for x in rows if x], c["mark"] if len(c["mark"]) == 1 else " "
        if not c["rows"]:
            fail(f"{c['source']} 是空的")
    if style == "still":
        bad = [t for t in c["things"] if (t if isinstance(t, str) else t.get("kind", "can")) not in ("can", "pilea", "fig", "snake")]
        if bad:
            fail(f"things 里只认 can、pilea、fig、snake，或者 {{\"glb\": \"文件\"}}：{bad}")
        c["things"] = [{**t, "glb": local(t["glb"])} if isinstance(t, dict) and "glb" in t else t for t in c["things"]]
    if style == "lines" and not {"mid", "deep"} & set(user) and (c["ink"], c["paper"]) != (STYLES["lines"]["ink"], STYLES["lines"]["paper"]):  # 换了底色，中间色跟着换
        blend = lambda t: "#" + "".join(f"{round(int(c['paper'][k:k + 2], 16) * t + int(c['ink'][k:k + 2], 16) * (1 - t)):02x}" for k in (1, 3, 5))
        c["mid"], c["deep"] = blend(.62), blend(.3)
    if style == "lines" and c["image"]:
        file = Path(local(c["image"]))
        kind = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp", ".svg": "svg+xml"}.get(file.suffix.lower()) or fail("image 只认 png、jpg、webp、svg")
        c["image"] = f"data:image/{kind};base64," + base64.b64encode(file.read_bytes()).decode()
    if style == "type":
        c["fontfile"] = local(c["fontfile"]) if c["fontfile"] else next((f for f in FONTS if Path(f).exists()), None) or fail("没找到可用的字体，把 fontfile 写成一个字体文件")
        if len("".join(c["name"].split())) > 7:
            fail("活字最多放 7 个字，名字太长就换一种风格")
    if style == "shelf":
        c["books"] = shelve(c)
    if style == "transit":
        for i, s in enumerate(c["lines"]):
            for a, b in zip(s["path"], s["path"][1:]):
                dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
                if dx and dy and abs(dx - dy) > 1e-6:
                    fail(f"第 {i + 1} 条线从 {a} 到 {b} 不是横、竖或 45 度")
    if style == "model" and c["nodes"]:
        top = max([i for b in c["bars"] for i in b], default=-1)
        if top >= len(c["nodes"]) or not c["bars"]:
            fail(f"bars 里的编号从 0 开始，最大只能到 {len(c['nodes']) - 1}")
    return c


def shelve(c):
    """给每本书定颜色、厚度和高度。第一本是印着名字的大书"""
    rand, books = random.Random(3), [dict(title=c["name"], color=c["color"], ink=c["ink"], w=3.5, h=7.5, main=True)]
    items = [b if isinstance(b, dict) else {"title": b} for b in c["books"]][:12]
    left = 18.9 - 3.6
    for i, b in enumerate(items):
        color = b.get("color") or c["bookColors"][i % len(c["bookColors"])]
        light = sum(int(color[k:k + 2], 16) * n for k, n in ((1, .3), (3, .59), (5, .11))) > 135
        books.append({"w": round(rand.uniform(.8, 1.2), 2), "h": round(rand.uniform(5.7, 7.1), 2), "ink": "#2a2622" if light else "#efe5cf", **b, "color": color})
    fit = (left - 1.5) / sum(b["w"] for b in books[1:])
    for b in books[1:]:
        b["w"] = round(b["w"] * min(fit, 1.9), 3)
    return books


def flat(exe, work, name, config, size):
    """用浏览器画一张 PNG"""
    folder = work / name
    folder.mkdir()
    shutil.copy(TEMPLATES / "flat.html", folder)
    (folder / "config.js").write_text(f"window.C={json.dumps({**config, 'size': size}, ensure_ascii=False)}", encoding="utf-8")
    png = work / f"{name}.png"
    if not capture(exe, folder / "flat.html", png, *size):
        fail("浏览器没有截出图")
    return png


def sheets(c):
    if c.get("shot") == "notes":
        return [({"kind": "note", "tag": "", **n}, [1100, 992]) for n in c["notes"][:3]]
    if c.get("shot") == "detail":
        return [({"kind": "detail", "text": [], **c["detail"]}, [2200, 1143])]
    return [({"kind": "list", "name": c["name"], "lines": c["lines"], "score": c["score"]}, [2200, 1571])]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--new" in sys.argv:
        style = args[0] if args else ""
        if style not in STYLES:
            fail(f"要哪种风格：{'、'.join(STYLES)}")
        new = {k: v for k, v in STYLES[style].items() if k not in ("title", "symbolFont", "iconBox", "font", "weight", "bookColors")}
        if STYLES[style]["title"]:
            new["title"] = {k: v for k, v in STYLES[style]["title"].items() if k not in ("font", "max", "vertical")}
        new["size"] = [1600, 800]
        print(json.dumps({"style": style, **new}, ensure_ascii=False, indent=2))
        return
    if len(args) != 2:
        sys.exit(__doc__)
    draft, src, out = "--draft" in sys.argv, Path(args[0]).resolve(), Path(args[1]).resolve()
    if out.suffix.lower() not in (".png", ".jpg", ".jpeg", ".svg"):
        fail("输出文件要以 .jpg、.png 或 .svg 结尾")
    c, exe = load(src), browser()
    vector = out.suffix.lower() == ".svg"
    if vector and (c["style"] not in ("lines", "transit", "record", "stars", "hills", "blueprint", "kit") or c.get("image")):
        fail("能存成 SVG 的只有 lines、transit、record、stars、hills、blueprint、章节条和按钮，放了自己图片的 lines 也不行。改存 .jpg")
    if vector:
        try:
            import fontTools  # noqa: F401
        except ImportError:
            fail("存 SVG 要把字转成轮廓，先装：pip install fonttools")
    out.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp())
    try:
        page = {"draw": c["style"], **c}
        if c["style"] in THREE_D:
            if c["style"] == "paper":
                for i, (sheet, size) in enumerate(sheets(c)):
                    flat(exe, work, f"sheet-{i}", {"draw": "sheet", "sheet": sheet, "pen": c["pen"]}, size)
            if c["style"] == "knit":
                flat(exe, work, "pattern", {**c, "draw": "pattern"}, [c["grid"][0] * 10, c["grid"][1] * 10])
            if c["style"] == "shelf":
                for i, b in enumerate(c["books"]):
                    flat(exe, work, f"book-{i}", {"draw": "spine", "book": b}, [round(b["w"] * 180), round(b["h"] * 180)])
            scale = .5 if draft else 1
            job = {**c, "work": str(work), "samples": 24 if draft else 128, "size": [round(n * scale) for n in c["size"]]}
            (work / "job.json").write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
            run = subprocess.run([blender(), "-b", "--factory-startup", "-P", str(TEMPLATES / "scene.py"), "--", str(work / "job.json"), str(work / "scene.png")], capture_output=True, text=True, errors="replace")
            if not (work / "scene.png").exists():
                fail("Blender 报错：\n" + "\n".join((run.stdout + run.stderr).strip().splitlines()[-12:]))
            page = {"draw": "title", "backdrop": (work / "scene.png").as_uri(), "title": c["title"]}
        folder = work / "final"
        folder.mkdir()
        shutil.copy(TEMPLATES / "flat.html", folder)
        (folder / "config.js").write_text(f"window.C={json.dumps({**page, 'size': c['size'], 'svg': vector}, ensure_ascii=False)}", encoding="utf-8")
        if vector:
            found = re.search(r'<pre id="svg">([^<]+)', dump(exe, folder / "flat.html"))
            try:
                out.write_text(svg.write(json.loads(base64.b64decode(found[1])), c.get("text") or c["name"]), encoding="utf-8") if found else fail("浏览器没有画出来")
            except svg.NoFont as e:
                fail(f"没有找到能画“{e}”的字体")
        elif not capture(exe, folder / "flat.html", out, *c["size"], clear=c["style"] == "kit"):
            fail("浏览器没有截出图")
        print(f"{out}  {c['size'][0]}×{c['size'][1]}  {out.stat().st_size // 1024} KB" + ("  小样" if draft else ""))
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
