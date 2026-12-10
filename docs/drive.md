# Onboarding drive

Each badge shows a small read-only USB drive, labelled after the board (`TUFTY`, `BADGER`, `BLINKY`). It holds an onboarding page with links to the Playground, docs and shop, and a starter project for people and coding agents: `AGENTS.md`, the MCP server, type stubs and API docs for that badge, and an example app.

The drive is a FAT image built with ffsmake and linked into the firmware, so it always matches the firmware it ships with, and the linker's check on the firmware region covers it. Nothing moves: ROMFS and the filesystem keep their addresses.

## Layout

| Path | Contents |
|---|---|
| `device/drive/drive.c` | USB MSC callbacks serving the image read-only |
| `device/drive/micropython.cmake` | The `usermod_drive` module and `badgeware_drive()`, which builds the image |
| `drive/manifest.txt` | What goes on the drive |
| `drive/` | The drive's own files: `index.html`, `README.txt`, `AGENTS.md`, `docs/primer.md`, `config/`, `examples/<board>/` |
| `drive/boards/<board>/` | Generated `api.md` and `stubs/` |
| `tools/drive.py` | Stages the files a manifest lists |
| `tools/stubs.py` | Generates `drive/boards` from the Badgeware IDE's completions |

## Manifest

One file per line, the path on the drive then its source:

```
index.html                      index.html
badgeware/mcpserver.py          ../tools/mcpserver.py
badgeware/stubs/                boards/$(BOARD)/stubs/
```

- Sources are relative to the manifest. `$(BOARD)` becomes the board id (`tufty`, `badger`, `blinky`).
- A path ending in `/` copies a directory, without `__pycache__` or `.DS_Store`.
- Blank lines and lines starting with `#` are skipped.
- In `.html`, `.md`, `.txt`, `.json` and `.py` files, `@NAME@`, `@BOARD@`, `@MODEL@`, `@VOLUME@`, `@SHOP@` and `@VERSION@` are filled in. `@VERSION@` is the firmware version, which `mcpserver.py` compares with the badge's to tell an agent when its copy is stale.

A board can add files with its own manifests: `badgeware_drive(BOARD tufty VERSION ... MANIFESTS board/drive.txt)`.

## Onboarding page

`drive/index.html` uses badgewa.re's and the Playground's styles: their palette, brand nav and wordmark, Lexend at weight 300, the content-page glow and the feature-panel gradient. It works offline: Lexend is inlined as a data URI, a Latin subset of the variable font from google/fonts (SIL OFL 1.1, whose notice is kept in the font's name table):

```sh
pyftsubset "Lexend[wght].ttf" --unicodes="U+0020-007E,U+00A0-00FF,U+2018-201D,U+2022,U+2026,U+2192" \
    --layout-features='*' --flavor=woff2 --name-IDs='*' --name-languages='*' --output-file=lexend-latin.woff2
```

## Building

`badgeware_drive()` runs `tools/drive.py` and ffsmake, and `drive.c` includes the image with `.incbin`. A depfile rebuilds the image when any listed file changes. ffsmake is found in `${PIMORONI_TOOLS_DIR}/ffsmake/build`, where board CI builds it, or set `FFSMAKE`.

```sh
tools/drive.py tufty drive/manifest.txt --version v4.0.0 --output build/drive
ffsmake --label=TUFTY --sector-count=256 --force --directory build/drive --output build/drive.img
```

The volume is 256 sectors of 4 KB (1 MB) but ffsmake truncates the image to the sectors in use, about 240 KB, and the badge reads zeros past its end.

## Board integration

- MicroPython: the fork's `MICROPY_HW_USB_MSC_EXTERNAL` leaves `ports/rp2/msc_disk.c` out so `drive.c` provides the MSC callbacks, and `MICROPY_HW_USB_BCD_DEVICE` sets the device release.
- `mpconfigboard.h`: `MICROPY_HW_USB_MSC` and `MICROPY_HW_USB_MSC_EXTERNAL` set to 1, the interface and inquiry strings, and `MICROPY_HW_USB_BCD_DEVICE` (0x0400), bumped because the interfaces changed and Windows caches descriptors by release.
- `usermodules.cmake`: `include(${BADGEWARE_DEBUG_DIR}/device/drive/micropython.cmake)` then `badgeware_drive(BOARD <board> VERSION "${BADGEWARE_VERSION}")`.

## Behaviour

- The drive reports itself write-protected and rejects writes.
- Ejecting it marks it not ready until the host disconnects; nothing reboots.
- Soft resets keep USB enumerated, so the drive stays mounted. A hard reset, entering the bootloader or unplugging makes macOS warn that the disk wasn't ejected.
- It costs the image in flash, the 4 KB MSC buffer in SRAM, and one USB interface with two endpoints.

## Stubs

```sh
tools/stubs.py ../badgeware-ide
```

Needs Node, to evaluate `simulator/completions.js`. It writes, for each board, `drive/boards/<board>/stubs/__builtins__.pyi` (everything Badgeware puts in builtins), a `.pyi` for each Badgeware module (`fetch`, `wifi`, `easing`, `pimoroni`), and `api.md`. Python's builtins and MicroPython's modules are left to other stubs. Types are `Any` and every call accepts extra arguments, because the IDE documents forms such as "vec2 or x, y" in prose, so the stubs catch unknown names without flagging valid calls. Regenerate and commit when the IDE's completions change.
