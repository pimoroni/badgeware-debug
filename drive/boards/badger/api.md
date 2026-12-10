# Badgeware API: Badger 2350

Generated from the Badgeware IDE's completions (badgeware-ide 7c0014a). Everything under Built in is available in every app without an import.

## Built in

- `LORES` (0b00): Default mode flag. The e-ink panel is always 264x176.
- `FAST_UPDATE` (3 << 4): Fast e-ink update speed (Badger).
- `FULL_UPDATE` (0 << 4): Full/slow e-ink update (Badger).
- `MEDIUM_UPDATE` (2 << 4): Medium e-ink update speed (Badger).
- `DITHER` (1 << 8): Enable dithering.
- `NON_BLOCKING` (1 << 9): Mode flag: badge.update() returns while the e-ink panel refreshes. Check display.busy() before the next update.
- `BUTTON_A` (0b010000): Button A (left side button).
- `BUTTON_B` (0b001000): Button B (select / middle).
- `BUTTON_C` (0b000100): Button C (right side button).
- `BUTTON_UP` (0b000010): D-pad Up.
- `BUTTON_DOWN` (0b000001): D-pad Down.
- `BUTTON_HOME` (0b100000): Home / Boot button.
- `OFF` (image.OFF): Anti-aliasing disabled.
- `X2` (image.X2): Anti-aliasing: 2x supersample.
- `X4` (image.X4): Anti-aliasing: 4x supersample.
- `LEFT` (image.LEFT): Text align: Left
- `CENTER` (image.CENTER): Text align: Center
- `RIGHT` (image.RIGHT): Text align: Right
- `TOP` (image.TOP): Text vertical align: Top
- `MIDDLE` (image.MIDDLE): Text vertical align: Middle
- `BOTTOM` (image.BOTTOM): Text vertical align: Bottom
- `CLIP` (image.CLIP): Text clip: Clip overflowed text
- `ELLIPSES` (image.ELLIPSES): Text clip: Show an ellipsis continuation
- `clamp(v, vmin, vmax)`: Clamp v between vmin and vmax. Returns a number.
- `rnd(v1)`: Random integer 0..v1 (inclusive), or rnd(v1, v2) for v1..v2.
- `frnd(v1)`: Random float 0.0..v1, or frnd(v1, v2) for v1..v2.
- `launch(path)`: Launch an app module at the given path. Calls on_exit() if defined.
- `reset()`: Soft-reset the badge (machine.reset()).
- `fatal_error("title", error)`: Show a fatal error overlay (switches to HIRES). Args: title (str), error (str or Exception).
- `file_exists(path)`: Returns True if the path exists.
- `is_dir(path)`: Returns True if the path is a directory.
- `free()`: Print free heap memory in KB (with delta). Calls gc.collect() first.
- `add_glyph("name", fn)`: Register an inline glyph renderer for text() markup ([name] / [name:a,b]). fn(image, params, measure). Pass fn=None to remove.
- `add_sprite("name", img)`: Register a named sprite for the [sprite:name] text() markup renderer.
- `wait_for_button_or_alarm(timeout=30_000)`: Block until a button is pressed or the RTC alarm fires. Sleeps the badge after timeout ms on battery. Pass timeout=None to wait forever.

### screen (image)

The active display canvas, 264x176. Draw, then call badge.update() to refresh the e-ink panel. Set screen.pen and call screen.clear(), screen.text(), screen.shape().

- `width`: Display width in pixels (264). Read-only.
- `height`: Display height in pixels (176). Read-only.
- `pen`: Current fill brush/color. Assign a color or a brush: screen.pen = color.rgb(255, 0, 0).
- `font`: Current font (vector_font or pixel_font). Assign from font.load() or a ROM font (font.sins).
- `clip`: Clip rect (rect). Assign to restrict drawing. Applies to shapes only; blit() clips to the target bounds.
- `alpha`: Global layer alpha 0-255. Applies to shapes and blits (but not to gradient brushes).
- `antialias`: Anti-aliasing mode: image.OFF, image.X2, or image.X4. Set after badge.mode().
- `fill_rule`: Winding fill rule: image.EVEN_ODD (default) or image.NON_ZERO.
- `cursor`: Text caret (vec2). text() leaves it at the start of the next line; set it to position the next text().
- `raw`: Framebuffer as a bytearray view (by reference). R, G, B, A per pixel, premultiplied.
- `stride`: Bytes from one row of raw to the next. Index raw as y * stride + x * 4.
- `has_palette`: True if this image is palettised. Read-only.
- `palette_size`: Entries in the colour table, 0 if not palettised. Read-only.
- `palette`: The colour table as a mutable sequence, or None when not palettised.
- `window(area)`: Sub-image view of this canvas (shares pixels). Args: a rect, or x, y, w, h.
- `spritesheet(cols, rows)`: A cols x rows grid over this image, as a spritesheet. Optional 3rd arg: per-frame timings (single ms or a sequence).
- `sprite(x, y)`: The spritesheet cell at grid (x, y) as a sub-image view.
- `load_into(path_or_bytes)`: Load a PNG/JPEG into this buffer in place (no allocation).
- `clear()`: Fill the whole image with the current pen.
- `rectangle(rect)`: Filled rectangle. Args: a rect, or x, y, w, h. Raster (fast, no AA).
- `hspan(x, y, w)`: Horizontal 1px-tall run in the current pen (fast path).
- `vspan(x, y, h)`: Vertical 1px-wide run in the current pen (fast path).
- `line(a, b)`: Line between two points (vec2). Raster (fast, no AA).
- `circle(c, r)`: Filled circle at centre c (vec2) with radius r. Raster (fast, no AA).
- `triangle(a, b, c)`: Filled triangle from three points (vec2). Raster (fast, no AA).
- `get(p)`: Read the pixel colour at p (vec2). Returns a color.
- `put(p)`: Set the pixel at p (vec2) to the current pen.
- `shape(s)`: Draw a shape (or a list of shapes) with the current pen. Vector (anti-aliased).
- `shapes(entries)`: Batched shape draw. Each entry is a shape or (shape, brush/color).
- `text(text, at=None, font_size=0, align=None, overflow=None, line_height=1, word_spacing=1, transform=None)`: Draw text with the current font; returns the drawn bounding rect.
at: a vec2/(x, y) for one run, a rect for word-wrapped layout, or omit to continue at the cursor.
Kwargs: font_size, align=(h, v), overflow, line_height, word_spacing, transform (a mat3 applied to the glyphs after layout).
- `measure_text(text, at=None, font_size=0, line_height=1, word_spacing=1)`: Measure text in the current font. Returns (width, height). Pass a rect as at to measure word-wrapped.
- `blit(src, point) / blit(src, dst_rect, filter=NEAREST) / blit(src, src_rect, dst_rect, filter=NEAREST)`: Blit another image. Forms: blit(src, point), blit(src, dst_rect[, filter]), blit(src, src_rect, dst_rect[, filter]).
Honours the source image alpha; clips to the target bounds (ignores image.clip).
- `blit_hspan(src, p, len, uv0, uv1)`: Blit a horizontal texture span (advanced; used by raycasters). Optional filter.
- `blit_vspan(src, p, len, uv0, uv1)`: Blit a vertical texture span (advanced; used by raycasters). Optional filter.
- `batch(commands)`: Run a list of (method, *args) draw commands in one C loop.
- `add_glyph("name", fn)`: Register an inline glyph renderer for text() markup. Also available as a global.
- `blur(radius)`: Box-blur the whole image in place. Args: radius, strength=1.0.
- `bloom()`: Soft halo around bright pixels. Args: threshold=180, intensity=150, radius=4.0, strength=1.0.
- `edgeglow()`: Glowing coloured Sobel edges on black with a bloom glow. Args: strength=220.
- `wave()`: Animated sine warp. Args: horizontal=4, vertical=4, strength=1.0, bilinear=False.
- `zoom()`: Radial zoom blur from the centre. Args: strength=200.
- `dither()`: Ordered-dither the whole image in place.
- `onebit()`: Convert to 1-bit black/white in place.
- `monochrome()`: Convert to monochrome in place.
- `invert()`: Photonegative the whole image in place.
- `threshold(level, lo, hi)`: Two-level luminance threshold to colours lo/hi.
- `saturation(amount)`: Adjust saturation (amount>0 boosts, -256 = greyscale).
- `contrast(amount)`: Adjust contrast around mid-grey (amount>0 more).
- `duotone(shadow, highlight)`: Map luminance onto a shadow->highlight colour ramp.
- `crt(spacing, darkness)`: CRT tube scanlines: darken every spacing-th row by darkness. Optional strength=1.0.
- `grid(spacing, darkness)`: Gentle pixel grid: darken every spacing-th row and column. Optional strength=1.0.
- `vignette(strength)`: Darken by distance from the image centre.
- `gameboy()`: Map the whole image to the 4 Game Boy greens.
- `noise(amount)`: Per-pixel film grain (+/- amount). Args: interval=0 (ms, 0=static), strength=1.0.
- `glitch(amount)`: VHS channel-shift glitch bands. Optional strength=1.0.
- `oilpaint(radius)`: Oil paint: dominant colour in a radius, eased back by strength=255.
- `cga()`: CGA 4-colour palette.
- `palette_dither(palette)`: Map to a restricted palette (list of colours). Args: strength=64 (0 solid, 255 heavy).
- `phosphor(tint)`: CRT phosphor glow toward tint.
- `synthwave()`: Synthwave: neon cyan/magenta/white palette dither with a bloom glow.
- `c64()`: Commodore 64 16-colour palette.
- `nightvision()`: Green amplify + grain + edge darkening.
- `chromatic(offset)`: Chromatic aberration RGB split. Optional strength=1.0.

### badge (Badge)

Badge hardware interface: buttons, battery, display mode, LEDs.

- `mode(FAST_UPDATE)`: Get or set the display mode. Combine flags with |:
  FAST_UPDATE, MEDIUM_UPDATE, FULL_UPDATE (e-ink refresh speed)
  DITHER, NON_BLOCKING
- `clear()`: Fill screen with badge.default_clear, reset pen to badge.default_pen.
- `poll()`: Update button state. Called automatically each frame by _update().
- `update()`: Refresh the e-ink panel from screen, then clear and poll buttons. run() does not refresh the panel on Badger, so call this when the picture changes.
- `pressed()`: Buttons pressed this frame. Returns a set; pass a button constant to get True/False.
- `held()`: Buttons currently held. Returns a set; pass a button constant to get True/False.
- `released()`: Buttons released this frame. Returns a set; pass a button constant to get True/False.
- `changed()`: Buttons whose state changed this frame. Returns a set; pass a button constant to get True/False.
- `ticks`: Milliseconds since startup (int).
- `ticks_delta`: Milliseconds elapsed since last badge.poll() call (int).
- `model`: Badge model name: "tufty", "badger", or "blinky".
- `uid`: Unique hardware ID (hex string).
- `resolution`: (width, height) tuple for the current display mode.
- `default_pen`: Default pen color restored by badge.clear().
- `default_clear`: Background fill color used by badge.clear().
- `battery_voltage()`: Battery voltage in volts (float).
- `battery_level()`: Estimated battery percentage 0-100 (int).
- `usb_connected()`: True if a USB cable is connected (bool).
- `is_charging()`: True if the battery is currently charging (bool). Requires USB to be connected.
- `disk_free()`: Disk usage for a mount point. Returns (total, used, free) in bytes. Args: mountpoint="/".
- `caselights(value)`: Get/set case LED brightness. Pass one value (all LEDs) or four values. Range 0.0-1.0.
- `sleep(duration)`: Enter dormant mode. Args: duration in seconds (optional). Wakes on button or RTC alarm.
- `wake_reason()`: Reason the badge woke from sleep (powman constant).
- `woken_by_button()`: True if the badge was woken by a button press (bool).
- `pressed_to_wake(button)`: True if a specific button triggered the wake. Args: button constant.
- `woken_by_reset()`: True if woken by hardware reset (bool).

### display (SSD1680)

E-ink display driver. display.update(), display.speed(n), display.blocking(bool), display.busy(). badge.mode() sets the speed and blocking from FAST_UPDATE / MEDIUM_UPDATE / FULL_UPDATE and NON_BLOCKING.

- `update()`: Flip the display buffer to the panel (blocks on vsync when enabled).
- `speed(value)`: Set the e-ink update speed (Badger).
- `blocking(enable)`: When true, update() waits for the e-ink refresh to finish. badge.mode() sets this from NON_BLOCKING.
- `busy()`: True while the e-ink panel is still refreshing (bool).
- `WIDTH`: Panel width in pixels.
- `HEIGHT`: Panel height in pixels.

### shape

Shape factory (picovector): shape.rectangle(), shape.circle(), shape.custom(), ...

- `rectangle(rect)`: Rectangle. Args: a rect, or x, y, w, h.
- `rounded_rectangle(rect, r1, r2=r1, r3=r1, r4=r1)`: Rounded rectangle. Args: a rect (or x, y, w, h), then corner radii r1..r4 (TL, TR, BR, BL); r2..r4 default to r1.
- `circle(c, r)`: Circle (32-gon). Args: centre (vec2 or x, y), radius.
- `ellipse(c, rx, ry)`: Ellipse. Args: centre (vec2 or x, y), x-radius, y-radius.
- `line(p1, p2, w)`: Stroked line shape of width w between two points (vec2).
- `arc(c, inner, outer, from_a, to_a)`: Annular sector / arc. Args: centre, inner radius, outer radius, from/to angle (degrees). Zero angle is the top, running clockwise.
- `pie(c, r, from_a, to_a)`: Pie / sector slice. Args: centre, radius, from/to angle (degrees). Zero angle is the top, running clockwise.
- `star(c, points, outer, inner)`: Star polygon. Args: centre, point count (int), outer radius, inner radius.
- `squircle(c, size, n=4)`: Squircle (super-ellipse). Args: centre, size. Optional: n (exponent, default 4).
- `regular_polygon(c, r, sides)`: Regular polygon. Args: centre, radius, sides (int). Sides clamp to 30-120.
- `custom(contour)`: Custom shape from one or more contours (one positional arg per contour; extra contours are holes). Each is a list of vec2, or an array("f") of flat x, y pairs.
- `combine(shapes)`: One compound shape from several, each source transform baked into its copy. Draw with fill_rule = image.NON_ZERO to fill the union (EVEN_ODD leaves overlaps hollow). Rasterises in one pass, capped at 1024 points.
- `stroke(width)`: Replace this shape with its stroked outline. Returns self.
Args: width (float), flags (OR of ALIGN_*/PATH_*/JOIN_*/CAP_*), miter_limit=4.0.
- `bounds()`: Device-space bounding rect (local bbox run through the current transform).
- `transform`: The shape 3x3 transform (mat3), applied when drawn / measured.
s.transform = mat3().translate(x, y).scale(sx, sy).rotate(deg). A gradient/image brush follows this transform.
- `ALIGN_OUTER`: Stroke alignment: outside the path.
- `ALIGN_INNER`: Stroke alignment: inside the path.
- `ALIGN_CENTER`: Stroke alignment: centered on the path.
- `PATH_CLOSED`: Path is closed (endpoint connected to start).
- `PATH_OPEN`: Path is open (endpoint not connected).
- `JOIN_MITER`: Stroke join: miter (sharp corner).
- `JOIN_ROUND`: Stroke join: rounded corner.
- `JOIN_BEVEL`: Stroke join: bevelled (flat cut).
- `CAP_BUTT`: Stroke cap: flat, ends at the endpoint.
- `CAP_ROUND`: Stroke cap: rounded semicircle.
- `CAP_SQUARE`: Stroke cap: square, extends past the endpoint.

### color

Color factory: color.rgb(), color.hsv(), color.oklch(); palette (color.red ...); color.ramp(), color.max_chroma().

- `rgb(r, g, b, a=255)`: Create a color from RGB values (0-255 each). Optional 4th arg: alpha (0-255).
- `hsv(h, s, v, a=255)`: Create a color from HSV components (0-255 each; hue wraps, s/v clamp). Optional alpha.
- `oklch(l, c, h, a=255)`: Create a color from OKLCH components (0-255 each, not CSS units: l = 0-1 lightness, c = 0-0.35 chroma, h = 256 counts per turn). Optional alpha.
- `ramp(stops, count)`: Sample a gradient into a list of count colours (1-1024). stops: sequence of (position 0-1, color), up to 16 - same form as brush.gradient.
- `max_chroma(l, h)`: The most chroma an OKLCH colour can carry at that lightness and hue (0-255).
- `COMPLEMENT`: Harmony: 2 colours, opposite each other.
- `SPLIT`: Harmony: 3 colours, either side of the opposite.
- `TRIAD`: Harmony: 3 colours, evenly spaced thirds.
- `TETRAD`: Harmony: 4 colours, two complementary pairs.
- `SQUARE`: Harmony: 4 colours, evenly spaced quarters.
- `ANALOGOUS`: Harmony: 3 colours, neighbours either side.
- `white`: White.
- `black`: Black.
- `red`: Red.
- `green`: Green.
- `blue`: Blue.
- `grey`: Grey.
- `light_grey`: Light grey.
- `dark_grey`: Dark grey.
- `orange`: Orange.
- `yellow`: Yellow.
- `cyan`: Cyan.
- `lime`: Lime green.
- `navy`: Navy blue.
- `grape`: Grape / purple.
- `brown`: Brown.
- `taupe`: Taupe.
- `smoke`: Smoke (pale grey-blue).
- `latte`: Latte (warm beige).
- `transparent`: Fully transparent (alpha 0).

### brush

Advanced fill brush factory. Assign to screen.pen before drawing.
brush.gradient(), brush.image(), brush.pattern(), brush.erase(), and effect brushes (blur, pixelate, duotone, glitch, ...).

- `gradient(type, x1, y1, x2, y2, stops, transform=None)`: Gradient brush. Args: type (brush.LINEAR / RADIAL / CONICAL), x1, y1, x2, y2, stops (list of (position 0-1, color), up to 16). Optional: transform (mat3).
LINEAR: p1/p2 are the axis ends. RADIAL: p1 is centre, |p2-p1| the radius. CONICAL: p1 is centre, p1->p2 where the ramp starts (stops are fractions of a turn, clockwise).
- `geometry(x1, y1, x2, y2)`: Move a gradient brush without rebuilding it (cheap; stops unchanged). Optional: transform (mat3). Raises TypeError on any other brush.
- `image(img)`: Image brush. Args: img (image). Optional: transform (mat3) for positioning.
- `pattern(c1, c2, index)`: Checkerboard pattern brush. Args: c1, c2 (colors), index (0-37) or an 8-element row-bitmask tuple.
- `erase()`: Erase/window brush. No args punches fully-transparent holes (dst-out) with AA edges; pass a color for a translucent window. Use to clear a fresh image().
- `pixelate(size)`: Mosaic the shape area; block size in pixels.
- `blur(radius)`: Box-blur the shape area from the target. Args: radius (int).
- `lighten(amount)`: Add amount (0-255) to each channel of the backdrop.
- `darken(amount)`: Subtract amount (0-255) from each channel of the backdrop.
- `monochrome()`: Greyscale the shape area (green-biased luminance).
- `dither()`: Ordered-dither the shape area to a 4-level palette (screen-aligned).
- `palette_dither(palette)`: Ordered-dither the shape area to a restricted palette (list of colours). Args: strength=64.
- `invert()`: Photonegative the shape area.
- `threshold(level, lo, hi)`: Two-level luminance threshold: <= level -> colour lo, else hi.
- `saturation(amount)`: Saturation: amount>0 boosts, <0 desaturates (-256 = greyscale).
- `contrast(amount)`: Contrast around mid-grey: amount>0 more, <0 less.
- `duotone(shadow, highlight)`: Map luminance onto a shadow->highlight two-colour ramp (e.g. sepia).
- `crt(spacing, darkness)`: CRT tube scanlines: darken every spacing-th row by darkness (0-255).
- `grid(spacing, darkness)`: Gentle pixel grid: darken every spacing-th row and column by darkness (0-255).
- `vignette(strength)`: Darken by distance from the centre (strength 0-255).
- `noise(amount)`: Per-pixel film grain, +/- amount. Optional interval (ms, 0=static).
- `glitch(amount)`: VHS channel-shift glitch bands; amount sets how many bands.
- `oilpaint(radius)`: Oil paint: dominant colour in a radius, eased back by strength=255.
- `phosphor(tint)`: CRT phosphor glow toward tint (e.g. green or amber).
- `nightvision()`: Night vision: green amplify + grain + edge darkening.
- `chromatic(offset)`: Chromatic aberration: shift R left / B right by offset px.
- `LINEAR`: Gradient type: linear (along the p1->p2 axis).
- `RADIAL`: Gradient type: radial (outward from p1).
- `CONICAL`: Gradient type: conical (sweeping around p1, from the p1->p2 direction).

### text

Text layout utilities: text.scroll().

- `scroll(text)`: Create a scrolling-text update() function.
Args: text (str), font_face=None, font_size=None, target=None, speed=25, gap=None, align="middle".
Returns an update function.

### rtc (RTC)

Real-time clock: get/set datetime, alarms, countdown timers.

- `datetime()`: Get or set datetime. Returns (year, month, day, hour, minute, second, weekday).
Pass a tuple to set: rtc.datetime((2025, 1, 1, 12, 0, 0, 2)).
- `localtime_to_rtc()`: Write current system time to the hardware RTC chip.
- `rtc_to_localtime()`: Read the hardware RTC and set the system clock.
- `time_from_ntp()`: Fetch current time via NTP and sync to RTC. Requires network.
- `set_timer(ticks)`: Start a countdown timer. Args: ticks (int), enable_interrupt=True.
- `timer_elapsed()`: True if the timer has elapsed. Clears the timer flag.
- `set_alarm(hours=0, minutes=0)`: Set a relative wake alarm. Args: hours=0, minutes=0, seconds=0 (relative to now).
- `clear_alarm()`: Cancel any active alarm and clear interrupt flags.
- `alarm_status()`: True if the alarm has fired (bool).

### loop (_run | None)

Current animation loop context (None outside a loop). Provides loop.ticks and loop.progress.

- `ticks`: Milliseconds elapsed since this loop started.
- `progress`: Loop progress 0.0-1.0 (only meaningful when duration was set).
- `result`: Return value from the update function (set when the loop exits).
- `duration`: Total loop duration in ms (or None for infinite).

### vec2

`vec2(x, y)`

2D vector / point. Fields: .x, .y
Usage: pos = vec2(80, 60)

- `x`: X component (float).
- `y`: Y component (float).
- `length()`: Magnitude (Euclidean length) of this vector.
- `length_squared()`: Squared magnitude (faster than length() - no square root).
- `normalized()`: Return a unit vector in the same direction.
- `perpendicular()`: Return a vector perpendicular to this one (rotated 90 deg).
- `abs()`: Return component-wise absolute value.
- `dot(other)`: Dot product with another vec2.
- `cross(other)`: Cross product (scalar z-component) with another vec2.
- `distance(other)`: Euclidean distance to another vec2.
- `distance_squared(other)`: Squared distance to another vec2 (faster than distance()).
- `angle()`: Angle of this vector in radians (atan2(y, x)).
- `angle_to(other)`: Angle from this vector to another, in radians.
- `rotated(angle)`: Return this vector rotated by angle (radians).
- `lerp(other, t)`: Linear interpolation toward other. t=0 returns self, t=1 returns other.
- `reflect(normal)`: Reflect this vector around the given normal vec2.
- `clamp_length(max_length)`: Return this vector clamped to at most max_length magnitude.
- `transform(matrix)`: Apply a mat3 transformation to this vector, in place.

### rect

`rect(x, y, w, h)`

Rectangle. Fields: .x, .y, .w, .h (and .r, .b edges)
Usage: bounds = rect(0, 0, 160, 120)

- `x`: Left edge (float). Alias: l.
- `y`: Top edge (float). Alias: t.
- `w`: Width (float).
- `h`: Height (float).
- `l`: Left edge (alias of x).
- `t`: Top edge (alias of y).
- `r`: Right edge (x + w).
- `b`: Bottom edge (y + h).
- `deflate(amount)`: Shrink by amount on each side, in place. Returns self. deflate(a) or deflate(x, y).
- `inflate(amount)`: Grow by amount on each side, in place. Returns self. inflate(a) or inflate(x, y).
- `intersection(other)`: Return the intersection of this rect with another. Empty rect if they do not overlap.
- `intersects(other)`: True if this rect overlaps with other (bool).
- `contains(other)`: True if this rect fully contains another rect or a point (vec2).
- `empty()`: True if this rect has zero area.
- `offset(p)`: Shift by (x, y), in place. Returns self. Also accepts a single vec2.

### image

`image(width, height)`

RGBA pixel buffer. Not zeroed on creation. Also a namespace: image.load(file), image.OFF / X2 / X4, image.NEAREST / BILINEAR / BICUBIC.

- `load(path_or_bytes)`: Load a PNG/JPEG/GIF from a path or buffer. Returns an image, or an indexed_image when palettised. Optional width, height decode straight to that size (PNG/JPEG only).
- `qr(text, ecc=image.QR_MEDIUM, border=4)`: Encode text as a QR code: a two-colour palette image, one pixel per module, with a border-module quiet zone. Scale it up when blitting rather than here. Args: text, ecc=image.QR_MEDIUM, border=4. Raises ValueError if the text is too long.
- `load_into(path_or_bytes)`: Load a PNG/JPEG into this buffer in place (no allocation).
- `window(area)`: Sub-image view (shares pixels). Args: a rect, or x, y, w, h.
- `spritesheet(cols, rows)`: A cols x rows grid over this image, as a spritesheet. Optional 3rd arg: per-frame timings.
- `sprite(x, y)`: The spritesheet cell at grid (x, y) as a sub-image view.
- `width`: Width in pixels (read-only).
- `height`: Height in pixels (read-only).
- `raw`: Framebuffer as a bytearray view (by reference). R, G, B, A per pixel, premultiplied.
- `stride`: Bytes from one row of raw to the next. Index raw as y * stride + x * 4.
- `pen`: Current fill brush/color.
- `font`: Current font (vector_font or pixel_font).
- `clip`: Clip rect (rect). Assign to restrict drawing (shapes only).
- `alpha`: Global layer alpha 0-255. Read from the source side of a blit.
- `cursor`: Text caret (vec2).
- `antialias`: Anti-aliasing mode: image.OFF, image.X2, or image.X4.
- `fill_rule`: Winding fill rule: image.EVEN_ODD (default) or image.NON_ZERO.
- `has_palette`: True if this image is palettised (read-only).
- `palette_size`: Entries in the colour table, 0 if not palettised (read-only).
- `palette`: The colour table as a mutable sequence, or None when not palettised.
- `clear()`: Fill the whole image with the current pen.
- `rectangle(rect)`: Filled rectangle. Args: a rect, or x, y, w, h.
- `hspan(x, y, w)`: Horizontal 1px-tall run in the current pen (fast path).
- `vspan(x, y, h)`: Vertical 1px-wide run in the current pen (fast path).
- `line(a, b)`: Line between two points (vec2).
- `circle(c, r)`: Filled circle at centre c (vec2) with radius r.
- `triangle(a, b, c)`: Filled triangle from three points (vec2).
- `get(p)`: Read the pixel colour at p (vec2). Returns a color.
- `put(p)`: Set the pixel at p (vec2) to the current pen.
- `shape(s)`: Draw a shape (or a list of shapes) with the current pen.
- `shapes(entries)`: Batched shape draw. Each entry is a shape or (shape, brush/color).
- `text(text, at=None, font_size=0, align=None, overflow=None, line_height=1, word_spacing=1, transform=None)`: Draw text with the current font; returns the drawn bounding rect. at: vec2 for one run, rect for word-wrap, or omit to continue at the cursor. Kwargs: font_size, align, overflow, line_height, word_spacing, transform (a mat3 applied to the glyphs after layout).
- `measure_text(text, at=None, font_size=0, line_height=1, word_spacing=1)`: Measure text in the current font. Returns (width, height).
- `blit(src, point) / blit(src, dst_rect, filter=NEAREST) / blit(src, src_rect, dst_rect, filter=NEAREST)`: Blit another image. Forms: blit(src, point), blit(src, dst_rect[, filter]), blit(src, src_rect, dst_rect[, filter]).
- `blit_hspan(src, p, len, uv0, uv1)`: Blit a horizontal texture span (advanced).
- `blit_vspan(src, p, len, uv0, uv1)`: Blit a vertical texture span (advanced).
- `batch(commands)`: Run a list of (method, *args) draw commands in one C loop.
- `add_glyph("name", fn)`: Register an inline glyph renderer for text() markup.
- `blur(radius)`: Box-blur the whole image in place. Optional strength=1.0.
- `bloom()`: Soft halo around bright pixels. Args: threshold=180, intensity=150, radius=4.0, strength=1.0.
- `edgeglow()`: Glowing coloured Sobel edges on black. Args: strength=220.
- `wave()`: Animated sine warp. Args: horizontal=4, vertical=4, strength=1.0, bilinear=False.
- `zoom()`: Radial zoom blur from the centre. Args: strength=200.
- `dither()`: Ordered-dither the whole image in place.
- `onebit()`: Convert to 1-bit black/white in place.
- `monochrome()`: Convert to monochrome in place.
- `invert()`: Photonegative the whole image in place.
- `threshold(level, lo, hi)`: Two-level luminance threshold to colours lo/hi.
- `saturation(amount)`: Adjust saturation (amount>0 boosts, -256 = greyscale).
- `contrast(amount)`: Adjust contrast around mid-grey (amount>0 more).
- `duotone(shadow, highlight)`: Map luminance onto a shadow->highlight ramp.
- `crt(spacing, darkness)`: CRT tube scanlines. Optional strength=1.0.
- `grid(spacing, darkness)`: Gentle pixel grid. Optional strength=1.0.
- `vignette(strength)`: Darken by distance from the image centre.
- `gameboy()`: Map the whole image to the 4 Game Boy greens.
- `noise(amount)`: Per-pixel film grain. Args: interval=0 (ms), strength=1.0.
- `glitch(amount)`: VHS channel-shift glitch bands. Optional strength=1.0.
- `oilpaint(radius)`: Oil paint: dominant colour in a radius, eased back by strength=255.
- `cga()`: CGA 4-colour palette.
- `palette_dither(palette)`: Map to a restricted palette (list of colours). Args: strength=64.
- `phosphor(tint)`: CRT phosphor glow toward tint.
- `synthwave()`: Synthwave: neon palette dither with a bloom glow.
- `c64()`: Commodore 64 16-colour palette.
- `nightvision()`: Green amplify + grain + edge darkening.
- `chromatic(offset)`: Chromatic aberration RGB split. Optional strength=1.0.
- `OFF`: Anti-aliasing off.
- `X2`: 2x anti-aliasing supersample.
- `X4`: 4x anti-aliasing supersample.
- `EVEN_ODD`: Fill rule: even-odd winding (holes in overlapping paths).
- `NON_ZERO`: Fill rule: non-zero winding.
- `NEAREST`: Texture filter: nearest-neighbour (pixelated, fastest).
- `BILINEAR`: Texture filter: bilinear interpolation (smooth).
- `BICUBIC`: Texture filter: bicubic interpolation (highest quality, slowest).
- `LEFT`: Text align: left (horizontal).
- `CENTER`: Text align: centre (either axis).
- `RIGHT`: Text align: right (horizontal).
- `TOP`: Text align: top (vertical).
- `MIDDLE`: Text align: middle (vertical).
- `BOTTOM`: Text align: bottom (vertical).
- `CLIP`: Text overflow: clip to bounds.
- `ELLIPSES`: Text overflow: truncate with an ellipsis.
- `QR_LOW`: QR error correction: recovers ~7%.
- `QR_MEDIUM`: QR error correction: recovers ~15% (image.qr default).
- `QR_QUARTILE`: QR error correction: recovers ~25%.
- `QR_HIGH`: QR error correction: recovers ~30%.

### mat3

`mat3()`

2D affine transform (3x3).
Methods: .rotate(deg), .rotate_radians(rad), .translate(x, y), .scale(x, y), .multiply(other), .inverse(); mat3.trs(t, deg, scale).
Used with shape.transform, brush.gradient(..., transform=) and vec2.transform().

- `trs(t, degrees)`: Translate, rotate and scale in one step (one allocation). Args: t (vec2), degrees, scale=1.0. Static.
- `rotate(degrees)`: Rotate by degrees. Modifies and returns this transform.
- `rotate_radians(radians)`: Rotate by radians. Modifies and returns this transform.
- `translate(p)`: Translate by (x, y). Also accepts a single vec2. Modifies and returns this transform.
- `scale(x)`: Scale by (x, y). Pass one value to scale uniformly. Modifies and returns this transform.
- `multiply(other)`: Multiply this transform by another. Modifies and returns this transform.
- `inverse()`: Return the inverse as a new transform, leaving this one unchanged.

### font

Vector (.af) / pixel (.ppf) font. Load with font.load(path). ROM fonts as attributes (font.sins, font.lexend, ...).

- `load("path")`: Load a font from a path (sniffed by extension). Returns a vector_font (.af) or pixel_font (.ppf).
- `sins`: ROM pixel font: sins (default system font).
- `absolute`: ROM pixel font: absolute.
- `ark`: ROM pixel font: ark.
- `awesome`: ROM pixel font: awesome.
- `bacteria`: ROM pixel font: bacteria.
- `compass`: ROM pixel font: compass.
- `corset`: ROM pixel font: corset.
- `curse`: ROM pixel font: curse.
- `desert`: ROM pixel font: desert.
- `fear`: ROM pixel font: fear.
- `futile`: ROM pixel font: futile.
- `holotype`: ROM pixel font: holotype.
- `hungry`: ROM pixel font: hungry.
- `ignore`: ROM pixel font: ignore.
- `kobold`: ROM pixel font: kobold.
- `lookout`: ROM pixel font: lookout.
- `loser`: ROM pixel font: loser.
- `manticore`: ROM pixel font: manticore.
- `match`: ROM pixel font: match.
- `memo`: ROM pixel font: memo.
- `more`: ROM pixel font: more.
- `nope`: ROM pixel font: nope.
- `outflank`: ROM pixel font: outflank.
- `saga`: ROM pixel font: saga.
- `salty`: ROM pixel font: salty.
- `smart`: ROM pixel font: smart.
- `teatime`: ROM pixel font: teatime.
- `torch`: ROM pixel font: torch.
- `troll`: ROM pixel font: troll.
- `unfair`: ROM pixel font: unfair.
- `vest`: ROM pixel font: vest.
- `winds`: ROM pixel font: winds.
- `yesterday`: ROM pixel font: yesterday.
- `yolk`: ROM pixel font: yolk.
- `ziplock`: ROM pixel font: ziplock.
- `badge_symbols`: ROM vector font: Badgeware icons.
- `cherry_bomb`: ROM vector font: Cherry Bomb One.
- `dseg7`: ROM vector font: DSEG7 seven-segment digits.
- `dynapuff`: ROM vector font: DynaPuff.
- `indie_flower`: ROM vector font: Indie Flower.
- `lexend`: ROM vector font: Lexend.
- `material_symbols`: ROM vector font: Material Symbols icons.
- `mona_sans`: ROM vector font: Mona Sans.
- `permanent_marker`: ROM vector font: Permanent Marker.
- `phosphor`: ROM vector font: Phosphor icons.
- `tilt_neon`: ROM vector font: Tilt Neon.

### run

`run(update, duration=None)`

Run an animation loop. Use as a decorator @run or call run(fn). Optional: run(duration=ms).
The update() function is called every frame; return a value to exit.

### tween

`tween(start, end, duration=1.0, easing=tween.LINEAR)`

Interpolate between two values (float, vec2, rect or mat3) shaped by an easing curve.
tween(start, end, duration=1.0, easing=tween.LINEAR). Read with .at(t), or self-time with .start()/.now/.done.

- `at(t)`: Value at progress t (0..1, or elapsed seconds if a duration was set). Clamps; returns the endpoint type.
- `start()`: Start (or restart) self-timing from the current clock; returns self. Optional t for an explicit clock value.
- `stop()`: Stop self-timing. elapsed holds at 0 and done reads False until the next start().
- `from_`: Start endpoint (read-only).
- `to`: End endpoint (read-only).
- `duration`: Duration (read-only; 1.0 = normalised 0..1).
- `elapsed`: Time since start(), in the same unit as duration (0 before the first).
- `now`: Value at the current clock time; needs start().
- `done`: True once duration has elapsed since start().
- `running`: True between start() and stop().
- `LINEAR`: Constant rate.
- `QUAD_IN`: Quadratic ease-in.
- `QUAD_OUT`: Quadratic ease-out.
- `QUAD_INOUT`: Quadratic ease-in-out.
- `CUBIC_IN`: Cubic ease-in.
- `CUBIC_OUT`: Cubic ease-out.
- `CUBIC_INOUT`: Cubic ease-in-out.
- `QUART_IN`: Quartic ease-in.
- `QUART_OUT`: Quartic ease-out.
- `QUART_INOUT`: Quartic ease-in-out.
- `QUINT_IN`: Quintic ease-in.
- `QUINT_OUT`: Quintic ease-out.
- `QUINT_INOUT`: Quintic ease-in-out.
- `SINE_IN`: Sine ease-in.
- `SINE_OUT`: Sine ease-out.
- `SINE_INOUT`: Sine ease-in-out.
- `EXPO_IN`: Exponential ease-in.
- `EXPO_OUT`: Exponential ease-out.
- `EXPO_INOUT`: Exponential ease-in-out.
- `CIRC_IN`: Circular ease-in.
- `CIRC_OUT`: Circular ease-out.
- `CIRC_INOUT`: Circular ease-in-out.
- `BACK_IN`: Back ease-in (overshoots the start).
- `BACK_OUT`: Back ease-out (overshoots the end).
- `BACK_INOUT`: Back ease-in-out (overshoots both ends).
- `ELASTIC_IN`: Elastic ease-in (overshoots).
- `ELASTIC_OUT`: Elastic ease-out (overshoots).
- `ELASTIC_INOUT`: Elastic ease-in-out (overshoots).
- `BOUNCE_IN`: Bounce ease-in.
- `BOUNCE_OUT`: Bounce ease-out.
- `BOUNCE_INOUT`: Bounce ease-in-out.

### spritesheet

A grid over an image, returned by image.spritesheet(cols, rows). Carves cells and optionally times them.
Methods: .sprite(x, y), .frame(n), .at(ms), .range(...).

- `cols`: Grid columns (read-only).
- `rows`: Grid rows (read-only).
- `frames`: How many cells this sheet range covers (read-only, >= 1).
- `duration`: One pass through the range in ms (read-only), or 0 when untimed (an atlas).
- `loop`: Whether the sequence wraps (default True). A one-shot holds on its last frame.
- `direction`: How a rectangular range is walked: spritesheet.ROWS or COLUMNS.
- `source`: The image these cells are carved from (read-only).
- `elapsed`: Milliseconds since start(), or 0 before the first (read-only).
- `now`: The cell at the current clock time, as a sub-image view; needs start().
- `done`: True once a non-looping sequence has run out since start() (read-only).
- `running`: True between start() and stop() (read-only).
- `sprite(x, y)`: The cell at grid (x, y) as a sub-image view. Grid-absolute (same on a narrowed range).
- `frame(index)`: The cell at a position in this sheet sequence (range-relative). Clamps.
- `range(origin, dest)`: A new sheet over the same pixels, covering the inclusive cell range origin..dest (vec2). Kwargs: interval, loop, direction. Given backwards, plays backwards.
- `interval(ms)`: interval() reads timings as a tuple (one per frame); interval(ms) sets a uniform rate; interval(sequence) sets one value per frame.
- `index(ms)`: Which frame covers ms, honouring per-frame timings. Wraps while looping. No allocation.
- `at(ms)`: The cell covering ms into the sequence, as a sub-image view. Wraps; a free-running clock goes straight in.
- `start()`: Start (or restart) self-timing from the current clock; returns self. Optional t for an explicit clock value.
- `stop()`: Stop self-timing. elapsed holds at 0 and done reads False until the next start().
- `ROWS`: Walk a rectangular range along each row in turn (default).
- `COLUMNS`: Walk a rectangular range down each column in turn.

### indexed_image

A palettised (1 byte/pixel) image, returned by image.load() for a GIF or indexed PNG. A blit source, never a render target; its .palette stays writable.

- `width`: Width in pixels (read-only).
- `height`: Height in pixels (read-only).
- `raw`: Pixels as a bytearray view (read-only). One byte per pixel, each a palette index.
- `stride`: Bytes from one row of raw to the next. Index raw as y * stride + x.
- `alpha`: Layer alpha 0-255. Read from the source side of a blit, so set it before blitting.
- `has_palette`: Always True (read-only).
- `palette_size`: Entries in the colour table (read-only).
- `palette`: The colour table as a mutable sequence. Writing one entry recolours every pixel indexing it.
- `window(area)`: Sub-image view (shares pixels and palette). Args: a rect, or x, y, w, h.
- `spritesheet(cols, rows)`: A cols x rows grid over this image, as a spritesheet. Omit the grid to use the one a loaded GIF carries.
- `sprite(x, y)`: The spritesheet cell at grid (x, y) as a sub-image view (shares pixels and palette).
- `get(p)`: Read the pixel colour at p (vec2), resolved through the palette.

### pixel_font

A bitmap font (.ppf), rendered at integer scales. Produced by font.load(). Fields: .height, .name.

- `height`: Glyph cell height in pixels (read-only).
- `name`: Font name (read-only).

### vector_font

A scalable vector font (.af), drawn at a point size. Produced by font.load().

### State

Persistent JSON state (saved to /state/{app}.json).
Static methods: State.save(app, data), State.load(app, defaults), State.modify(app, data), State.delete(app).

- `save(app, data)`: Save a dict to /state/{app}.json.
- `load(app, defaults)`: Load state, updating defaults dict in-place. Returns True if a saved file was found.
- `modify(app, data)`: Merge data dict into existing saved state and re-save.
- `delete(app)`: Delete /state/{app}.json.

### algorithm

Geometry algorithms.
algorithm.clip_line(p1, p2, rect) - clip a line to a rect (mutates p1/p2).
algorithm.dda(origin, angle, depth) - ray march on a grid.
algorithm.raycast(...) - 2D raycaster.

- `clip_line(p1, p2, bounds)`: Clip a line segment to a rect, updating p1/p2 (vec2) in place. Returns False if entirely outside.
- `dda(origin, angle, depth)`: Ray-march a tile grid (DDA). Args: origin (vec2), angle (radians), depth (max tiles).
Returns a list of (point, cell, edge, offset, distance) hit tuples up to depth.
- `raycast(origin, angle, fov, rays, max_dist, map)`: 2D raycaster over a byte tilemap. Args: origin (vec2), angle (radians), fov (radians), rays (int), max_dist, map (bytearray), width, height, screen_width.
Returns one hit-list per ray.

## Badgeware modules

Import these, for example `import fetch`.

### easing

- `linear(x)`: No easing - returns x unchanged.
- `easeInQuad(x)`: Quadratic ease in (accelerate from 0).
- `easeOutQuad(x)`: Quadratic ease out (decelerate to 1).
- `easeInOutQuad(x)`: Quadratic ease in then out.
- `easeInCubic(x)`: Cubic ease in.
- `easeOutCubic(x)`: Cubic ease out.
- `easeInOutCubic(x)`: Cubic ease in then out.
- `easeInQuart(x)`: Quartic ease in.
- `easeOutQuart(x)`: Quartic ease out.
- `easeInOutQuart(x)`: Quartic ease in then out.
- `easeInQuint(x)`: Quintic ease in.
- `easeOutQuint(x)`: Quintic ease out.
- `easeInOutQuint(x)`: Quintic ease in then out.
- `easeInSine(x)`: Sinusoidal ease in.
- `easeOutSine(x)`: Sinusoidal ease out.
- `easeInOutSine(x)`: Sinusoidal ease in then out.
- `easeInExpo(x)`: Exponential ease in.
- `easeOutExpo(x)`: Exponential ease out.
- `easeInOutExpo(x)`: Exponential ease in then out.
- `easeInCirc(x)`: Circular ease in.
- `easeOutCirc(x)`: Circular ease out.
- `easeInOutCirc(x)`: Circular ease in then out.
- `easeInBack(x)`: Back ease in (overshoots backwards at the start).
- `easeOutBack(x)`: Back ease out (overshoots past the end).
- `easeInOutBack(x)`: Back ease in then out (overshoots both ends).
- `easeInElastic(x)`: Elastic ease in (springy).
- `easeOutElastic(x)`: Elastic ease out (springy).
- `easeInOutElastic(x)`: Elastic ease in then out.
- `easeInBounce(x)`: Bounce ease in.
- `easeOutBounce(x)`: Bounce ease out.
- `easeInOutBounce(x)`: Bounce ease in then out.

### fetch

#### fetch.url

`url(url, every=None, headers=None, debug=False)`

Fetch a URL, connecting WiFi if needed. url(url, every=None, headers=None, debug=False).
True on the frame a fresh response arrives, so `if feed:` each frame. every=seconds repeats the fetch. Errors are kept in .error rather than raised.

- `done`: Advance the fetch; True on the frame a fresh response arrives. Same as `if feed:`.
- `to("/cache.json")`: Save the response to a file instead of memory, for large downloads. Returns the url, so it can be chained: fetch.url(...).to("/cache.json").
- `json()`: Parse the response as JSON. None for an empty response, such as a poll with nothing new.
- `json_lines()`: Parse a JSON Lines response (one JSON value per line, as ntfy sends) into a list. Empty for an empty response.
- `data()`: The response as text (str). Not for responses saved with .to(); read .path instead.
- `path`: Where a .to() download was saved, or None.
- `state`: Short text to show while fetching: WiFi status, "Fetching", "Done" or "Error: ...".
- `error`: The last error (an exception), or None after a successful fetch.

#### fetch.AsyncFetch

`AsyncFetch(host)`

Async fetcher. AsyncFetch(host, port=None, use_tls=True, debug=False).
Call .fetch(path) then poll .update() until it returns AsyncFetch.DONE.

- `fetch(path)`: Start a fetch. Args: path (relative), file=None, interval=None, headers=None, data=None, method=None, blocking=False.
- `update()`: Advance the fetch. Returns the current status; compare to AsyncFetch.DONE.
- `finish()`: Block (yielding to the event loop) until the fetch is DONE.
- `to_json()`: Parse the fetched stream as JSON.
- `on_complete(handler)`: Register a completion callback handler(fetch).
- `on_error(handler)`: Register an error callback handler(fetch).
- `status`: Current status: AsyncFetch.IDLE / FETCHING / DONE / ERROR.
- `duration`: Milliseconds since the last update.
- `source`: The requested path.
- `destination`: Target file path, or None for a stream.
- `http_status`: HTTP response status code.
- `http_response_headers`: Dict of response headers.
- `stream`: A readable stream over the fetched content.
- `body`: The response bytes (memoryview), without a copy.
- `reset()`: Drop any pending fetch and its connection.
- `IDLE`: Status: idle (0).
- `FETCHING`: Status: fetching (1).
- `DONE`: Status: done (2).
- `ERROR`: Status: error (3).

- `HTTPException`: Raised on HTTP errors during a fetch.

### wifi

- `connect()`: Start connecting, then call each frame to advance it. Returns True once connected.
Args: ssid=None, psk=None, timeout=60, retries=5. With no ssid or psk, uses the details from Config (secrets.py).
- `disconnect()`: Disconnect from the network.
- `status()`: Return (status_code, status_text).
- `get_status(index)`: Human-readable text for a status code.
- `is_connected()`: True if currently connected (bool).
- `ip()`: Current IPv4 address (str) or None.
- `ipv4()`: Current IPv4 address (str) or None.
- `ipv6()`: Current IPv6 address (str) or None.
- `subnet()`: Subnet mask (str) or None.
- `gateway()`: Gateway address (str) or None.
- `nameserver()`: DNS server address (str) or None.

### pimoroni

- `Button(pin)`: Debounced button with repeat/hold. Button(button, invert=True, repeat_time=200, hold_time=1000).
Methods: .read(), .raw(); property .is_pressed.
- `RGBLED("LED_R", "LED_G", "LED_B")`: PWM RGB LED. RGBLED(r, g, b, invert=True). Method: .set_rgb(r, g, b) with 0-255 channels.
- `PWMLED(pin)`: Single brightness-controlled LED. PWMLED(pin, invert=False).
Methods: .brightness(0.0-1.0), .on(), .off(), .toggle().
- `Analog(pin)`: Analog input. Analog(pin, amplifier_gain=1, resistor=0, offset=0).
Methods: .read_voltage(), .read_current().
- `AnalogMux(addr0)`: Analog multiplexer. AnalogMux(addr0, addr1=None, addr2=None, en=None, muxed_pin=None).
Methods: .select(addr), .read(), .configure_pull(addr, pull), .disable().
- `Buzzer(pin)`: Piezo buzzer. Method: .set_tone(freq, duty=0.5).
- `PID(kp, ki, kd, sample_rate)`: PID controller. Set .setpoint, then call .calculate(value, value_change=None).
- `ShiftRegister(clk, lat, dat)`: Shift register reader. Methods: .read(), .is_set(mask); iterable/indexable for individual bits.
- `NORMAL_DIR`: Motor/encoder direction: normal (0x00).
- `REVERSED_DIR`: Motor/encoder direction: reversed (0x01).

## MicroPython modules

The parts of MicroPython's own modules that the IDE completes. Import them as usual.

### math

- `pi`: pi ~ 3.14159265
- `e`: e ~ 2.71828182
- `tau`: tau = 2pi ~ 6.28318530
- `inf`: Floating-point positive infinity.
- `nan`: Floating-point not-a-number.
- `sin(x)`: Sine of x (radians).
- `cos(x)`: Cosine of x (radians).
- `tan(x)`: Tangent of x (radians).
- `asin(x)`: Arc sine; result in radians.
- `acos(x)`: Arc cosine; result in radians.
- `atan(x)`: Arc tangent; result in radians.
- `atan2(y, x)`: Arc tangent of y/x; handles quadrant correctly.
- `sqrt(x)`: Square root.
- `pow(x, y)`: x raised to the power y (returns float).
- `exp(x)`: e raised to the power x.
- `log(x)`: Natural log. Optional 2nd arg: base.
- `log2(x)`: Base-2 logarithm.
- `log10(x)`: Base-10 logarithm.
- `ceil(x)`: Ceiling: smallest integer >= x.
- `floor(x)`: Floor: largest integer <= x.
- `trunc(x)`: Truncate toward zero.
- `fabs(x)`: Absolute value as a float.
- `fmod(x, y)`: Floating-point remainder of x/y.
- `modf(x)`: Return (fractional_part, integer_part) as floats.
- `frexp(x)`: Return (mantissa, exponent) such that x = m * 2**e.
- `ldexp(x, i)`: Return x * (2 ** i).
- `isfinite(x)`: True if x is finite (not inf or nan).
- `isinf(x)`: True if x is positive or negative infinity.
- `isnan(x)`: True if x is not-a-number.
- `copysign(x, y)`: Return x with the sign of y.
- `degrees(x)`: Convert radians to degrees.
- `radians(x)`: Convert degrees to radians.

### time

- `sleep(secs)`: Sleep for the given number of seconds (float supported).
- `sleep_ms(ms)`: Sleep for the given number of milliseconds.
- `sleep_us(us)`: Sleep for the given number of microseconds.
- `ticks_ms()`: Return a millisecond counter. Wraps around; use ticks_diff() for elapsed time.
- `ticks_us()`: Return a microsecond counter.
- `ticks_cpu()`: Return a CPU-cycle counter (resolution depends on hardware).
- `ticks_diff(new_ticks, old_ticks)`: Signed difference between two ticks values, handling wrap-around correctly.
- `ticks_add(ticks, delta)`: Add delta to ticks, handling wrap-around.
- `time()`: Return seconds since the epoch (1970-01-01 UTC) as an integer.
- `time_ns()`: Return nanoseconds since the epoch as an integer.
- `localtime()`: Return local time as (year, month, day, hour, minute, second, weekday, yearday).
- `gmtime()`: Return UTC time as (year, month, day, hour, minute, second, weekday, yearday).
- `mktime(time_tuple)`: Convert a time tuple (as returned by localtime) to seconds since epoch.

### random

- `random()`: Random float in [0.0, 1.0).
- `randint(a, b)`: Random integer N such that a <= N <= b.
- `randrange(stop)`: Random integer from range(stop) or range(start, stop[, step]).
- `uniform(a, b)`: Random float N such that a <= N <= b.
- `choice(seq)`: Random element from a non-empty sequence.
- `shuffle(seq)`: Shuffle a mutable sequence in place.
- `seed(n)`: Seed the random number generator.
- `getrandbits(k)`: Return a non-negative integer with k random bits.

### os

- `listdir("/")`: Return a list of names in the directory. Default: current directory.
- `stat(path)`: Return status of a file/directory. Returns (f_type, ..., f_size, ...).
- `mkdir(path)`: Create a directory.
- `rmdir(path)`: Remove an empty directory.
- `remove(path)`: Remove (delete) a file.
- `rename(old, new)`: Rename a file or directory.
- `getcwd()`: Return the current working directory as a string.
- `chdir(path)`: Change the current directory.
- `uname()`: Return system info namedtuple: sysname, nodename, release, version, machine.
- `urandom(n)`: Return n random bytes.
- `statvfs(path)`: Return filesystem statistics for the path.
- `sync()`: Flush all filesystems.
- `mount(fs, path)`: Mount a filesystem object at a path.
- `umount(path)`: Unmount a filesystem at a path.
- `sep`: Path separator: "/".

### sys

- `path`: List of directories searched for modules.
- `argv`: Command-line argument list.
- `version`: MicroPython version string.
- `version_info`: Version as (major, minor, micro) tuple.
- `platform`: Platform identifier: "rp2", "esp32", etc.
- `implementation`: Implementation details namedtuple.
- `modules`: Dict of all currently imported modules.
- `stdin`: Standard input stream.
- `stdout`: Standard output stream.
- `stderr`: Standard error stream.
- `exit(0)`: Exit the interpreter with an optional status code.
- `print_exception(exc)`: Print an exception with its traceback.

### gc

- `collect()`: Run a garbage collection pass.
- `mem_free()`: Return free heap memory in bytes.
- `mem_alloc()`: Return heap memory currently allocated in bytes.
- `enable()`: Enable automatic garbage collection.
- `disable()`: Disable automatic garbage collection.
- `threshold(amount)`: Set the allocation threshold (in bytes) that triggers a GC run.
- `isenabled()`: Return True if automatic GC is enabled.

### json

- `dumps(obj)`: Serialize obj to a JSON-formatted string.
- `loads(s)`: Deserialize a JSON string s to a Python object.
- `dump(obj, stream)`: Serialize obj as JSON to a file-like stream.
- `load(stream)`: Deserialize JSON from a file-like stream.

### machine

- `Pin(id)`: GPIO pin. Modes: Pin.IN, Pin.OUT, Pin.OPEN_DRAIN.
Optional: pull=Pin.PULL_UP / Pin.PULL_DOWN.
Example: p = machine.Pin(0, machine.Pin.OUT)
- `PWM(pin)`: PWM output. Methods: freq(hz), duty_u16(0-65535), duty_ns(ns), deinit().
- `ADC(pin)`: Analog-to-digital converter. Method: read_u16() -> 0-65535.
- `I2C(id)`: I2C bus. Methods: scan(), readfrom(addr, n), writeto(addr, buf), readfrom_mem(), writeto_mem().
- `SoftI2C(scl=pin, sda=pin)`: Software I2C on any pins. Same interface as I2C.
- `SPI(id)`: SPI bus. Methods: read(n), write(buf), write_readinto(wbuf, rbuf).
- `SoftSPI(sck=pin, mosi=pin, miso=pin)`: Software SPI on any pins.
- `UART(id, baudrate)`: UART serial. Methods: read(), write(), any(), init(baudrate, bits, parity, stop).
- `Timer(id)`: Hardware timer. Methods: init(mode, freq, period, callback), deinit().
Modes: Timer.ONE_SHOT, Timer.PERIODIC.
- `RTC()`: Real-time clock. Methods: datetime(tuple), alarm(id, time), irq(trigger, handler).
- `WDT(timeout=5000)`: Watchdog timer. Method: feed() to prevent reset.
- `reset()`: Hard-reset the device.
- `soft_reset()`: Soft-reset: restart interpreter, keep filesystem mounted.
- `reset_cause()`: Return the reset cause constant (PWRON_RESET, WDT_RESET, etc.).
- `bootloader()`: Enter the bootloader.
- `freq(hz)`: Get or set the CPU frequency in Hz.
- `idle()`: Sleep the CPU until the next interrupt.
- `disable_irq()`: Disable all interrupts. Returns the current IRQ state to pass to enable_irq().
- `enable_irq(state)`: Re-enable interrupts with the state returned by disable_irq().
- `unique_id()`: Return a bytes object with a unique hardware ID.
- `mem8`: 8-bit memory-mapped register array.
- `mem16`: 16-bit memory-mapped register array.
- `mem32`: 32-bit memory-mapped register array.
- `PWRON_RESET`: Reset cause: power-on.
- `HARD_RESET`: Reset cause: hard reset.
- `WDT_RESET`: Reset cause: watchdog.
- `SOFT_RESET`: Reset cause: soft reset.
- `DEEPSLEEP_RESET`: Reset cause: woke from deep sleep.

### requests

- `get(url)`: HTTP GET. Returns a Response. Optional kwargs: headers, auth, timeout.
- `post(url, json=data)`: HTTP POST. Pass data=... (str/bytes) or json=... (object).
- `put(url)`: HTTP PUT. Returns a Response.
- `patch(url)`: HTTP PATCH. Returns a Response.
- `delete(url)`: HTTP DELETE. Returns a Response.
- `head(url)`: HTTP HEAD. Returns a Response.
- `request("GET", url)`: Generic request. Args: method, url, data=None, json=None, headers=None, auth=None, timeout=None.
- `Response`: HTTP response. Attributes: .status_code, .reason, .headers, .text, .content; methods .json(), .close().

### urllib

#### urllib.urequest

Minimal urlopen. import urllib.urequest; urllib.urequest.urlopen(url).

- `urlopen(url)`: Open a URL (fetch-backed). urlopen(url, data=None, method="GET"). Returns a stream with .read()/.readline()/.close() and .status.

