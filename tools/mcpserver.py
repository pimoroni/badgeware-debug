# /// script
# requires-python = ">=3.10"
# dependencies = ["pyserial>=3.5"]
# ///
import argparse
import base64
import codecs
import hashlib
import inspect
import json
import os
import struct
import sys
import threading
import time
import traceback
import zlib

import serial
from serial.tools import list_ports

VID = 0x2E8A
PIDS = {0x1100, 0x1101, 0x1102}
PROTOCOL = 1
REQUIRED_FEATURES = ("fs", "app")
CHUNK = 4096
PROBE_TIMEOUT = 1.5
REPLY_TIMEOUT = 15
RESET_TIMEOUT = 20
CONSOLE_LIMIT = 64 * 1024
STACK_LIMIT = 8
SCREENSHOT_MIN_WIDTH = 320
MCP_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
DRIVE_FIRMWARE = "@VERSION@"

INSTRUCTIONS = """Controls and debugs a Badgeware badge (Tufty, Badger or Blinky 2350) over USB.
Paths are absolute paths on the badge, such as /apps/hello/__init__.py. Copy local files across with upload.
run starts an app; with debug it pauses at breakpoints and uncaught exceptions. While paused, use variables, expand and evaluate, then continue or step.
Tools report the app's console output (print, tracebacks) since the last call."""


class BadgeError(Exception):
    pass


class MethodNotFound(Exception):
    pass


class DeviceError(BadgeError):
    def __init__(self, message):
        self.errno = message.get("errno")
        text = message.get("message") or "failed"
        super().__init__(f"{self.errno}: {text}" if self.errno else text)


def parse_line(line):
    line = line.strip()
    if not line.startswith(b"{"):
        return None
    try:
        return json.loads(line)
    except ValueError:
        return None


def same_path(a, b):
    return a is not None and b is not None and a.rstrip("/") == b.rstrip("/")


class Link:
    def __init__(self, aux, repl=None, ident=None):
        self.aux = aux
        self.repl = repl
        self.ident = ident or {}
        self.condition = threading.Condition()
        self.closed = False
        self.next_id = 1
        self.waiting = set()
        self.replies = {}
        self.state = "unknown"
        self.app = None
        self.console = ""
        self.end_run()
        threading.Thread(target=self._read_aux, daemon=True).start()
        if repl is not None:
            threading.Thread(target=self._read_repl, daemon=True).start()

    def begin_run(self, path, debug):
        with self.condition:
            self.run_path = path
            self.run_started = False
            self.run_ended = False
            self.debugging = debug
            self.ready = False
            self.stopped = None
            self.stops = 0

    def end_run(self):
        with self.condition:
            self.run_path = None
            self.run_started = False
            self.run_ended = True
            self.debugging = False
            self.ready = False
            self.stopped = None
            self.stops = 0

    def close(self):
        with self.condition:
            self.closed = True
            self.condition.notify_all()
        for port in (self.aux, self.repl):
            if port is not None:
                try:
                    port.close()
                except (OSError, serial.SerialException):
                    pass

    def _read_aux(self):
        buffer = b""
        header = None
        try:
            while not self.closed:
                buffer += self.aux.read(self.aux.in_waiting or 1)
                while True:
                    if header is not None:
                        if len(buffer) < header["bytes"]:
                            break
                        header["data"], buffer = buffer[:header["bytes"]], buffer[header["bytes"]:]
                        self._receive(header)
                        header = None
                    elif b"\n" in buffer:
                        line, buffer = buffer.split(b"\n", 1)
                        message = parse_line(line)
                        if message is None:
                            continue
                        if "bytes" in message:
                            header = message
                        else:
                            self._receive(message)
                    else:
                        break
        except Exception:  # noqa: BLE001
            pass
        self.close()

    def _read_repl(self):
        decoder = codecs.getincrementaldecoder("utf-8")("replace")
        try:
            while not self.closed:
                text = decoder.decode(self.repl.read(self.repl.in_waiting or 1))
                if text:
                    with self.condition:
                        self._append(text)
        except Exception:  # noqa: BLE001
            pass

    def _append(self, text):
        self.console = (self.console + text)[-CONSOLE_LIMIT:]

    def _receive(self, message):
        with self.condition:
            if message.get("id") in self.waiting:
                self.replies[message["id"]] = message
            else:
                self._event(message)
            self.condition.notify_all()

    def _event(self, message):
        name = message.get("event")
        if name == "fs.state":
            self.state = message.get("state")
            self.app = message.get("app")
            if self.run_path is not None:
                if self.state == "running" and same_path(self.app, self.run_path):
                    self.run_started = True
                elif self.run_started:
                    self.run_ended = True
        elif name == "ready":
            self.ready = True
        elif name == "stopped":
            self.stopped = message
            self.stops += 1
        elif name == "continued":
            self.stopped = None
        elif name == "terminated":
            self.debugging = False
            self.stopped = None
            self.run_ended = True
        elif name == "output":
            self._append(str(message.get("text", "")) + "\n")

    def send(self, cmd, payload=None, reply=False, **fields):
        with self.condition:
            if self.closed:
                raise BadgeError("The badge disconnected.")
            request_id = self.next_id
            self.next_id += 1
            if reply:
                self.waiting.add(request_id)
        header = {"cmd": cmd, "id": request_id, **fields}
        if payload is not None:
            header["bytes"] = len(payload)
        try:
            self.aux.write(json.dumps(header).encode() + b"\n" + (payload or b""))
        except (OSError, serial.SerialException) as e:
            self.close()
            raise BadgeError("The badge disconnected.") from e
        return request_id

    def request(self, cmd, payload=None, timeout=REPLY_TIMEOUT, **fields):
        request_id = self.send(cmd, payload, reply=True, **fields)
        with self.condition:
            self.condition.wait_for(lambda: request_id in self.replies or self.closed, timeout)
            self.waiting.discard(request_id)
            message = self.replies.pop(request_id, None)
        if message is None:
            raise BadgeError("The badge disconnected." if self.closed else f"The badge did not reply to {cmd}.")
        if message.get("event") == "error":
            raise DeviceError(message)
        return message

    def wait(self, predicate, timeout):
        with self.condition:
            return self.condition.wait_for(lambda: predicate() or self.closed, timeout)

    def take_console(self):
        with self.condition:
            text = self.console
            self.console = ""
        return text

    def get(self, path):
        data = b""
        while True:
            reply = self.request("fs.read", path=path, offset=len(data), length=CHUNK)
            data += reply["data"]
            if reply["eof"]:
                return data

    def put(self, path, data):
        parent = path.rsplit("/", 1)[0]
        if parent:
            try:
                self.request("fs.mkdir", path=parent, parents=True)
            except DeviceError as e:
                if e.errno != "EEXIST":
                    raise
        handle = self.request("fs.open", path=path, size=len(data))["handle"]
        try:
            for offset in range(0, len(data), CHUNK):
                self.request("fs.write", data[offset:offset + CHUNK], handle=handle, offset=offset)
        except BadgeError:
            if not self.closed:
                self.request("fs.abort", handle=handle)
            raise
        self.request("fs.close", handle=handle)

    def hash(self, path):
        try:
            return self.request("fs.hash", path=path)["sha256"]
        except DeviceError as e:
            if e.errno == "ENOENT":
                return None
            raise

    def list(self, path):
        entries = []
        while True:
            reply = self.request("fs.list", path=path, offset=len(entries))
            entries += reply["entries"]
            if not reply["more"]:
                return entries

    def read_memory(self, address, length):
        data = b""
        while len(data) < length:
            data += self.request("mem.read", address=address + len(data), length=min(CHUNK, length - len(data)))["data"]
        return data


def badge_ports():
    ports = [port for port in list_ports.comports() if port.vid == VID and port.pid in PIDS]
    return sorted(ports, key=lambda port: port.device, reverse=True)


def read_until(port, accept):
    deadline = time.monotonic() + PROBE_TIMEOUT
    while time.monotonic() < deadline:
        message = parse_line(port.readline())
        if message is not None and accept(message):
            return message
    return None


def probe(path):
    try:
        with serial.Serial(path, timeout=PROBE_TIMEOUT) as port:
            port.reset_input_buffer()
            port.write(b'{"cmd": "fs.info", "id": 0}\n')
            if read_until(port, lambda message: message.get("event") == "fs.info") is None:
                return None
            port.write(b"\x03")
            return read_until(port, lambda message: message.get("ident") == "badgeware-ide")
    except (OSError, serial.SerialException):
        return None


def check_ident(ident):
    if ident.get("protocol") != PROTOCOL:
        raise BadgeError(f"The badge speaks IDE protocol {ident.get('protocol')}, this server needs {PROTOCOL}.")
    missing = [feature for feature in REQUIRED_FEATURES if feature not in ident.get("features", [])]
    if missing:
        raise BadgeError("The badge firmware has no file or app role. Update it to a newer IDE firmware.")


def connect(aux_path=None, repl_path=None):
    ports = badge_ports()
    candidates = [aux_path] if aux_path else [port.device for port in ports]
    for candidate in candidates:
        ident = probe(candidate)
        if ident is None:
            continue
        check_ident(ident)
        if repl_path is None:
            own = next((port for port in ports if port.device == candidate), None)
            sibling = next((port for port in ports if port.device != candidate and (own is None or not own.serial_number or port.serial_number == own.serial_number)), None)
            repl_path = sibling.device if sibling else None
        repl = None
        if repl_path:
            try:
                repl = serial.Serial(repl_path, timeout=0.1)
            except (OSError, serial.SerialException):
                repl = None
        link = Link(serial.Serial(candidate, timeout=0.1), repl, ident)
        link.request("fs.watch", enable=True)
        info = link.request("fs.info")
        link.state, link.app = info.get("state"), info.get("app")
        return link
    if not candidates:
        raise BadgeError("No badge found. Plug it in over USB.")
    raise BadgeError(f"No badge answered on {', '.join(candidates)}. Is it running the Badgeware IDE firmware?")


def png(width, height, channels, pixels):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    stride = width * channels
    rows = b"".join(b"\x00" + bytes(pixels[y * stride:(y + 1) * stride]) for y in range(height))
    header = struct.pack(">IIBBBBB", width, height, 8, 2 if channels == 3 else 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def screen_png(width, height, pixel_format, data):
    if pixel_format == "RGB565":
        channels = 3
        pixels = bytearray(width * height * 3)
        for index, (word,) in enumerate(struct.iter_unpack("<H", data[:width * height * 2])):
            red, green, blue = (word >> 11) & 0x1F, (word >> 5) & 0x3F, word & 0x1F
            pixels[index * 3:index * 3 + 3] = bytes(((red << 3) | (red >> 2), (green << 2) | (green >> 4), (blue << 3) | (blue >> 2)))
    else:
        channels = 4
        pixels = data
    scale = max(1, SCREENSHOT_MIN_WIDTH // width)
    if scale > 1:
        stride = width * channels
        scaled = bytearray()
        for y in range(height):
            row = pixels[y * stride:(y + 1) * stride]
            wide = b"".join(bytes(row[x * channels:(x + 1) * channels]) * scale for x in range(width))
            scaled += wide * scale
        pixels, width, height = scaled, width * scale, height * scale
    return png(width, height, channels, pixels)


def heap_stats(table, block_bytes, blocks):
    free = allocations = run = largest = 0
    for block in range(blocks):
        kind = (table[block >> 2] >> ((block & 3) * 2)) & 3
        if kind == 0:
            free += 1
            run += 1
            largest = max(largest, run)
        else:
            run = 0
            if kind == 1:
                allocations += 1
    return {
        "blocks": blocks,
        "allocations": allocations,
        "free": free * block_bytes,
        "used": (blocks - free) * block_bytes,
        "largest_free": largest * block_bytes,
    }


def skipped(name):
    return name.startswith(".") or name == "__pycache__"


def local_files(local_path, path):
    if os.path.isfile(local_path):
        return [(local_path, path)]
    if not os.path.isdir(local_path):
        raise BadgeError(f"{local_path} does not exist.")
    files = []
    for root, directories, names in os.walk(local_path):
        directories[:] = sorted(name for name in directories if not skipped(name))
        for name in sorted(names):
            if not skipped(name):
                relative = os.path.relpath(os.path.join(root, name), local_path).replace(os.sep, "/")
                files.append((os.path.join(root, name), f"{path.rstrip('/')}/{relative}"))
    return files


def remote_tree(link, path):
    files, directories = [], []

    def walk(directory):
        for entry in link.list(directory):
            if skipped(entry["name"]):
                continue
            full = f"{directory.rstrip('/')}/{entry['name']}"
            if entry["type"] == "dir":
                directories.append(full)
                walk(full)
            else:
                files.append(full)

    try:
        walk(path)
    except DeviceError as e:
        if e.errno != "ENOENT":
            raise
    return files, directories


def parents(path):
    parts = path.split("/")
    return {"/".join(parts[:index]) for index in range(2, len(parts))}


def surplus(remote_files, remote_directories, destinations):
    wanted = set(destinations)
    wanted_directories = set().union(*(parents(item) for item in destinations)) if destinations else set()
    directories = [item for item in remote_directories if item not in wanted_directories]
    directories = [item for item in directories if not parents(item) & set(directories)]
    files = [item for item in remote_files if item not in wanted and not parents(item) & set(directories)]
    return files, directories


def format_variable(variable):
    ref = f"  [ref {variable['ref']}]" if variable.get("ref") else ""
    return f"{variable['name']}: {variable['type']} = {variable['value']}{ref}"


TOOLS = {}

PATH = {"type": "string", "description": "Absolute path on the badge"}
FRAME = {"type": "integer", "description": "Stack frame, 0 is the innermost", "default": 0}
WAIT = {"type": "number", "description": "Seconds to wait for the app to pause or end", "default": 5}
BREAKPOINT_LINES = {
    "type": "array",
    "description": "Line numbers, or objects with line and optional condition, hitCount (N, >=N or %N) and logMessage ({expression} is substituted)",
    "items": {
        "anyOf": [
            {"type": "integer"},
            {
                "type": "object",
                "properties": {
                    "line": {"type": "integer"},
                    "condition": {"type": "string"},
                    "hitCount": {"type": "string"},
                    "logMessage": {"type": "string"},
                },
                "required": ["line"],
            },
        ],
    },
}


def tool(description, name=None, **properties):
    def register(function):
        parameters = list(inspect.signature(function).parameters.values())[1:]
        TOOLS[name or function.__name__] = {
            "function": function,
            "schema": {
                "name": name or function.__name__,
                "description": description,
                "inputSchema": {
                    "type": "object",
                    "properties": properties,
                    "required": [parameter.name for parameter in parameters if parameter.default is inspect.Parameter.empty],
                },
            },
        }
        return function

    return register


class Session:
    def __init__(self, connector):
        self.connector = connector
        self.link = None
        self.breakpoints = {}
        self.sources = {}

    def badge(self):
        if self.link is None or self.link.closed:
            self.link = None
            self.sources.clear()
            self.link = self.connector()
        return self.link

    def call(self, name, arguments):
        return TOOLS[name]["function"](self, **arguments)

    def _source_line(self, link, path, line):
        if path.startswith("/.frozen"):
            return None
        if path not in self.sources:
            try:
                self.sources[path] = link.get(path).decode("utf-8", "replace").splitlines()
            except BadgeError:
                self.sources[path] = []
        lines = self.sources[path]
        return lines[line - 1].strip() if 0 < line <= len(lines) else None

    def _status(self, link):
        lines = []
        stopped = link.stopped
        if stopped:
            heading = f"Paused ({stopped.get('reason')})"
            if stopped.get("exception"):
                heading += f": {stopped['exception']}"
            lines.append(heading)
            stack = stopped.get("stack", [])
            for index, frame in enumerate(stack[:STACK_LIMIT]):
                lines.append(f"  #{index} {frame['name']} at {frame['file']}:{frame['line']}")
                if index == 0:
                    source = self._source_line(link, frame["file"], frame["line"])
                    if source:
                        lines.append(f"      {source}")
            if len(stack) > STACK_LIMIT:
                lines.append(f"  ... {len(stack) - STACK_LIMIT} more frames")
        elif link.run_path is not None and link.run_ended:
            lines.append(f"{link.run_path} has ended")
        elif link.debugging:
            lines.append(f"Running {link.run_path} under the debugger")
        elif link.state == "running":
            lines.append(f"Running {link.app}")
        elif link.state == "held":
            lines.append("Held: no app is running")
        else:
            lines.append(f"State: {link.state}")
        console = link.take_console()
        if console.strip():
            lines += ["", "Console:", console.rstrip()]
        return "\n".join(lines)

    def _paused(self):
        link = self.badge()
        if link.stopped is None:
            raise BadgeError("The app is not paused in the debugger.")
        return link

    def _resume(self, cmd, wait, **fields):
        link = self._paused()
        stops = link.stops
        link.send(cmd, **fields)
        link.wait(lambda: link.stops > stops or link.run_ended, wait)
        return self._status(link)

    def _with_write_access(self, link, action):
        try:
            return action()
        except DeviceError as e:
            if e.errno != "EBUSY":
                raise
        link.request("fs.lock", timeout=RESET_TIMEOUT)
        link.end_run()
        try:
            return action()
        finally:
            link.request("fs.unlock")

    @tool("Show the connected badge, its firmware and storage, and what it is doing.")
    def info(self):
        link = self.badge()
        info = link.request("fs.info")
        ident = link.ident
        used = info["blocks_used"] * info["block_size"] // 1024
        total = info["block_count"] * info["block_size"] // 1024
        lines = [
            f"{ident.get('board')} ({ident.get('model')}), firmware {ident.get('firmware')}, badgeware {ident.get('version')}",
            f"Storage: {used} of {total} KB used",
        ]
        if not DRIVE_FIRMWARE.startswith("@") and DRIVE_FIRMWARE != ident.get("version"):
            lines.append(f"This server came with badgeware {DRIVE_FIRMWARE}. Copy badgeware/ from the badge's drive again to match the badge.")
        return "\n".join([*lines, self._status(link)])

    @tool("Report what the badge is doing: where a paused app is stopped, and console output since the last call.")
    def status(self):
        return self._status(self.badge())

    @tool("Return the console output (print, tracebacks, logpoints) collected since the last call.")
    def console(self):
        return self.badge().take_console() or "(no output)"

    @tool("List a directory on the badge.", path=PATH, recursive={"type": "boolean", "default": False})
    def list_files(self, path="/", recursive=False):
        link = self.badge()
        lines = []

        def walk(directory, prefix):
            for entry in link.list(directory):
                if entry["type"] == "dir":
                    lines.append(f"{prefix}{entry['name']}/")
                    if recursive:
                        walk(f"{directory.rstrip('/')}/{entry['name']}", f"{prefix}{entry['name']}/")
                else:
                    lines.append(f"{prefix}{entry['name']}  {entry['size']}")

        walk(path, "")
        return "\n".join(lines) or "(empty)"

    @tool("Read a text file from the badge.", path=PATH)
    def read_file(self, path):
        data = self.badge().get(path)
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            return f"{path} is binary: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}"

    @tool("Write a text file to the badge, creating parent directories. Stops the app if it is using that path.", path=PATH, content={"type": "string"})
    def write_file(self, path, content):
        link = self.badge()
        self._with_write_access(link, lambda: link.put(path, content.encode()))
        self.sources.pop(path, None)
        return f"Wrote {path}"

    @tool(
        "Copy a local file or directory to the badge, skipping files whose SHA-256 already matches. Directories are copied recursively, without dotfiles or __pycache__. With delete, files and folders on the badge that aren't in the local directory are removed. With dry_run, report what would change without changing anything.",
        local_path={"type": "string", "description": "Local file or directory"},
        path=PATH,
        delete={"type": "boolean", "default": False, "description": "Remove badge files that aren't in the local directory"},
        dry_run={"type": "boolean", "default": False},
    )
    def upload(self, local_path, path, delete=False, dry_run=False):
        link = self.badge()
        local_path = os.path.expanduser(local_path)
        files = local_files(local_path, path)
        if delete and not os.path.isdir(local_path):
            raise BadgeError("delete only applies when uploading a directory.")
        if delete and not path.strip("/"):
            raise BadgeError("Refusing to delete across the whole badge. Upload to a folder such as /apps/<name>.")
        contents = {}
        for source, destination in files:
            with open(source, "rb") as f:
                data = f.read()
            if link.hash(destination) != hashlib.sha256(data).hexdigest():
                contents[destination] = data
        extra_files, extra_directories = surplus(*remote_tree(link, path), [destination for _, destination in files]) if delete else ([], [])

        def apply():
            for destination, data in contents.items():
                link.put(destination, data)
            for item in extra_directories:
                link.request("fs.remove", path=item, recursive=True)
            for item in extra_files:
                link.request("fs.remove", path=item)

        if not dry_run and (contents or extra_files or extra_directories):
            self._with_write_access(link, apply)
            self.sources.clear()
        verb, removed = ("Would copy", "Would delete") if dry_run else ("Copied", "Deleted")
        lines = [f"{verb} {len(contents)} of {len(files)} files ({len(files) - len(contents)} unchanged)", *contents]
        if extra_files or extra_directories:
            lines += [f"{removed} {len(extra_files) + len(extra_directories)}:", *(f"{item}/" for item in extra_directories), *extra_files]
        return "\n".join(lines)

    @tool(
        "Copy a file or directory from the badge to this computer, skipping files whose SHA-256 already matches. Directories are copied recursively, without dotfiles or __pycache__.",
        path=PATH,
        local_path={"type": "string", "description": "Local file or directory to copy into"},
    )
    def download(self, path, local_path):
        link = self.badge()
        local_path = os.path.expanduser(local_path)
        if link.request("fs.stat", path=path)["type"] == "dir":
            prefix = len(path.rstrip("/")) + 1
            pairs = [(item, os.path.join(local_path, *item[prefix:].split("/"))) for item in remote_tree(link, path)[0]]
        elif os.path.isdir(local_path):
            pairs = [(path, os.path.join(local_path, path.rsplit("/", 1)[-1]))]
        else:
            pairs = [(path, local_path)]
        copied = []
        for remote_path, target in pairs:
            if os.path.isfile(target):
                with open(target, "rb") as f:
                    if hashlib.sha256(f.read()).hexdigest() == link.hash(remote_path):
                        continue
            os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
            with open(target, "wb") as f:
                f.write(link.get(remote_path))
            copied.append(target)
        return "\n".join([f"Downloaded {len(copied)} of {len(pairs)} files ({len(pairs) - len(copied)} unchanged)", *copied])

    @tool("Remove a file or directory from the badge.", path=PATH, recursive={"type": "boolean", "default": False})
    def remove(self, path, recursive=False):
        link = self.badge()
        self._with_write_access(link, lambda: link.request("fs.remove", path=path, recursive=recursive))
        self.sources.clear()
        return f"Removed {path}"

    @tool(
        "Run an app on the badge: a .py file or an app directory. With debug it pauses at breakpoints, on uncaught exceptions (break_on_exception) and on entry (stop_on_entry). Waits up to `wait` seconds for it to pause or end, then reports where it is and its console output.",
        path=PATH,
        debug={"type": "boolean", "default": False},
        breakpoints={"type": "object", "description": "Replaces all breakpoints: badge file path to lines", "additionalProperties": BREAKPOINT_LINES},
        stop_on_entry={"type": "boolean", "default": False},
        break_on_exception={"type": "boolean", "default": True},
        wait=WAIT,
    )
    def run(self, path, debug=False, breakpoints=None, stop_on_entry=False, break_on_exception=True, wait=5):
        link = self.badge()
        link.request("fs.stat", path=path)
        if breakpoints is not None:
            self.breakpoints = {file: lines for file, lines in breakpoints.items() if lines}
        link.take_console()
        link.begin_run(path, debug)
        link.request("app.run", path=path, debug=debug)
        if debug:
            if not link.wait(lambda: link.ready, RESET_TIMEOUT):
                link.end_run()
                raise BadgeError("The debugger did not start.")
            link.send("init", breakpoints=self.breakpoints, stopOnEntry=stop_on_entry, breakOnException=break_on_exception)
        link.wait(lambda: link.stopped is not None or link.run_ended, wait)
        return self._status(link)

    @tool("Stop the running app and return the badge to its launcher.")
    def stop(self):
        link = self.badge()
        link.request("app.stop", timeout=RESET_TIMEOUT)
        link.end_run()
        link.request("fs.unlock")
        return self._status(link)

    @tool("Wait for a running app to pause or end.", wait=WAIT)
    def wait(self, wait=5):
        link = self.badge()
        link.wait(lambda: link.stopped is not None or link.run_ended, wait)
        return self._status(link)

    @tool("Pause an app running under the debugger.", wait=WAIT)
    def pause(self, wait=5):
        link = self.badge()
        if not link.debugging:
            raise BadgeError("No app is running under the debugger.")
        if link.stopped is not None:
            return self._status(link)
        stops = link.stops
        link.send("pause")
        link.wait(lambda: link.stops > stops or link.run_ended, wait)
        return self._status(link)

    @tool("Continue a paused app until the next breakpoint, exception or the end.", name="continue", wait=WAIT)
    def resume(self, wait=5):
        return self._resume("continue", wait)

    @tool("Step to the next line, entering calls.", wait=WAIT)
    def step_in(self, wait=5):
        return self._resume("stepIn", wait)

    @tool("Step to the next line in this function.", wait=WAIT)
    def step_over(self, wait=5):
        return self._resume("stepOver", wait)

    @tool("Run until this function returns.", wait=WAIT)
    def step_out(self, wait=5):
        return self._resume("stepOut", wait)

    @tool("Continue until a line is reached.", file=PATH, line={"type": "integer"}, wait=WAIT)
    def run_to(self, file, line, wait=5):
        return self._resume("runTo", wait, file=file, line=line)

    @tool("Set the breakpoints for one file, replacing its previous ones. An empty list clears them. Kept for later runs.", file=PATH, lines=BREAKPOINT_LINES)
    def set_breakpoints(self, file, lines):
        if lines:
            self.breakpoints[file] = lines
        else:
            self.breakpoints.pop(file, None)
        if self.link is not None and not self.link.closed and self.link.debugging:
            self.link.send("setBreakpoints", file=file, lines=lines)
        if not self.breakpoints:
            return "No breakpoints"
        return "\n".join(f"{file}: {', '.join(str(entry if isinstance(entry, int) else entry['line']) for entry in entries)}" for file, entries in self.breakpoints.items())

    @tool("Set whether the debugger pauses on uncaught exceptions.", enabled={"type": "boolean"})
    def set_exception_break(self, enabled):
        link = self.badge()
        if link.debugging:
            link.send("setExceptionBreak", enabled=enabled)
        return f"Break on uncaught exceptions: {'on' if enabled else 'off'}"

    @tool("List the local and global variables of a paused stack frame. Values with a ref can be expanded.", frame=FRAME)
    def variables(self, frame=0):
        reply = self._paused().request("scopes", frame=frame)
        lines = []
        if reply.get("locals") is not None:
            lines += ["Locals:"] + [f"  {format_variable(variable)}" for variable in reply["locals"]]
        lines += ["Globals:"] + [f"  {format_variable(variable)}" for variable in reply.get("globals", [])]
        return "\n".join(lines)

    @tool("Expand a variable's ref into its items, attributes or function details.", ref={"type": "integer"})
    def expand(self, ref):
        reply = self._paused().request("expand", ref=ref)
        return "\n".join(format_variable(variable) for variable in reply.get("children", [])) or "(nothing)"

    @tool("Evaluate a Python expression or statement in a paused frame, or in the running app.", expression={"type": "string"}, frame=FRAME)
    def evaluate(self, expression, frame=0):
        link = self.badge()
        if not link.debugging:
            raise BadgeError("No app is running under the debugger.")
        reply = link.request("eval", expr=expression, frame=frame)
        if "error" in reply:
            raise BadgeError(reply["error"])
        return format_variable(reply["result"])

    @tool("Capture the badge's screen as an image. Needs an app running under the debugger.")
    def screenshot(self):
        link = self.badge()
        if not link.debugging:
            raise BadgeError("The screen can only be read while an app runs under the debugger.")
        reply = link.request("screen")
        image = screen_png(reply["width"], reply["height"], reply.get("format"), reply["data"])
        return [
            {"type": "image", "data": base64.b64encode(image).decode(), "mimeType": "image/png"},
            {"type": "text", "text": f"{reply['width']}x{reply['height']} {reply.get('format', 'RGBA8888')}"},
        ]

    @tool(
        "Measure the MicroPython heap's churn over `seconds` while the badge runs: allocations and bytes per second, explicit frees, collections and the time they take. Needs firmware built with GC counters.",
        seconds={"type": "number", "default": 2},
    )
    def gc_stats(self, seconds=2):
        link = self.badge()
        if "gc" not in link.ident.get("features", []):
            raise BadgeError("This firmware was built without GC counters (MICROPY_GC_ALLOC_COUNTERS).")
        first = link.request("mem.gc")
        time.sleep(max(0, min(seconds, 60)))
        return gc_report(first, link.request("mem.gc"))

    @tool("Summarise the MicroPython heap: used and free memory, allocations and the largest free block.")
    def heap(self):
        link = self.badge()
        reply = link.request("mem.heap")
        block = reply["block"]
        lines = []
        for index, area in enumerate(reply["areas"]):
            table = link.read_memory(area["table"], area["table_bytes"])
            stats = heap_stats(table, block, min(area["table_bytes"] * 4, area["pool_bytes"] // block))
            lines.append(f"Area {index} at 0x{area['pool']:08x}: {stats['used'] // 1024} KB used, {stats['free'] // 1024} KB free, {stats['allocations']} allocations, largest free block {stats['largest_free'] // 1024} KB")
        return "\n".join(lines)


def counter_delta(after, before):
    return (after - before) & 0xFFFFFFFF


def gc_report(first, second):
    keys = ("allocs", "alloc_blocks", "alloc_failures", "frees", "free_blocks", "reallocs", "collections", "swept", "collect_us")
    if any(second[key] < first[key] for key in ("allocs", "collections")):
        raise BadgeError("The badge reset during the sample, so its counters started again. Sample again.")
    elapsed = counter_delta(second["ticks_us"], first["ticks_us"]) / 1e6
    delta = {key: counter_delta(second[key], first[key]) for key in keys}
    block_kb = second["block"] / 1024

    def rate(value):
        return value / elapsed if elapsed else 0

    return "\n".join([
        f"Over {elapsed:.2f} s:",
        f"  {delta['allocs']} allocations ({rate(delta['allocs']):.0f}/s), {delta['alloc_blocks'] * block_kb:.1f} KB ({rate(delta['alloc_blocks']) * block_kb:.1f} KB/s), {delta['alloc_failures']} failed",
        f"  {delta['frees']} explicit frees ({delta['free_blocks'] * block_kb:.1f} KB), {delta['reallocs']} reallocs",
        f"  {delta['collections']} collections taking {delta['collect_us'] / 1000:.1f} ms, {delta['swept']} objects reclaimed",
        "Since the last soft reset:",
        f"  {second['allocs']} allocations ({second['alloc_blocks'] * block_kb:.0f} KB), {second['collections']} collections taking {second['collect_us'] / 1000:.1f} ms, longest {second['collect_us_max'] / 1000:.1f} ms",
    ])


def content(result):
    if isinstance(result, str):
        return [{"type": "text", "text": result}]
    return result


def handle(session, method, params):
    if method == "initialize":
        requested = params.get("protocolVersion")
        return {
            "protocolVersion": requested if requested in MCP_VERSIONS else MCP_VERSIONS[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "badgeware-debug", "version": str(PROTOCOL)},
            "instructions": INSTRUCTIONS,
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [entry["schema"] for entry in TOOLS.values()]}
    if method == "tools/call":
        name = params.get("name")
        if name not in TOOLS:
            return {"content": content(f"Unknown tool {name}"), "isError": True}
        try:
            return {"content": content(session.call(name, params.get("arguments") or {}))}
        except (BadgeError, OSError, serial.SerialException, TypeError) as e:
            return {"content": content(str(e)), "isError": True}
        except Exception as e:  # noqa: BLE001
            traceback.print_exc(file=sys.stderr)
            return {"content": content(f"{type(e).__name__}: {e}"), "isError": True}
    raise MethodNotFound(method)


def serve(session, source, sink):
    while True:
        line = source.readline()
        if not line:
            return
        try:
            message = json.loads(line)
        except ValueError:
            continue
        if not isinstance(message, dict) or "id" not in message or "method" not in message:
            continue
        reply = {"jsonrpc": "2.0", "id": message["id"]}
        try:
            reply["result"] = handle(session, message["method"], message.get("params") or {})
        except MethodNotFound:
            reply["error"] = {"code": -32601, "message": f"Method not found: {message['method']}"}
        sink.write(json.dumps(reply) + "\n")
        sink.flush()


def main():
    parser = argparse.ArgumentParser(description="MCP server for debugging Badgeware badges over USB, on stdio")
    parser.add_argument("--port", help="debug serial port, found automatically by default")
    parser.add_argument("--repl", help="REPL serial port, found automatically by default")
    args = parser.parse_args()
    session = Session(lambda: connect(args.port, args.repl))
    try:
        serve(session, sys.stdin, sys.stdout)
    finally:
        if session.link is not None:
            session.link.close()


if __name__ == "__main__":
    main()
