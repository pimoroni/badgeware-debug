# badgeware-debug

Device-side runtime and tooling for debugging Pimoroni Badgeware badges (Tufty 2350, Badger 2350, Blinky 2350) from the [Badgeware IDE](https://github.com/pimoroni/badgeware-ide).

## Layout

| Path | Contents |
|---|---|
| `device/cdcaux/` | `cdcaux` C module: the second USB CDC interface, file and app roles, guarded block device |
| `device/drive/` | `drive` C module: the read-only USB drive with onboarding files, a starter project and the MCP server |
| `device/python/` | Shared Python runtime frozen into each board: `ide` facade, file and ROM helpers, IDE sessions, debugger, `_boot.py` |
| `drive/` | What goes on the drive, generated stubs and API docs for each board |
| `tools/bundle.py` | Builds a firmware debug bundle from a board's firmware repo |
| `tools/fsclient.py` | Command line client and hardware test suite for the aux channel's `fs` and `app` roles |
| `tools/drive.py`, `tools/stubs.py` | Stage the drive's files from its manifest; generate stubs and API docs from the IDE's completions |
| `tools/mcpserver.py` | MCP server on stdio for AI agents: file sync, run and stop, breakpoints, stepping, variables, screenshots, heap and GC counters |
| `docs/` | [Protocol and design rationale](docs/protocol.md), [device runtime and board hooks](docs/runtime.md), [bundle format](docs/bundle.md), [onboarding drive](docs/drive.md) |
| `tests/` | Off-hardware tests |
| `ci/` | Lint configuration and CI helpers |

A VS Code extension may live here later.

## Using it from a board

Boards consume this repository by path, like picovector:

```sh
cmake ... -DBADGEWARE_DEBUG_DIR=/path/to/badgeware-debug
```

See [board integration](docs/runtime.md#board-integration). Board CI clones a pinned version; set `BADGEWARE_DEBUG_DIR` before sourcing `ci/micropython.sh` to build against a local checkout.

The MicroPython side (the aux CDC interface, and settrace local names for source and frozen code) is in the pimoroni/micropython fork, branch `feature/v4.0.0`.

## Tools

```sh
tools/bundle.py tufty ../tufty2350 --output build/tufty-bundle
pip install -r tools/requirements.txt
python3 tools/fsclient.py info
python3 tools/fsclient.py test
```

`fsclient.py test` writes to `/.fstest` on a connected badge and removes it afterwards.

### MCP server

`tools/mcpserver.py` lets an MCP client such as Claude Code drive a badge over the debug port, with the same protocol as the IDE. It finds the badge's debug and REPL ports itself, or takes `--port` and `--repl`. Close the IDE first, since both want the debug port.

```sh
claude mcp add badgeware -- uv run /path/to/badgeware-debug/tools/mcpserver.py
```

`uv run` installs its one dependency, pyserial, from the script's header. Without uv, `pip install -r tools/requirements.txt` and run it with `python3`.

Tools take badge paths. `upload` copies local files across, skipping identical ones, and with `delete` mirrors a folder; `download` copies them back. `run` starts an app (with `debug` it pauses at breakpoints and uncaught exceptions), and tool results include the app's console output.

## Tests

```sh
source ci/python.sh
qa_device_check && qa_tools_check && qa_tests_check
qa_tests_run
```
