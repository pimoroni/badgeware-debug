import hashlib
import io
import json
import pathlib
import struct
import sys
import tempfile
import threading
import unittest
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import mcpserver  # noqa: E402

APP = "/apps/demo/__init__.py"
LAUNCHER = "/system/apps/menu"
SOURCE = b"import time\n\nx = 1\nwhile True:\n    x += 1\n"
STACK = [{"file": APP, "line": 3, "first": 1, "name": "<module>", "user": True}]


class FakeBadge:
    def __init__(self):
        self.condition = threading.Condition()
        self.outgoing = bytearray()
        self.incoming = b""
        self.files = {APP: SOURCE}
        self.handles = {}
        self.received = []
        self.closed = False
        self.gc_reads = 0

    @property
    def in_waiting(self):
        return len(self.outgoing)

    def read(self, size):
        with self.condition:
            self.condition.wait_for(lambda: self.outgoing or self.closed, 0.05)
            if self.closed:
                raise OSError("closed")
            data = bytes(self.outgoing[:size])
            del self.outgoing[:size]
            return data

    def close(self):
        with self.condition:
            self.closed = True
            self.condition.notify_all()

    def push(self, message, data=None):
        if data is not None:
            message["bytes"] = len(data)
        with self.condition:
            self.outgoing += json.dumps(message).encode() + b"\n" + (data or b"")
            self.condition.notify_all()

    def write(self, data):
        self.incoming += data
        while b"\n" in self.incoming:
            line, rest = self.incoming.split(b"\n", 1)
            header = json.loads(line)
            size = header.get("bytes", 0)
            payload, self.incoming = rest[:size], rest[size:]
            self.received.append(header)
            self.handle(header, payload)

    def children(self, path):
        prefix = path.rstrip("/") + "/"
        entries = {}
        for name, data in self.files.items():
            if name.startswith(prefix):
                head, _, rest = name[len(prefix):].partition("/")
                entries[head] = {"name": head, "type": "dir" if rest else "file", "size": 0 if rest else len(data), "mtime": 0}
        return sorted(entries.values(), key=lambda entry: entry["name"])

    def reply(self, header, data=None, **fields):
        self.push({"event": header["cmd"], "id": header["id"], **fields}, data)

    def error(self, header, errno):
        self.push({"event": "error", "id": header["id"], "errno": errno, "message": "fake"})

    def handle(self, header, payload):
        cmd = header["cmd"]
        path = header.get("path")
        if cmd == "fs.stat":
            if path in self.files:
                self.reply(header, type="file", size=len(self.files[path]), mtime=0)
            elif self.children(path):
                self.reply(header, type="dir", size=0, mtime=0)
            else:
                self.error(header, "ENOENT")
        elif cmd == "fs.list":
            entries = self.children(path)
            if not entries:
                self.error(header, "ENOENT")
            else:
                self.reply(header, entries=entries[header.get("offset", 0):], more=False)
        elif cmd == "fs.remove":
            prefix = path.rstrip("/") + "/"
            self.files = {name: data for name, data in self.files.items() if name != path and not name.startswith(prefix)}
            self.reply(header)
        elif cmd == "fs.read":
            data = self.files[path][header["offset"]:header["offset"] + header["length"]]
            self.reply(header, data, eof=header["offset"] + len(data) >= len(self.files[path]))
        elif cmd == "fs.hash":
            if path in self.files:
                self.reply(header, sha256=hashlib.sha256(self.files[path]).hexdigest(), size=len(self.files[path]))
            else:
                self.error(header, "ENOENT")
        elif cmd == "fs.mkdir":
            self.reply(header)
        elif cmd == "fs.open":
            self.handles[1] = (path, b"")
            self.reply(header, handle=1)
        elif cmd == "fs.write":
            name, data = self.handles[header["handle"]]
            self.handles[header["handle"]] = (name, data + payload)
            self.reply(header, written=len(payload))
        elif cmd == "fs.close":
            name, data = self.handles.pop(header["handle"])
            self.files[name] = data
            self.reply(header, size=len(data))
        elif cmd == "app.run":
            self.reply(header)
            self.push({"event": "fs.state", "state": "running", "app": path})
            if header["debug"]:
                self.push({"event": "ready"})
        elif cmd == "init":
            self.push({"event": "stopped", "reason": "breakpoint", "stack": STACK})
        elif cmd == "continue":
            self.push({"event": "continued"})
            self.push({"event": "terminated"})
            self.push({"event": "fs.state", "state": "running", "app": LAUNCHER})
        elif cmd == "scopes":
            self.reply(header, locals=None, globals=[{"name": "x", "type": "int", "value": "1", "ref": 0}])
        elif cmd == "mem.gc":
            self.gc_reads += 1
            scale = self.gc_reads
            self.reply(header, block=32, ticks_us=0xFFFFFFFF - 999_999 + (scale - 1) * 2_000_000 & 0xFFFFFFFF, allocs=1000 * scale, alloc_blocks=4000 * scale, alloc_failures=0, frees=10 * scale, free_blocks=20 * scale, reallocs=5 * scale, collections=2 * scale, swept=900 * scale, collect_us=8000 * scale, collect_us_max=5000)
        elif cmd == "screen":
            self.push({"event": "screen", "id": header["id"], "width": 2, "height": 1, "format": "RGB565"}, struct.pack("<HH", 0xF800, 0x001F))


def decode_png(data):
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    offset = 8
    chunks = {}
    while offset < len(data):
        length, kind = struct.unpack(">I4s", data[offset:offset + 8])
        chunks[kind] = chunks.get(kind, b"") + data[offset + 8:offset + 8 + length]
        offset += 12 + length
    width, height, depth, color = struct.unpack(">IIBB", chunks[b"IHDR"][:10])
    return width, height, depth, color, zlib.decompress(chunks[b"IDAT"])


class LinkTest(unittest.TestCase):
    def setUp(self):
        self.badge = FakeBadge()
        self.link = mcpserver.Link(self.badge, ident={"board": "Fake"})

    def tearDown(self):
        self.link.close()

    def test_read_with_payload(self):
        self.assertEqual(self.link.get(APP), SOURCE)

    def test_device_error(self):
        with self.assertRaises(mcpserver.DeviceError) as caught:
            self.link.request("fs.stat", path="/missing")
        self.assertEqual(caught.exception.errno, "ENOENT")

    def test_put_creates_parent(self):
        self.link.put("/apps/new/main.py", b"x" * (mcpserver.CHUNK + 5))
        self.assertEqual(self.badge.files["/apps/new/main.py"], b"x" * (mcpserver.CHUNK + 5))
        self.assertEqual(self.badge.received[0], {"cmd": "fs.mkdir", "id": 1, "path": "/apps/new", "parents": True})

    def test_closed_link(self):
        self.badge.close()
        self.assertTrue(self.link.wait(lambda: False, 1))
        with self.assertRaises(mcpserver.BadgeError):
            self.link.request("fs.info")


class SessionTest(unittest.TestCase):
    def setUp(self):
        self.badge = FakeBadge()
        self.session = mcpserver.Session(lambda: mcpserver.Link(self.badge))

    def tearDown(self):
        self.session.link.close()

    def test_debug_run(self):
        status = self.session.call("run", {"path": APP, "debug": True, "breakpoints": {APP: [3]}})
        self.assertIn("Paused (breakpoint)", status)
        self.assertIn(f"#0 <module> at {APP}:3", status)
        self.assertIn("x = 1", status)
        init = next(header for header in self.badge.received if header["cmd"] == "init")
        self.assertEqual(init["breakpoints"], {APP: [3]})
        self.assertTrue(init["breakOnException"])

        self.assertIn("x: int = 1", self.session.call("variables", {}))

        status = self.session.call("continue", {"wait": 2})
        self.assertIn(f"{APP} has ended", status)
        with self.assertRaises(mcpserver.BadgeError):
            self.session.call("variables", {})

    def test_run_missing_path(self):
        with self.assertRaises(mcpserver.DeviceError):
            self.session.call("run", {"path": "/missing.py"})

    def test_screenshot(self):
        self.session.call("run", {"path": APP, "debug": True})
        image, text = self.session.call("screenshot", {})
        self.assertEqual(text["text"], "2x1 RGB565")
        width, height, _, color, rows = decode_png(mcpserver.base64.b64decode(image["data"]))
        self.assertEqual((width, height, color), (320, 160, 2))
        self.assertEqual(rows[1:4], b"\xff\x00\x00")
        self.assertEqual(rows[-3:], b"\x00\x00\xff")

    def test_screenshot_needs_debugger(self):
        with self.assertRaises(mcpserver.BadgeError):
            self.session.call("screenshot", {})

    def test_upload_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / "lib").mkdir()
            (root / "__pycache__").mkdir()
            (root / "__init__.py").write_text("print(1)\n")
            (root / "lib" / "util.py").write_text("y = 2\n")
            (root / "__pycache__" / "x.pyc").write_bytes(b"pyc")
            (root / ".hidden").write_text("no")
            result = self.session.call("upload", {"local_path": directory, "path": "/apps/up"})
        self.assertIn("Copied 2 of 2 files", result)
        self.assertEqual(self.badge.files["/apps/up/lib/util.py"], b"y = 2\n")
        self.assertNotIn("/apps/up/.hidden", self.badge.files)


class SyncTest(unittest.TestCase):
    def setUp(self):
        self.badge = FakeBadge()
        self.badge.files.update({
            "/apps/up/__init__.py": b"print(1)\n",
            "/apps/up/old.py": b"old\n",
            "/apps/up/gone/a.png": b"png",
            "/apps/up/.keep": b"",
            "/apps/other/__init__.py": b"other\n",
        })
        self.session = mcpserver.Session(lambda: mcpserver.Link(self.badge))
        self.directory = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.directory.name)
        (self.root / "lib").mkdir()
        (self.root / "__init__.py").write_text("print(1)\n")
        (self.root / "lib" / "util.py").write_text("y = 2\n")

    def tearDown(self):
        self.session.link.close()
        self.directory.cleanup()

    def test_dry_run_changes_nothing(self):
        before = dict(self.badge.files)
        result = self.session.call("upload", {"local_path": str(self.root), "path": "/apps/up", "delete": True, "dry_run": True})
        self.assertIn("Would copy 1 of 2 files (1 unchanged)\n/apps/up/lib/util.py", result)
        self.assertIn("Would delete 2:\n/apps/up/gone/\n/apps/up/old.py", result)
        self.assertEqual(self.badge.files, before)

    def test_delete_mirrors_the_directory(self):
        self.session.call("upload", {"local_path": str(self.root), "path": "/apps/up", "delete": True})
        self.assertEqual(sorted(name for name in self.badge.files if name.startswith("/apps/up/")), ["/apps/up/.keep", "/apps/up/__init__.py", "/apps/up/lib/util.py"])
        self.assertIn("/apps/other/__init__.py", self.badge.files)
        self.assertIn("Copied 0 of 2 files (2 unchanged)", self.session.call("upload", {"local_path": str(self.root), "path": "/apps/up", "delete": True}))

    def test_delete_refuses_root(self):
        with self.assertRaises(mcpserver.BadgeError):
            self.session.call("upload", {"local_path": str(self.root), "path": "/", "delete": True})

    def test_download(self):
        target = self.root / "copy"
        result = self.session.call("download", {"path": "/apps/up", "local_path": str(target)})
        self.assertIn("Downloaded 3 of 3 files", result)
        self.assertEqual((target / "gone" / "a.png").read_bytes(), b"png")
        self.assertFalse((target / ".keep").exists())
        self.assertIn("Downloaded 0 of 3 files (3 unchanged)", self.session.call("download", {"path": "/apps/up", "local_path": str(target)}))
        self.session.call("download", {"path": "/apps/other/__init__.py", "local_path": str(self.root)})
        self.assertEqual((self.root / "__init__.py").read_text(), "other\n")


class GcStatsTest(unittest.TestCase):
    def test_rates_across_a_ticks_wrap(self):
        badge = FakeBadge()
        session = mcpserver.Session(lambda: mcpserver.Link(badge, ident={"features": ["mem", "gc"]}))
        result = session.call("gc_stats", {"seconds": 0})
        session.link.close()
        self.assertIn("Over 2.00 s:", result)
        self.assertIn("1000 allocations (500/s), 125.0 KB (62.5 KB/s), 0 failed", result)
        self.assertIn("2 collections taking 8.0 ms, 900 objects reclaimed", result)
        self.assertIn("2000 allocations (250 KB), 4 collections taking 16.0 ms, longest 5.0 ms", result)

    def test_needs_counters(self):
        session = mcpserver.Session(lambda: mcpserver.Link(FakeBadge(), ident={"features": ["mem"]}))
        with self.assertRaises(mcpserver.BadgeError):
            session.call("gc_stats", {"seconds": 0})
        session.link.close()

    def test_reset_during_sample(self):
        with self.assertRaises(mcpserver.BadgeError):
            mcpserver.gc_report({"allocs": 50, "collections": 1}, {"allocs": 3, "collections": 0})


class ImageTest(unittest.TestCase):
    def test_rgba_unscaled(self):
        pixels = bytes(range(4)) * 320
        width, height, depth, color, rows = decode_png(mcpserver.screen_png(320, 1, None, pixels))
        self.assertEqual((width, height, depth, color), (320, 1, 8, 6))
        self.assertEqual(rows, b"\x00" + pixels)


class HeapTest(unittest.TestCase):
    def test_stats(self):
        table = bytes([0b10100001, 0b00000000, 0b00001001])
        stats = mcpserver.heap_stats(table, 32, 12)
        self.assertEqual(stats["allocations"], 2)
        self.assertEqual(stats["free"], 7 * 32)
        self.assertEqual(stats["used"], 5 * 32)
        self.assertEqual(stats["largest_free"], 4 * 32)


class ProtocolTest(unittest.TestCase):
    def exchange(self, *messages):
        source = io.StringIO("".join(json.dumps(message) + "\n" for message in messages))
        sink = io.StringIO()
        mcpserver.serve(mcpserver.Session(lambda: None), source, sink)
        return [json.loads(line) for line in sink.getvalue().splitlines()]

    def test_handshake_and_list(self):
        replies = self.exchange(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "nope"},
        )
        self.assertEqual(len(replies), 3)
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-06-18")
        tools = {entry["name"]: entry for entry in replies[1]["result"]["tools"]}
        self.assertIn("continue", tools)
        self.assertEqual(tools["run"]["inputSchema"]["required"], ["path"])
        self.assertEqual(tools["status"]["inputSchema"]["required"], [])
        self.assertEqual(replies[2]["error"]["code"], -32601)

    def test_tool_errors(self):
        replies = self.exchange(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "missing"}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "set_breakpoints", "arguments": {"bogus": 1}}},
        )
        self.assertTrue(replies[0]["result"]["isError"])
        self.assertTrue(replies[1]["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
