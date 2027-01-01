"""Regression checks for preview capture and local Markdown privacy."""
import base64
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import render

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jX6kAAAAASUVORK5CYII="
)
HAS_LOCAL = importlib.util.find_spec("markdown_it") is not None and importlib.util.find_spec("nh3") is not None


class RenderTests(unittest.TestCase):
    def test_failed_capture_preserves_existing_image(self):
        with tempfile.TemporaryDirectory() as work:
            page = Path(work) / "page.html"
            page.write_text("hello")
            out = Path(work) / "existing.png"
            out.write_bytes(PNG)
            with patch("render.subprocess.run", return_value=subprocess.CompletedProcess([], 1, b"", b"browser error")):
                self.assertFalse(render.capture("chrome", page, out, 100, 100))
            self.assertEqual(out.read_bytes(), PNG)

    def test_truncated_output_is_not_success(self):
        with tempfile.TemporaryDirectory() as work:
            page = Path(work) / "page.html"
            page.write_text("hello")
            out = Path(work) / "existing.png"
            out.write_bytes(PNG)

            def incomplete(cmd, **kwargs):
                Path(next(x.split("=", 1)[1] for x in cmd if x.startswith("--screenshot="))).write_bytes(PNG[:24])
                return subprocess.CompletedProcess(cmd, 0, b"", b"")

            with patch("render.subprocess.run", side_effect=incomplete):
                self.assertFalse(render.capture("chrome", page, out, 100, 100))
            self.assertEqual(out.read_bytes(), PNG)

    def test_success_replaces_image_and_passes_offline_flags(self):
        with tempfile.TemporaryDirectory() as work:
            page = Path(work) / "page.html"
            page.write_text("hello")
            out = Path(work) / "new" / "preview.png"

            def success(cmd, **kwargs):
                self.assertIn("--proxy-server=http://127.0.0.1:9", cmd)
                self.assertIn("--proxy-bypass-list=<-loopback>", cmd)
                temp = Path(next(x.split("=", 1)[1] for x in cmd if x.startswith("--screenshot=")))
                self.assertNotEqual(temp, out)
                temp.write_bytes(PNG)
                return subprocess.CompletedProcess(cmd, 0, b"", b"")

            with patch("render.subprocess.run", side_effect=success):
                self.assertTrue(render.capture("chrome", page, out, 100, 100, offline=True))
            self.assertEqual(out.read_bytes(), PNG)

    @unittest.skipIf(os.name == "nt", "POSIX executables report --version")
    def test_broken_browser_is_not_selected(self):
        with tempfile.TemporaryDirectory() as work:
            broken = Path(work) / "chromium"
            valid = Path(work) / "chrome"
            broken.touch()
            valid.touch()
            with patch.dict(os.environ, {"README_DESIGN_BROWSER": ""}),                  patch("render.shutil.which", side_effect=lambda n: str(broken) if n == "chromium" else str(valid) if n == "chrome" else None),                  patch("render.usable_browser", side_effect=lambda p: p == str(valid)):
                self.assertEqual(render.browser(), str(valid))
            with patch.dict(os.environ, {"README_DESIGN_BROWSER": str(broken)}),                  patch("render.usable_browser", return_value=False):
                with self.assertRaisesRegex(SystemExit, "浏览器不可用"):
                    render.browser()

    def test_remote_image_references_rejected(self):
        for src in ("https://example.com/img.png", "//example.com/img.png", "http://127.0.0.1/x",
                    "/tmp/x.png", "file:///tmp/x.png", "\\example.com\\img.png", "javascript:alert(1)"):
            self.assertIsNone(render.local_image(src), src)
        self.assertEqual(render.local_image("../assets/logo.svg"), "../assets/logo.svg")
        self.assertTrue(render.local_image("data:image/png;base64,abc"))

    def test_repo_scope_includes_sibling_assets_but_not_outside_files(self):
        with tempfile.TemporaryDirectory() as work:
            top = Path(work)
            project = top / "project"
            docs = project / "docs"
            docs.mkdir(parents=True)
            (project / ".git").mkdir()
            (project / "assets").mkdir()
            src = docs / "README.md"
            self.assertEqual(render.local_image("../assets/hero.png", src), "../assets/hero.png")
            self.assertEqual(render.local_image("../assets/a%20b.png", src), "../assets/a%20b.png")
            for url in ("../../outside.png", "%2e%2e/%2e%2e/outside.png",
                        "%2fetc/passwd", "%5c%5cserver/secret.png", "C%3a/private.png"):
                self.assertIsNone(render.local_image(url, src), url)
            standalone = top / "standalone" / "README.md"
            with patch("render.root", return_value=standalone.parent.resolve()):
                self.assertIsNone(render.local_image("../private.png", standalone))
            outside = top / "outside.png"
            outside.write_bytes(PNG)
            try:
                (docs / "symlink.png").symlink_to(outside)
            except (OSError, NotImplementedError):
                pass  # Windows may not enable symlink creation for this account.
            else:
                self.assertIsNone(render.local_image("symlink.png", src))

    @unittest.skipUnless(HAS_LOCAL, "optional offline dependencies not installed")
    def test_srcset_handles_commas_and_filters_outside_candidates(self):
        with tempfile.TemporaryDirectory() as work:
            src = Path(work) / "README.md"
            (src.parent / ".git").mkdir()
            source = '<img alt="sample" srcset="data:image/png;base64,AAAA 1x, photo,large.png 2x, ../outside.png 3x, https://remote.invalid/a,b.png 4x">'
            body = render.offline_body(source, src)
            self.assertIn('srcset="data:image/png;base64,AAAA 1x, photo,large.png 2x"', body)
            self.assertNotIn("outside.png", body)
            self.assertNotIn("remote.invalid", body)
            self.assertNotIn("AAAA 1x, AAAA", body)

    @unittest.skipUnless(HAS_LOCAL, "optional offline dependencies not installed")
    def test_offline_markdown_keeps_layout_and_strips_active_remote_content(self):
        source = """# 预览

<picture><source media="(prefers-color-scheme: dark)" srcset="dark.png 1x, https://remote.invalid/d.png 2x"><img src="assets/hero.png" width="90%" alt="示例" onerror="alert(1)"></picture>

<script>BAD_SCRIPT</script><iframe src="https://remote.invalid/frame"></iframe>
<img alt="远程图" src="http://127.0.0.1/badge">
<img src="https://remote.invalid/img.png" alt="远程徽章">

[链接](https://example.com)

| it | works |
|---|---|
| ~~x~~ | yes |
"""
        body = render.offline_body(source)
        self.assertIn("<h1>预览</h1>", body)
        self.assertIn("<picture>", body)
        self.assertIn('srcset="dark.png 1x"', body)
        self.assertIn('src="assets/hero.png"', body)
        self.assertIn('width="90%"', body)
        self.assertIn("<table>", body)
        self.assertIn("<s>x</s>", body)
        for bad in ("BAD_SCRIPT", "onerror=", "iframe", "remote.invalid", "127.0.0.1"):
            self.assertNotIn(bad, body)

    @unittest.skipUnless(HAS_LOCAL, "optional offline dependencies not installed")
    def test_offline_main_uses_local_content_and_never_gh(self):
        with tempfile.TemporaryDirectory() as work:
            src = Path(work) / "README.md"
            src.write_text("# 本地图\n\n![图](local.png)\n", encoding="utf-8")
            out = Path(work) / "shots"
            observed = []

            def capture(exe, page, dest, width, height, offline=False):
                observed.append((dest.name, offline))
                self.assertTrue(offline)
                self.assertTrue(render.OFFLINE_CSP.startswith("default-src 'none'"))
                self.assertTrue(page.exists())
                if dest.name == "mobile-dark.png":
                    self.assertIn("background:#0d1117", page.read_text(encoding="utf-8"))
                    self.assertIn("width:390px", page.read_text(encoding="utf-8"))
                dest.write_bytes(PNG)
                return True

            with patch("render.browser", return_value="chrome"), patch("render.capture", side_effect=capture),                  patch("render.subprocess.run", side_effect=AssertionError("No GitHub process is allowed")):
                self.assertEqual(render.main([str(src), str(out), "500", "--offline", "600"]), 0)
            self.assertEqual(len(observed), 4)
            self.assertTrue(all(offline for _, offline in observed))


if __name__ == "__main__":
    unittest.main()
