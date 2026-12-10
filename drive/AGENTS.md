# Badgeware apps for the @NAME@

This project writes MicroPython apps for a Pimoroni @NAME@ running Badgeware @VERSION@.

## Setting up

Skip this section if `badgeware/mcpserver.py` already exists in the project.

1. Find the badge's drive, labelled `@VOLUME@`: `/Volumes/@VOLUME@` on macOS, `/media/$USER/@VOLUME@` or `/run/media/$USER/@VOLUME@` on Linux, a drive letter on Windows (`Get-Volume -FileSystemLabel @VOLUME@` in PowerShell).
2. Copy everything on the drive into the project root except `index.html` and `README.txt`, including `.mcp.json` and `.vscode/`. Work from the copy, not the drive: the drive's path differs by OS and disappears when the badge is unplugged. Don't overwrite the user's files. If `.mcp.json` or `.vscode/mcp.json` already exist, add the `badgeware` entry to them instead. On macOS or Linux:

   ```sh
   rsync -a --ignore-existing --exclude index.html --exclude README.txt /Volumes/@VOLUME@/ ./
   ```

3. The MCP server runs with [uv](https://docs.astral.sh/uv/). Check for it with `uv --version`. If it's missing, ask the user before installing it. Without uv, `pip install -r badgeware/requirements.txt` and use `python3 badgeware/mcpserver.py` wherever this file says `uv run badgeware/mcpserver.py`.
4. Register the MCP server, a stdio server named `badgeware`:

   | Agent | How |
   |---|---|
   | Claude Code | `.mcp.json` is already in place; approve it when Claude Code asks. Or `claude mcp add badgeware -- uv run badgeware/mcpserver.py` |
   | VS Code, GitHub Copilot | `.vscode/mcp.json` is already in place |
   | Cursor | Copy `.mcp.json` to `.cursor/mcp.json` |
   | Codex | `codex mcp add badgeware -- uv run "$PWD/badgeware/mcpserver.py"` |
   | Others | Command `uv`, arguments `run <absolute path>/badgeware/mcpserver.py` |

   Most agents load a new MCP server on their next start, so tell the user if they need to restart.
5. Call the `info` tool. It names the badge and its firmware. If it finds no badge, check the badge is plugged in with a data cable and that the Badgeware Playground or VS Code extension isn't connected to it: only one program can use the badge's debug port at a time.

`pyrightconfig.json` points Pyright and Pylance at the Badgeware stubs in `badgeware/stubs`.

## Working on apps

- Read `badgeware/docs/primer.md` before writing an app. `badgeware/docs/api.md` lists the whole API, and the stubs in `badgeware/stubs` carry the same descriptions.
- An app is a folder: `apps/<name>/__init__.py` here, `/apps/<name>/__init__.py` on the badge. The launcher titles it from the folder name (`snake_case` becomes "Snake Case") and shows `icon.png`, a 24x24 PNG, if there is one.
- The loop: edit locally, `upload` the local `apps/<name>` to `/apps/<name>`, then `run` `/apps/<name>`. Run with `debug` to stop at breakpoints and uncaught exceptions, inspect variables and take a `screenshot`. Tool results include the app's console output, so read tracebacks there.
- This is MicroPython, not CPython. There are no pip packages, the standard library is small (`time.ticks_ms()`, not `time.perf_counter()`), and memory is limited, so avoid allocating in code that runs every frame.
- Only write inside the app you're working on unless the user asks otherwise. `remove` is permanent.
- `stop` ends the app and returns the badge to its launcher.
- If `info` reports that the server is older than the badge's firmware, copy `badgeware/` from the drive again.
