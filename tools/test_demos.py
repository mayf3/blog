"""用临时副本执行和部署相同的命令。"""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
COURSE = "cs329a-course-demo"


class DemoChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "tools").mkdir()
        shutil.copy(ROOT / "tools/check_demos.py", self.root / "tools")
        for site in ("bid-check-demo", COURSE):
            shutil.copytree(ROOT / "static" / site, self.root / "static" / site)
        shutil.copytree(self.root / "static", self.root / "public")
        self.source = self.root / "static" / COURSE
        self.dest = self.root / "public" / COURSE

    def cli(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-IB", "tools/check_demos.py", *args],
            cwd=self.root, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        return result.stderr

    def test_build_and_legacy_checkout(self):
        self.cli("--output", "public")
        (self.dest / ".nojekyll").touch()
        (self.dest / "README.md").touch()
        self.cli("--mirror", COURSE, self.dest)
        (self.dest / "index.html").write_bytes(b"old")
        self.assertIn("index.html", self.cli("--mirror", COURSE, self.dest, expected=1))

    def test_missing_poster_hidden_by_incremental_build(self):
        (self.source / "poster.png").unlink()
        self.assertIn("缺少文件", self.cli("--output", "public", expected=1))

    def test_output_must_be_an_independent_copy(self):
        self.assertIn("独立", self.cli("--output", "static", expected=1))
        (self.dest / "poster.png").unlink()
        (self.dest / "poster.png").symlink_to(self.source / "poster.png")
        self.assertIn("普通文件", self.cli("--output", "public", expected=1))

    def test_excess_or_different_output(self):
        stale = self.dest / "old.mp4"
        stale.touch()
        self.assertIn("额外文件", self.cli("--output", "public", expected=1))
        stale.unlink()
        (self.dest / "index.html").write_bytes(b"old")
        self.assertIn("不一致", self.cli("--output", "public", expected=1))

    def test_same_damaged_media_in_both_copies(self):
        for folder in (self.source, self.dest):
            (folder / "poster.png").write_bytes(b"broken")
        self.assertIn("poster.png", self.cli("--output", "public", expected=1))

    def test_broken_references(self):
        page = self.source / "index.html"
        original = page.read_bytes()
        page.write_bytes(original + b'<a href="#">placeholder</a>')
        self.assertIn("链接", self.cli(expected=1))
        page.write_bytes(original.replace(b"poster.png", b"missing.png"))
        self.assertIn("封面", self.cli(expected=1))
        page.write_bytes(original.replace(b".mp4", b".invalid"))
        self.assertIn("视频", self.cli(expected=1))


if __name__ == "__main__":
    unittest.main()
