"""Local README checker regressions; run python3 -m unittest discover -s tests."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check


class CheckTests(unittest.TestCase):
    def verify(self, markdown, files=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path, content in files:
                (root / path).write_bytes(content)
            readme = root / "README.md"
            readme.write_text(markdown, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ok = check.check(readme, False)
            return ok, out.getvalue()

    def test_missing_responsive_candidate(self):
        ok, out = self.verify(
            '<picture><source srcset="hero.png 1x,missing@2x.png 2x">'
            '<img src="hero.png" alt="Hero"></picture>',
            [("hero.png", b"test")],
        )
        self.assertFalse(ok)
        self.assertIn("missing@2x.png", out)

    def test_valid_responsive_candidates(self):
        ok, out = self.verify(
            '<img srcset="hero.png 1x,hero@2x.png 2x, " src="hero.png" alt="Hero">',
            [("hero.png", b"test"), ("hero@2x.png", b"test")],
        )
        self.assertTrue(ok, out)
        self.assertIn("本地图片 2 张", out)

    def test_srcset_data_url_and_comma_in_filename(self):
        ok, out = self.verify(
            '<img srcset="data:image/svg+xml,%3Csvg%3E 1x,photo,large.png 2x" '
            'src="photo,large.png" alt="Hero">',
            [("photo,large.png", b"test")],
        )
        self.assertTrue(ok, out)
        self.assertIn("本地图片 1 张", out)

    def test_missing_full_reference_link(self):
        ok, out = self.verify("[Installation][install]\n\n[install]: missing-install.md\n")
        self.assertFalse(ok)
        self.assertIn("missing-install.md", out)

    def test_collapsed_and_shortcut_reference_links(self):
        markdown = "[Docs][] and [Guide].\n\n[docs]: missing.md\n[guide]: missing-guide.md\n"
        ok, out = self.verify(markdown)
        self.assertFalse(ok)
        self.assertIn("missing.md", out)
        self.assertIn("missing-guide.md", out)

    def test_reference_image_counts_and_alt(self):
        ok, out = self.verify(
            "![Hero][pic]\n![][pic]\n\n[pic]: picture.png\n",
            [("picture.png", b"test")],
        )
        self.assertFalse(ok)
        self.assertIn("本地图片 1 张", out)
        self.assertIn("图片没有 alt", out)

    def test_reference_plain_unresolved_unused_and_code(self):
        markdown = (
            "Something [ordinary], [missing label][not-defined].\n"
            "```md\n[bad]\n```\n\n[unused]: missing.md\n[bad]: missing-code.md\n"
        )
        ok, out = self.verify(markdown)
        self.assertTrue(ok, out)

    def test_first_definition_and_whitespace_normalization(self):
        markdown = (
            '[Docs][  BEST   link ]\n\n[best link]: <user guide.md> "Documentation"\n'
            '[BEST LINK]: missing.md\n'
        )
        ok, out = self.verify(markdown, [("user guide.md", b"# User guide")])
        self.assertTrue(ok, out)

    def test_invalid_reference_definition_is_plain_text(self):
        markdown = "See [note].\n\n[note]: ordinary explanatory text.\n"
        ok, out = self.verify(markdown)
        self.assertTrue(ok, out)

    def test_reference_anchor(self):
        ok, out = self.verify(
            "[Guide][docs]\n\n[docs]: guide.md#not-there\n",
            [("guide.md", b"# Present")],
        )
        self.assertFalse(ok)
        self.assertIn("锚点不存在", out)

    def test_inline_links_unchanged(self):
        ok, out = self.verify(
            '![Hero](hero.png) [Guide](guide.md#present)\n',
            [("hero.png", b"test"), ("guide.md", b"# Present")],
        )
        self.assertTrue(ok, out)

    def test_html_entity_image_size(self):
        ok, out = self.verify(
            '<img src="photo&amp;large.png" alt="Hero">',
            [("photo&large.png", b"x" * (check.LIMIT + 1))],
        )
        self.assertFalse(ok)
        self.assertIn("超过 5 MB", out)


if __name__ == "__main__":
    unittest.main()
