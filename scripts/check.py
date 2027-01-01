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


def srcset_candidates(value):
    """Extract URLs and descriptors without splitting commas inside URLs."""
    pos = 0
    while pos < len(value):
        while pos < len(value) and value[pos] in " \t\r\n\f,":
            pos += 1
        start = pos
        while pos < len(value) and value[pos] not in " \t\r\n\f":
            pos += 1
        url = value[start:pos]
        if not url:
            break
        if url.endswith(","):
            yield url.rstrip(","), ""
            continue
        # Descriptors end at the next separator; keep commas in parentheses.
        descriptor_start = pos
        descriptor_end = len(value)
        depth = 0
        while pos < len(value):
            c = value[pos]
            pos += 1
            if c == "(":
                depth += 1
            elif c == ")" and depth:
                depth -= 1
            elif c == "," and not depth:
                descriptor_end = pos - 1
                break
        yield url, value[descriptor_start:descriptor_end].strip()


def srcset_urls(value):
    """Extract candidate URLs for the lightweight link checker."""
    for url, _ in srcset_candidates(value):
        yield url


def reference_targets(text):
    """Resolve commonly used one-line Markdown reference definitions.

    Only check labels used by full, collapsed or shortcut references; unknown
    labels and unused definitions are not rendered links. Like the existing
    inline checks, this is a lightweight heuristic, not a full Markdown parser.
    """
    definitions = {}
    definition = re.compile(
        r"^ {0,3}\[([^\]\n]+)\]:[ \t]*(?:<([^>\n]*)>|([^\s<>]+))"
        r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*$""", re.M
    )

    def label_key(label):
        return " ".join(label.split()).casefold()

    def register(match):
        definitions.setdefault(label_key(match[1]), match[2] if match[2] is not None else match[3])
        return ""

    remaining = definition.sub(register, text)
    pattern = re.compile(r"(?<!\\)(!?)\[([^\]\n]*)\](?:\[([^\]\n]*)\])?(?![\[(])")
    for match in pattern.finditer(remaining):
        image, alt, label = match.groups()
        target = definitions.get(label_key(label if label else alt))
        if target:
            yield bool(image), alt, target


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
    pics += [url for value in re.findall(r'srcset="([^"]+)"', text) for url in srcset_urls(value)]
    links = re.findall(r"\]\(([^)\s]+)", text) + re.findall(r'href="([^"]+)"', text)
    for image, alt, target in reference_targets(text):
        if image:
            pics.append(target)
            if not alt.strip():
                errors.append(f"图片没有 alt：{target}")
        else:
            links.append(target)
    # Normalize both sets before membership checks so HTML entities don't
    # cause an existing local image to disappear from the size calculation.
    pics = {html.unescape(target) for target in pics}
    links = {html.unescape(target) for target in links}
    for target in sorted(pics | links):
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
