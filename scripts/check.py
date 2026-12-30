#!/usr/bin/env python3
"""检查 README 的本地文件、锚点、alt 和图片体积；加 --online 再查外链。

用法：python3 check.py README.md [README.en.md ...] [--online]
只用标准库。有错误时退出码为 1。
"""
import html
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote

LIMIT = 5 * 1024 * 1024


def root(path):
    for p in path.resolve().parents:
        if (p / ".git").exists():
            return p
    return path.resolve().parent


def quotes(text):  # 单引号属性统一成双引号
    return re.sub(r"<[a-z][^>]*>", lambda m: re.sub(r"=\s*'([^'\"]*)'", r'="\1"', m[0]), text, flags=re.I)


def strip_code(text):
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", "", text)


def slug(title):
    title = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", title)
    title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title)
    title = html.unescape(re.sub(r"<[^>]+>", "", title)).strip().lower()
    return re.sub(r"[^\w\- ]", "", title).replace(" ", "-")


def anchors(path):
    raw = path.read_text(encoding="utf-8")
    body = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", raw, flags=re.S | re.M)
    found, seen = set(re.findall(r'(?:id|name)="([^"]+)"', body)), {}
    titles = re.findall(r"^#{1,6}\s+(.+?)\s*#*$", body, re.M)
    titles += re.findall(r"<h[1-6][^>]*>(.*?)</h[1-6]>", body, re.S)
    for s in map(slug, titles):
        n = seen.get(s, 0)
        seen[s] = n + 1
        found.add(f"{s}-{n}" if n else s)
    return found


def online(url):
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0 readme-check"})
        try:
            with urllib.request.urlopen(req, timeout=15):
                return None
        except urllib.error.HTTPError as e:
            error = f"HTTP {e.code}"
        except Exception as e:  # 网络错误种类很多，原样报出
            error = str(e)
    return error


def check(path, use_net):
    text = quotes(strip_code(path.read_text(encoding="utf-8")))
    errors, images, urls = [], set(), set()
    for tag in re.findall(r"<img\b[^>]*>", text):
        if not re.search(r'\balt="[^"]+"', tag):
            errors.append(f"图片没有 alt：{tag[:80]}")
    errors += [f"图片没有 alt：{u}" for u in re.findall(r"!\[\s*\]\(([^)\s]+)", text)]
    pics = re.findall(r'<img\b[^>]*?\bsrc="([^"]+)"', text) + re.findall(r"!\[[^\]]*\]\(([^)\s]+)", text)
    pics += [part.split()[0] for s in re.findall(r'srcset="([^"]+)"', text) for part in s.split(", ")]
    links = re.findall(r"\]\(([^)\s]+)", text) + re.findall(r'href="([^"]+)"', text)
    for target in sorted(set(pics + links)):
        target = html.unescape(target)
        if re.match(r"https?://", target):
            urls.add(target)
            continue
        if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        name, _, frag = target.partition("#")
        name = unquote(name.split("?")[0])
        dest = path if not name else root(path) / name.lstrip("/") if name.startswith("/") else path.parent / name
        if not dest.exists():
            errors.append(f"文件不存在：{target}")
            continue
        if target in pics:
            images.add(dest.resolve())
        if frag and dest.suffix.lower() == ".md" and unquote(frag) not in anchors(dest):
            errors.append(f"锚点不存在：{target}")
    size = sum(p.stat().st_size for p in images)
    if size > LIMIT:
        errors.append(f"本地图片共 {size / 1048576:.1f} MB，超过 5 MB")
    if use_net:
        with ThreadPoolExecutor(8) as pool:
            for url, error in zip(sorted(urls), pool.map(online, sorted(urls))):
                if error:
                    errors.append(f"外链打不开（{error}）：{url}")
    note = f"外链 {len(urls)} 个" + ("已查" if use_net else "未查")
    print(f"{path}：本地图片 {len(images)} 张 {size / 1024:.0f} KB，{note}，问题 {len(errors)} 个")
    for e in errors:
        print("  - " + e)
    return not errors


if __name__ == "__main__":
    files = [Path(a) for a in sys.argv[1:] if not a.startswith("--")]
    if not files:
        sys.exit(__doc__)
    results = [check(f, "--online" in sys.argv) for f in files]
    sys.exit(0 if all(results) else 1)
