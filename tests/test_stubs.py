import ast
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import stubs  # noqa: E402

COMPLETIONS = {
    "globals": [
        {"label": "BUTTON_A", "kind": "Constant", "detail": "0b010000", "doc": "Button A."},
        {"label": "screen", "kind": "Variable", "detail": "image", "doc": "The display."},
        {"label": "badge", "kind": "Variable", "detail": "Badge", "doc": "The badge."},
        {"label": "loop", "kind": "Variable", "detail": "_run | None", "doc": "The current loop."},
        {"label": "image", "kind": "Class", "insertText": "image(${1:width}, ${2:height})", "doc": "An image."},
        {"label": "vec2", "kind": "Class", "insertText": "vec2(${1:x}, ${2:y})", "doc": "A vector."},
        {"label": "run", "kind": "Class", "insertText": "run(${1:update})", "signature": {"label": "run(update, duration=None)"}, "doc": "Run a loop."},
        {"label": "clamp", "kind": "Function", "insertText": 'clamp(${1:v}, ${2:"lo"}, ${3:v})', "doc": "Clamp."},
        {"label": "print", "kind": "Function", "insertText": "print(${1:value})", "doc": "Print."},
        {"label": "time", "kind": "Module", "doc": "Time."},
        {"label": "fetch", "kind": "Module", "doc": "HTTP."},
    ],
    "members": {
        "image": [
            {"label": "load", "kind": "Method", "insertText": "load(${1:path})", "doc": "Load an image."},
            {"label": "width", "kind": "Property", "doc": "Width."},
        ],
        "badge": [{"label": "pressed", "kind": "Method", "insertText": "pressed()", "doc": "Pressed buttons."}],
        "loop": [{"label": "ticks", "kind": "Property", "doc": "Milliseconds."}],
        "time": [{"label": "ticks_ms", "kind": "Function", "insertText": "ticks_ms()", "doc": "Milliseconds."}],
        "fetch": [{"label": "url", "kind": "Class", "insertText": 'url(${1:"https://"})', "signature": {"label": "url(url, every=None)"}, "doc": "Fetch."}],
        "fetch.url": [{"label": "json", "kind": "Method", "insertText": "json()", "doc": "Parse JSON."}],
    },
}


class StubTest(unittest.TestCase):
    def setUp(self):
        self.builtins = stubs.builtins_stub(COMPLETIONS, "tufty", "abc1234")
        self.tree = ast.parse(self.builtins)
        self.names = {getattr(node, "name", None) or getattr(getattr(node, "target", None), "id", None) for node in self.tree.body}

    def test_builtins_cover_badgeware_only(self):
        self.assertTrue({"BUTTON_A", "screen", "badge", "loop", "image", "vec2", "run", "clamp", "Badge", "const"} <= self.names)
        self.assertFalse({"print", "time", "fetch", "_run"} & self.names)

    def test_variables_take_their_class(self):
        self.assertIn("screen: image\n", self.builtins)
        self.assertIn("loop: run\n", self.builtins)
        self.assertIn("    ticks: Any\n", self.builtins)

    def test_parameters_are_lenient(self):
        self.assertIn("def clamp(v: Any = ..., arg2: Any = ..., arg3: Any = ..., *args: Any, **kwargs: Any) -> Any:", self.builtins)
        self.assertIn("def __init__(self, update: Any, duration: Any = ..., *args: Any, **kwargs: Any) -> None:", self.builtins)
        self.assertIn("    @staticmethod\n    def load(path: Any = ..., *args: Any, **kwargs: Any) -> Any:", self.builtins)

    def test_operators_and_buffer(self):
        self.assertIn("    def __mul__(self, other: Any) -> Any: ...", self.builtins)
        self.assertIn("    def __buffer__(self, flags: int, /) -> memoryview: ...", self.builtins)

    def test_module_stub(self):
        text = stubs.module_stub("fetch", COMPLETIONS, "abc1234")
        ast.parse(text)
        self.assertIn("class url:\n", text)
        self.assertIn("def __init__(self, url: Any, every: Any = ..., *args: Any, **kwargs: Any) -> None:", text)
        self.assertIn("    def json(*args: Any, **kwargs: Any) -> Any:", text)

    def test_markdown(self):
        text = stubs.api_markdown(COMPLETIONS, "tufty", "abc1234")
        self.assertIn("- `BUTTON_A` (0b010000): Button A.\n", text)
        self.assertIn("### screen (image)\n", text)
        self.assertIn("#### fetch.url\n\n`url(url, every=None)`", text)
        self.assertIn("## MicroPython modules", text)
        self.assertIn("- `ticks_ms()`: Milliseconds.\n", text)


class ShippedStubTest(unittest.TestCase):
    def test_parse(self):
        for path in sorted((ROOT / "drive" / "boards").glob("*/stubs/*.pyi")):
            with self.subTest(path=path.relative_to(ROOT)):
                ast.parse(path.read_text())


if __name__ == "__main__":
    unittest.main()
