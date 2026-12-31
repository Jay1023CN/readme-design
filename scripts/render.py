#!/usr/bin/env python3
"""把 README 渲染成截图：电脑和手机两种宽度，浅色和深色各一张。也能把 HTML 头图导出成 PNG。

用法：python3 render.py README.md 输出目录 [电脑高度] [手机高度]
      python3 render.py hero.html hero.png 1600 800
需要：Chrome、Edge 或 Chromium；渲染 README 还要已登录的 gh。样式接近 GitHub，不是一模一样，发布后仍要看真实页面。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CSS = """:root{--f:#1f2328;--b:#fff;--l:#d1d9e0;--c:#f6f8fa;--a:#0969da;--m:#59636e}
.dark{--f:#f0f6fc;--b:#0d1117;--l:#3d444d;--c:#151b23;--a:#4493f8;--m:#9198a1}
body{font:16px/1.5 -apple-system,"Segoe UI","Noto Sans",sans-serif;color:var(--f);background:var(--b);margin:0;padding:32px}
main{max-width:830px;margin:auto}img{max-width:100%;height:auto}a{color:var(--a);text-decoration:none}
h1,h2{border-bottom:1px solid var(--l);padding-bottom:.3em}h1{font-size:2em}h2{font-size:1.5em;margin-top:24px}
table{border-collapse:collapse;display:block;overflow:auto;margin:16px 0}td,th{border:1px solid var(--l);padding:6px 13px}
pre{background:var(--c);padding:16px;overflow:auto;border-radius:6px;line-height:1.45}code{font:85% ui-monospace,Menlo,Consolas,monospace;background:var(--c);padding:.2em .4em;border-radius:6px}
pre code{padding:0}blockquote{margin:0 0 16px;padding:0 1em;color:var(--m);border-left:4px solid var(--l)}hr{border:0;height:4px;background:var(--l)}
@media(max-width:600px){body{padding:16px}}"""


def browser():
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "msedge", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    for app in ("Google Chrome", "Microsoft Edge", "Chromium"):
        path = Path(f"/Applications/{app}.app/Contents/MacOS/{app}")
        if path.exists():
            return str(path)
    for base in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData"):
        for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
            path = Path(os.environ.get(base, "")) / app
            if os.environ.get(base) and path.exists():
                return str(path)
    sys.exit("没找到 Chrome、Edge 或 Chromium")


def capture(exe, page, png, width, height, clear=False):
    png.unlink() if png.exists() else None
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars", *(["--default-background-color=00000000"] if clear else []), "--allow-file-access-from-files", "--force-prefers-reduced-motion", f"--user-data-dir={tmp}", f"--window-size={width},{height}", "--virtual-time-budget=8000", f"--screenshot={png}", page.as_uri()], capture_output=True, timeout=90)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return png.exists()


def dump(exe, page):
    """打开网页，拿回画完以后的 HTML"""
    tmp = tempfile.mkdtemp()
    try:
        return subprocess.run([exe, "--headless", "--disable-gpu", "--allow-file-access-from-files", f"--user-data-dir={tmp}", "--virtual-time-budget=8000", "--dump-dom", page.as_uri()], capture_output=True, timeout=90).stdout.decode("utf-8", "replace")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if src.suffix.lower() in (".html", ".htm"):
        size = [int(n) for n in sys.argv[3:5]] or [1600, 800]
        ok = capture(browser(), src, out, *size)
        print(out if ok else f"失败：{out}")
        sys.exit(0 if ok else 1)
    if not shutil.which("gh"):
        sys.exit("没找到 gh，请先安装 GitHub CLI 并运行 gh auth login")
    tall = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    tall_m = int(sys.argv[4]) if len(sys.argv) > 4 else tall
    out.mkdir(parents=True, exist_ok=True)
    cmd = ["gh", "api", "markdown", "-f", "mode=markdown", "-F", f"text=@{src}"]
    for _ in range(4):
        done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        if done.returncode == 0 and done.stdout.strip():
            break
    else:
        sys.exit("渲染失败：" + done.stderr)
    # 接口会在 picture 里多塞一层链接，真实页面没有
    body = re.sub(r"(<source[^>]*>)<a [^>]*>(<img[^>]*>)</a>", r"\1\2", done.stdout)
    exe = browser()

    def shot(job):
        theme, kind = job
        tmp = tempfile.mkdtemp()
        try:
            page = Path(tmp) / "page.html"
            # 无头浏览器总当自己是浅色，picture 里的深浅两张图要手动选
            text = re.sub(r"\(prefers-color-scheme:\s*(\w+)\)", lambda m: "all" if m[1] == theme else "not all", body)
            page.write_text(f'<!doctype html><html class="{theme}"><meta charset="utf-8"><base href="{src.parent.as_uri()}/"><style>{CSS}</style><main>{text}</main>', encoding="utf-8")
            width, height = 894, tall
            if kind == "mobile":  # 浏览器窗口有最小宽度，用 iframe 得到真正的 390
                inner, page = page, Path(tmp) / "mobile.html"
                page.write_text(f'<body style="margin:0"><iframe src="{inner.as_uri()}" style="width:390px;height:{tall_m}px;border:0"></iframe>', encoding="utf-8")
                width, height = 500, tall_m
            png = out / f"{kind}-{theme}.png"
            ok = capture(exe, page, png, width, height)
            return f"{png}  {png.stat().st_size // 1024} KB" if ok else f"失败：{png}"
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    with ThreadPoolExecutor(2) as pool:
        lines = list(pool.map(shot, [(t, k) for t in ("light", "dark") for k in ("desktop", "mobile")]))
    print("\n".join(lines))
    sys.exit(1 if any(x.startswith("失败") for x in lines) else 0)


if __name__ == "__main__":
    main()
