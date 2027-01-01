#!/usr/bin/env python3
"""把 README 渲染成截图：电脑和手机两种宽度，浅色和深色各一张。也能把 HTML 头图导出成 PNG。

用法：python3 render.py README.md 输出目录 [电脑高度] [手机高度]
      python3 render.py hero.html hero.png 1600 800
需要：Chrome、Edge 或 Chromium；默认 README 渲染使用 GitHub Markdown API（会发送 README 文字）。
      私有或未公开内容加 --offline，需 markdown-it-py 与 nh3，离线不请求远程图片。
样式接近 GitHub，不是一模一样，发布后仍要看真实页面。
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urlsplit

from check import root, srcset_candidates

CSS = """:root{--f:#1f2328;--b:#fff;--l:#d1d9e0;--c:#f6f8fa;--a:#0969da;--m:#59636e}
.dark{--f:#f0f6fc;--b:#0d1117;--l:#3d444d;--c:#151b23;--a:#4493f8;--m:#9198a1}
body{font:16px/1.5 -apple-system,"Segoe UI","Noto Sans",sans-serif;color:var(--f);background:var(--b);margin:0;padding:32px}
main{max-width:830px;margin:auto}img{max-width:100%;height:auto}a{color:var(--a);text-decoration:none}
h1,h2{border-bottom:1px solid var(--l);padding-bottom:.3em}h1{font-size:2em}h2{font-size:1.5em;margin-top:24px}
table{border-collapse:collapse;display:block;overflow:auto;margin:16px 0}td,th{border:1px solid var(--l);padding:6px 13px}
pre{background:var(--c);padding:16px;overflow:auto;border-radius:6px;line-height:1.45}code{font:85% ui-monospace,Menlo,Consolas,monospace;background:var(--c);padding:.2em .4em;border-radius:6px}
pre code{padding:0}blockquote{margin:0 0 16px;padding:0 1em;color:var(--m);border-left:4px solid var(--l)}hr{border:0;height:4px;background:var(--l)}
@media(max-width:600px){body{padding:16px}}"""


# Offline mode must not contact GitHub or fetch a remote badge/image/font.
# The sanitizer removes active HTML; the page CSP and isolated browser proxy
# additionally block external requests, including literal IP/loopback URLs.
OFFLINE_CSP = (
    "default-src 'none'; img-src file: data:; style-src 'unsafe-inline'; "
    "font-src file: data:; script-src 'none'; connect-src 'none'; "
    "frame-src 'none'; object-src 'none'; form-action 'none'; base-uri file:"
)
OFFLINE_FLAGS = [
    "--disable-background-networking", "--disable-component-update",
    "--no-first-run", "--no-default-browser-check",
    "--proxy-server=http://127.0.0.1:9", "--proxy-bypass-list=<-loopback>",
    "--host-resolver-rules=MAP * ~NOTFOUND",
]


def browser():
    override = os.environ.get("README_DESIGN_BROWSER")
    if override:
        exe = shutil.which(override) or (override if Path(override).is_file() else None)
        if exe and usable_browser(exe):
            return exe
        raise SystemExit("README_DESIGN_BROWSER 指向的浏览器不可用，请检查可执行文件")

    paths = [shutil.which(name) for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "msedge", "chrome")]
    for app in ("Google Chrome", "Microsoft Edge", "Chromium"):
        paths.append(str(Path(f"/Applications/{app}.app/Contents/MacOS/{app}")))
    for base in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData"):
        if os.environ.get(base):
            for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
                paths.append(str(Path(os.environ[base]) / app))
    for exe in dict.fromkeys(filter(None, paths)):
        if Path(exe).is_file() and usable_browser(exe):
            return exe
    raise SystemExit("没找到可运行的 Chrome、Edge 或 Chromium，可用 README_DESIGN_BROWSER 指定已有浏览器")


def usable_browser(exe):
    # Windows GUI executables do not necessarily print --version to a console.
    if os.name == "nt":
        return True
    try:
        result = subprocess.run([exe, "--version"], capture_output=True, timeout=10)
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def has_image(path):
    try:
        with path.open("rb") as f:
            head = f.read(16)
            f.seek(-12, os.SEEK_END)
            tail = f.read(12)
            size = f.tell()
        if head.startswith(b"\x89PNG\r\n\x1a\n"):
            return head[12:16] == b"IHDR" and tail == b"\x00\x00\x00\x00IEND\xaeB`\x82"
        if head.startswith(b"\xff\xd8\xff"):
            return tail.endswith(b"\xff\xd9")
        return head.startswith(b"RIFF") and head[8:12] == b"WEBP" and int.from_bytes(head[4:8], "little") + 8 == size
    except OSError:
        return False


def capture(exe, page, png, width, height, clear=False, offline=False):
    # Never erase a good preview when a new capture fails. Stage next to it
    # (same filesystem), then atomically replace only a verified image.
    png = Path(png)
    png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile, tempfile.TemporaryDirectory(dir=png.parent) as stage:
        candidate = Path(stage) / png.name
        try:
            result = subprocess.run(
                [exe, "--headless", "--disable-gpu", "--hide-scrollbars",
                 *(["--default-background-color=00000000"] if clear else []),
                 "--allow-file-access-from-files", "--force-prefers-reduced-motion",
                 *(OFFLINE_FLAGS if offline else []),
                 f"--user-data-dir={profile}", f"--window-size={width},{height}",
                 "--virtual-time-budget=8000", f"--screenshot={candidate}", page.as_uri()],
                capture_output=True, timeout=90)
            if result.returncode != 0 or not has_image(candidate):
                detail = result.stderr.decode("utf-8", "replace").strip().splitlines()
                print("浏览器截图失败" + ("：" + " / ".join(detail[-3:]) if detail else ""), file=sys.stderr)
                return False
            candidate.replace(png)
            return True
        except (OSError, subprocess.TimeoutExpired) as e:
            print(f"浏览器截图失败：{e}", file=sys.stderr)
            return False


def dump(exe, page):
    """打开网页，拿回画完以后的 HTML。错误不冒充空白文档。"""
    with tempfile.TemporaryDirectory() as profile:
        try:
            result = subprocess.run([exe, "--headless", "--disable-gpu", "--allow-file-access-from-files",
                                     f"--user-data-dir={profile}", "--virtual-time-budget=8000", "--dump-dom",
                                     page.as_uri()], capture_output=True, timeout=90)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise SystemExit(f"浏览器渲染失败：{e}") from e
        if result.returncode:
            detail = result.stderr.decode("utf-8", "replace").strip().splitlines()
            raise SystemExit("浏览器渲染失败：" + " / ".join(detail[-3:]))
        return result.stdout.decode("utf-8", "replace")


def local_image(value, source_path=None):
    """Only repository-relative image references or inline raster images."""
    value = value.strip()
    if re.fullmatch(r"data:image/(?:png|jpeg|gif|webp|avif);base64,[a-z0-9+/=]+", value, re.I):
        return value
    try:
        url = urlsplit(value)
        decoded = unquote(url.path)
        if (not decoded or url.scheme or url.netloc or decoded.startswith(("/", "\\"))
                or "\\" in decoded or ":" in decoded or any(ord(c) < 32 for c in value + decoded)):
            return None
        # Permit ../ assets within a checkout, but reject traversal and symlinks
        # into other directories. Without a Git root, stay beside the Markdown.
        if source_path is not None:
            source_path = Path(source_path).resolve()
            (source_path.parent / decoded).resolve().relative_to(root(source_path))
        return value
    except (ValueError, OSError, RuntimeError):
        return None


def offline_body(source, source_path=None):
    try:
        from markdown_it import MarkdownIt
        import nh3
    except ImportError as e:
        raise SystemExit("离线预览需要：python3 -m pip install markdown-it-py nh3") from e
    body = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"]).render(source)
    tags = {"a", "abbr", "b", "blockquote", "br", "caption", "center", "code", "dd", "del", "details",
            "div", "dl", "dt", "em", "figcaption", "figure", "h1", "h2", "h3", "h4", "h5", "h6",
            "hr", "i", "img", "kbd", "li", "mark", "ol", "p", "picture", "pre", "s", "samp", "small",
            "source", "span", "strong", "sub", "summary", "sup", "table", "tbody", "td", "th",
            "thead", "tr", "ul", "var", "wbr"}
    attrs = {"*": {"align", "title", "id", "dir"},
             "a": {"href"}, "img": {"src", "srcset", "alt", "width", "height"},
             "source": {"srcset", "media", "type", "width", "height"},
             "details": {"open"}, "td": {"rowspan", "colspan", "valign"}, "th": {"rowspan", "colspan", "valign"},
             "ol": {"start"}, "code": {"class"}}

    def filter_attr(tag, attr, value):
        if attr == "src":
            return local_image(value, source_path)
        if attr == "href" and value.lstrip().lower().startswith("data:"):
            return None
        if attr == "srcset":
            # srcset images may fetch independently of img.src. Keep only
            # repository-local or inline raster candidates and valid descriptors.
            candidates = []
            for candidate, descriptor in srcset_candidates(value):
                url = local_image(candidate, source_path)
                if url and (not descriptor or re.fullmatch(r"(?:\d+w|(?:\d+(?:\.\d+)?|\.\d+)x)", descriptor)):
                    candidates.append(" ".join(filter(None, (url, descriptor))))
            return ", ".join(candidates) or None
        return value

    return nh3.clean(body, tags=tags, attributes=attrs, attribute_filter=filter_attr,
                     clean_content_tags={"script", "style", "iframe", "object", "template", "svg", "math"},
                     url_schemes={"http", "https", "mailto", "data"})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("size", type=int, nargs="*", metavar="SIZE")
    parser.add_argument("--offline", action="store_true", help="本地 Markdown 预览；不把 README 发给 GitHub，不请求远程图")
    args = parser.parse_intermixed_args(argv)
    src, out = args.source.resolve(), args.output.resolve()
    if not src.is_file():
        parser.error(f"源文件不存在：{src}")
    if len(args.size) > 2 or any(n <= 0 for n in args.size):
        parser.error("尺寸应为一至两个正整数")
    if src.suffix.lower() in (".html", ".htm"):
        if args.offline:
            parser.error("--offline 仅用于 Markdown 预览，不用于任意 HTML")
        if len(args.size) not in (0, 2):
            parser.error("HTML 头图需要同时指定宽度和高度")
        size = args.size or [1600, 800]
        ok = capture(browser(), src, out, *size)
        print(out if ok else f"失败：{out}")
        return 0 if ok else 1

    # Fail before uploading any Markdown if no browser is usable.
    exe = browser()
    if args.offline:
        body = offline_body(src.read_text(encoding="utf-8"), src)
    else:
        if not shutil.which("gh"):
            parser.error("没找到 gh，请先安装 GitHub CLI 并运行 gh auth login，或使用 --offline")
        print("在线预览会把 README 文字发送给 GitHub。私有内容请改用 --offline。", file=sys.stderr)
        cmd = ["gh", "api", "markdown", "-f", "mode=markdown", "-F", f"text=@{src}"]
        for _ in range(4):
            done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            if done.returncode == 0 and done.stdout.strip():
                break
        else:
            parser.error("GitHub 渲染失败：" + done.stderr)
        # The endpoint inserts an extra link inside picture on some documents.
        body = re.sub(r"(<source[^>]*>)<a [^>]*>(<img[^>]*>)</a>", r"\1\2", done.stdout)

    tall = args.size[0] if args.size else 3000
    tall_m = args.size[1] if len(args.size) > 1 else tall
    out.mkdir(parents=True, exist_ok=True)

    def shot(job):
        theme, kind = job
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.html"
            # Select light/dark sources explicitly, including picture.
            text = re.sub(r"\(prefers-color-scheme:\s*(\w+)\)", lambda m: "all" if m[1] == theme else "not all", body)
            policy = f'<meta http-equiv="Content-Security-Policy" content="{html.escape(OFFLINE_CSP, quote=True)}">' if args.offline else ""
            base = html.escape(src.parent.as_uri() + "/", quote=True)
            page.write_text(f'<!doctype html><html class="{theme}"><meta charset="utf-8">{policy}<base href="{base}"><style>{CSS}</style><main>{text}</main>', encoding="utf-8")
            width, height = 894, tall
            if kind == "mobile":
                # Browser windows have a minimum width; the iframe is really 390px.
                inner, page = page, Path(tmp) / "mobile.html"
                background = "#0d1117" if theme == "dark" else "#fff"
                page.write_text(f'<body style="margin:0;background:{background}"><iframe src="{html.escape(inner.as_uri(), quote=True)}" style="width:390px;height:{tall_m}px;border:0"></iframe>', encoding="utf-8")
                width, height = 500, tall_m
            png = out / f"{kind}-{theme}.png"
            ok = capture(exe, page, png, width, height, offline=args.offline)
            return f"{png}  {png.stat().st_size // 1024} KB" if ok else f"失败：{png}"

    with ThreadPoolExecutor(2) as pool:
        lines = list(pool.map(shot, [(t, k) for t in ("light", "dark") for k in ("desktop", "mobile")]))
    print("\n".join(lines))
    return 1 if any(x.startswith("失败") for x in lines) else 0


if __name__ == "__main__":
    sys.exit(main())
