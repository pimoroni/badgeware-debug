# Badgeware primer

How a Badgeware app works on the @NAME@, firmware @VERSION@. `api.md` lists everything named here.

## An app

An app is a folder in `/apps` on the badge with an `__init__.py`, and optionally a 24x24 `icon.png` and an `assets` folder. The launcher titles it from the folder name: `/apps/space_race` appears as "Space Race".

```python
x = screen.width / 2


def update():
    global x
    if badge.held(BUTTON_A):
        x -= 1
    if badge.held(BUTTON_C):
        x += 1

    screen.pen = color.rgb(20, 20, 40)
    screen.clear()
    screen.pen = color.rgb(255, 200, 0)
    screen.shape(shape.circle(x, screen.height / 2, 10))


run(update)
```

- The Badgeware API is built in: `screen`, `badge`, `color`, `shape`, `image`, `font`, `vec2`, `rect`, `run`, the `BUTTON_` constants and the rest need no import.
- `run(update)` calls `update()` every frame until it returns something other than `None`. Code above it runs once, at launch.
- The app's folder is the working directory, so `image.load("assets/ship.png")` finds the app's own files.
- HOME returns to the launcher. Define `on_exit()` to save anything first.

## Drawing

`screen` is an `image` the size of the display (`screen.width`, `screen.height`). Set `screen.pen` to a colour, then draw:

- `screen.clear()` fills the screen.
- `screen.shape(shape.circle(x, y, r))` draws vector shapes: `rectangle`, `rounded_rectangle`, `circle`, `ellipse`, `line`, `arc`, `pie`, `star` and more, anti-aliased with `screen.antialias = X4`.
- `screen.text("Hello", x, y)` draws text in `screen.font`. ROM fonts are attributes of `font`, such as `font.sins`, and `screen.measure_text(text)` returns its size.
- `screen.blit(image.load("assets/ship.png"), vec2(x, y))` draws an image. Load images once, outside `update()`.

## Input and time

- `badge.pressed(BUTTON_A)` is true on the frame a button goes down; `badge.held(BUTTON_A)` while it stays down. The buttons are `BUTTON_A`, `BUTTON_B`, `BUTTON_C`, `BUTTON_UP`, `BUTTON_DOWN` and `BUTTON_HOME`.
- `badge.ticks` is milliseconds since startup. Animate from it rather than counting frames.

## Saving state

```python
settings = {"level": 1}
State.load("space_race", settings)
settings["level"] += 1
State.save("space_race", settings)
```

`State.load` fills in the dict from `/state/space_race.json` if it exists.

## Badge differences

| | Tufty 2350 | Badger 2350 | Blinky 2350 |
|---|---|---|---|
| Display | 160x120 colour LCD, 320x240 with `badge.mode(HIRES)` | 264x176 e-ink | 39x26 LED matrix |
| Refresh | Every frame | Only on `badge.update()` | Every frame |
| Modes | `HIRES`, `VSYNC` | `FAST_UPDATE`, `MEDIUM_UPDATE`, `FULL_UPDATE`, `DITHER`, `NON_BLOCKING` | `SS_X2`, `SS_X4` supersampling |

On Badger, draw, call `badge.update()` to refresh the panel, then `wait_for_button_or_alarm()` so the badge can sleep between presses. Refreshing e-ink is slow, so draw only when something changes. Blinky's 39x26 pixels suit pixel fonts, simple shapes and `text.scroll()`.

## MicroPython

Apps run on MicroPython, not CPython:

- No pip packages. `import fetch` (HTTP with WiFi handled for you), `wifi`, `easing` and the MicroPython modules (`time`, `math`, `random`, `os`, `json`, `machine`) are available.
- Use `time.ticks_ms()` and `time.ticks_diff()` for timing.
- Memory is limited. Create images, fonts and lists once, not in `update()`.
- An uncaught exception shows a traceback on the screen and on the console.

## Running and debugging

The Playground at https://try.badgewa.re edits, runs and debugs apps in a browser. With the MCP server in `badgeware/mcpserver.py`, an agent can `upload` an app, `run` it with `debug` to pause at breakpoints and uncaught exceptions, read variables, `evaluate` expressions and take a `screenshot`.
