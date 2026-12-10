import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import drive  # noqa: E402


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.directory.name)
        (self.root / "boards" / "tufty" / "stubs" / "__pycache__").mkdir(parents=True)
        (self.root / "boards" / "tufty" / "stubs" / "a.pyi").write_text("x: int\n")
        (self.root / "boards" / "tufty" / "stubs" / "__pycache__" / "a.pyc").write_bytes(b"pyc")
        (self.root / "index.html").write_text("<h1>@NAME@ @VERSION@ @UNKNOWN@</h1>")
        (self.root / "icon.png").write_bytes(b"\x89PNG@NAME@")

    def tearDown(self):
        self.directory.cleanup()

    def manifest(self, text):
        path = self.root / "manifest.txt"
        path.write_text(text)
        return drive.parse_manifest(path, "tufty")

    def test_board_substitution_and_directories(self):
        entries = self.manifest("index.html  index.html\n\n# a note\nstubs/  boards/$(BOARD)/stubs/\n")
        files = drive.expand(entries)
        self.assertEqual(sorted(files), ["index.html", "stubs/a.pyi"])

    def test_errors(self):
        for text in ("index.html\n", "/index.html index.html\n", "../x index.html\n", "stubs boards/tufty/stubs/\n"):
            with self.assertRaises(drive.ManifestError, msg=text):
                self.manifest(text)
        with self.assertRaises(drive.ManifestError):
            drive.expand(self.manifest("missing.txt missing.txt\n"))

    def test_stage_fills_templates(self):
        files = drive.expand(self.manifest("index.html index.html\nicon.png icon.png\n"))
        output = self.root / "out"
        (output / "stale").mkdir(parents=True)
        drive.stage(files, drive.tokens("tufty", "v4.0.0"), output)
        self.assertEqual((output / "index.html").read_text(), "<h1>Tufty 2350 v4.0.0 @UNKNOWN@</h1>")
        self.assertEqual((output / "icon.png").read_bytes(), b"\x89PNG@NAME@")
        self.assertFalse((output / "stale").exists())

    def test_depfile(self):
        path = self.root / "drive.d"
        drive.write_depfile(path, pathlib.Path("/build/drive.img"), [pathlib.Path("/a b/c"), pathlib.Path("/d")])
        self.assertEqual(path.read_text(), "/build/drive.img: \\\n  /a\\ b/c \\\n  /d\n")


class ShippedManifestTest(unittest.TestCase):
    def test_every_board_expands(self):
        for board in drive.BOARDS:
            files = drive.expand(drive.parse_manifest(ROOT / "drive" / "manifest.txt", board))
            for name in ("index.html", "AGENTS.md", "badgeware/mcpserver.py", "badgeware/stubs/__builtins__.pyi", "badgeware/docs/api.md", "apps/hello/__init__.py"):
                self.assertIn(name, files, board)


if __name__ == "__main__":
    unittest.main()
