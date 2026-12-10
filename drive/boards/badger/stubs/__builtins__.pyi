"""Badgeware globals for the Badger 2350, from badgeware-ide 7c0014a simulator/completions.js."""

from typing import Any, overload

micropython: Any
ptr8: Any
ptr16: Any
ptr32: Any

def const(value: Any) -> Any: ...

LORES: Any
"""Default mode flag. The e-ink panel is always 264x176."""

FAST_UPDATE: Any
"""Fast e-ink update speed (Badger)."""

FULL_UPDATE: Any
"""Full/slow e-ink update (Badger)."""

MEDIUM_UPDATE: Any
"""Medium e-ink update speed (Badger)."""

DITHER: Any
"""Enable dithering."""

NON_BLOCKING: Any
"""Mode flag: badge.update() returns while the e-ink panel refreshes. Check display.busy() before the next update."""

BUTTON_A: Any
"""Button A (left side button)."""

BUTTON_B: Any
"""Button B (select / middle)."""

BUTTON_C: Any
"""Button C (right side button)."""

BUTTON_UP: Any
"""D-pad Up."""

BUTTON_DOWN: Any
"""D-pad Down."""

BUTTON_HOME: Any
"""Home / Boot button."""

OFF: Any
"""Anti-aliasing disabled."""

X2: Any
"""Anti-aliasing: 2x supersample."""

X4: Any
"""Anti-aliasing: 4x supersample."""

LEFT: Any
"""Text align: Left"""

CENTER: Any
"""Text align: Center"""

RIGHT: Any
"""Text align: Right"""

TOP: Any
"""Text vertical align: Top"""

MIDDLE: Any
"""Text vertical align: Middle"""

BOTTOM: Any
"""Text vertical align: Bottom"""

CLIP: Any
"""Text clip: Clip overflowed text"""

ELLIPSES: Any
"""Text clip: Show an ellipsis continuation"""

screen: image
"""The active display canvas, 264x176. Draw, then call badge.update() to refresh the e-ink panel. Set screen.pen and call screen.clear(), screen.text(), screen.shape()."""

class Badge:
    @staticmethod
    def mode(FAST_UPDATE: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Get or set the display mode. Combine flags with |:
  FAST_UPDATE, MEDIUM_UPDATE, FULL_UPDATE (e-ink refresh speed)
  DITHER, NON_BLOCKING"""
    @staticmethod
    def clear(*args: Any, **kwargs: Any) -> Any:
        """Fill screen with badge.default_clear, reset pen to badge.default_pen."""
    @staticmethod
    def poll(*args: Any, **kwargs: Any) -> Any:
        """Update button state. Called automatically each frame by _update()."""
    @staticmethod
    def update(*args: Any, **kwargs: Any) -> Any:
        """Refresh the e-ink panel from screen, then clear and poll buttons. run() does not refresh the panel on Badger, so call this when the picture changes."""
    @staticmethod
    def pressed(*args: Any, **kwargs: Any) -> Any:
        """Buttons pressed this frame. Returns a set; pass a button constant to get True/False."""
    @staticmethod
    def held(*args: Any, **kwargs: Any) -> Any:
        """Buttons currently held. Returns a set; pass a button constant to get True/False."""
    @staticmethod
    def released(*args: Any, **kwargs: Any) -> Any:
        """Buttons released this frame. Returns a set; pass a button constant to get True/False."""
    @staticmethod
    def changed(*args: Any, **kwargs: Any) -> Any:
        """Buttons whose state changed this frame. Returns a set; pass a button constant to get True/False."""
    ticks: Any
    """Milliseconds since startup (int)."""
    ticks_delta: Any
    """Milliseconds elapsed since last badge.poll() call (int)."""
    model: Any
    """Badge model name: "tufty", "badger", or "blinky"."""
    uid: Any
    """Unique hardware ID (hex string)."""
    resolution: Any
    """(width, height) tuple for the current display mode."""
    default_pen: Any
    """Default pen color restored by badge.clear()."""
    default_clear: Any
    """Background fill color used by badge.clear()."""
    @staticmethod
    def battery_voltage(*args: Any, **kwargs: Any) -> Any:
        """Battery voltage in volts (float)."""
    @staticmethod
    def battery_level(*args: Any, **kwargs: Any) -> Any:
        """Estimated battery percentage 0-100 (int)."""
    @staticmethod
    def usb_connected(*args: Any, **kwargs: Any) -> Any:
        """True if a USB cable is connected (bool)."""
    @staticmethod
    def is_charging(*args: Any, **kwargs: Any) -> Any:
        """True if the battery is currently charging (bool). Requires USB to be connected."""
    @staticmethod
    def disk_free(*args: Any, **kwargs: Any) -> Any:
        """Disk usage for a mount point. Returns (total, used, free) in bytes. Args: mountpoint="/"."""
    @staticmethod
    def caselights(value: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Get/set case LED brightness. Pass one value (all LEDs) or four values. Range 0.0-1.0."""
    @staticmethod
    def sleep(duration: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Enter dormant mode. Args: duration in seconds (optional). Wakes on button or RTC alarm."""
    @staticmethod
    def wake_reason(*args: Any, **kwargs: Any) -> Any:
        """Reason the badge woke from sleep (powman constant)."""
    @staticmethod
    def woken_by_button(*args: Any, **kwargs: Any) -> Any:
        """True if the badge was woken by a button press (bool)."""
    @staticmethod
    def pressed_to_wake(button: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """True if a specific button triggered the wake. Args: button constant."""
    @staticmethod
    def woken_by_reset(*args: Any, **kwargs: Any) -> Any:
        """True if woken by hardware reset (bool)."""

badge: Badge
"""Badge hardware interface: buttons, battery, display mode, LEDs."""

class SSD1680:
    @staticmethod
    def update(*args: Any, **kwargs: Any) -> Any:
        """Flip the display buffer to the panel (blocks on vsync when enabled)."""
    @staticmethod
    def speed(value: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Set the e-ink update speed (Badger)."""
    @staticmethod
    def blocking(enable: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """When true, update() waits for the e-ink refresh to finish. badge.mode() sets this from NON_BLOCKING."""
    @staticmethod
    def busy(*args: Any, **kwargs: Any) -> Any:
        """True while the e-ink panel is still refreshing (bool)."""
    WIDTH: Any
    """Panel width in pixels."""
    HEIGHT: Any
    """Panel height in pixels."""

display: SSD1680
"""E-ink display driver. display.update(), display.speed(n), display.blocking(bool), display.busy(). badge.mode() sets the speed and blocking from FAST_UPDATE / MEDIUM_UPDATE / FULL_UPDATE and NON_BLOCKING."""

class shape:
    """Shape factory (picovector): shape.rectangle(), shape.circle(), shape.custom(), ..."""
    @staticmethod
    def rectangle(rect: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Rectangle. Args: a rect, or x, y, w, h."""
    @staticmethod
    def rounded_rectangle(rect: Any, r1: Any, r2: Any = ..., r3: Any = ..., r4: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Rounded rectangle. Args: a rect (or x, y, w, h), then corner radii r1..r4 (TL, TR, BR, BL); r2..r4 default to r1."""
    @staticmethod
    def circle(c: Any, r: Any, *args: Any, **kwargs: Any) -> Any:
        """Circle (32-gon). Args: centre (vec2 or x, y), radius."""
    @staticmethod
    def ellipse(c: Any, rx: Any, ry: Any, *args: Any, **kwargs: Any) -> Any:
        """Ellipse. Args: centre (vec2 or x, y), x-radius, y-radius."""
    @staticmethod
    def line(p1: Any, p2: Any, w: Any, *args: Any, **kwargs: Any) -> Any:
        """Stroked line shape of width w between two points (vec2)."""
    @staticmethod
    def arc(c: Any, inner: Any, outer: Any, from_a: Any, to_a: Any, *args: Any, **kwargs: Any) -> Any:
        """Annular sector / arc. Args: centre, inner radius, outer radius, from/to angle (degrees). Zero angle is the top, running clockwise."""
    @staticmethod
    def pie(c: Any, r: Any, from_a: Any, to_a: Any, *args: Any, **kwargs: Any) -> Any:
        """Pie / sector slice. Args: centre, radius, from/to angle (degrees). Zero angle is the top, running clockwise."""
    @staticmethod
    def star(c: Any, points: Any, outer: Any, inner: Any, *args: Any, **kwargs: Any) -> Any:
        """Star polygon. Args: centre, point count (int), outer radius, inner radius."""
    @staticmethod
    def squircle(c: Any, size: Any, n: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Squircle (super-ellipse). Args: centre, size. Optional: n (exponent, default 4)."""
    @staticmethod
    def regular_polygon(c: Any = ..., r: Any = ..., sides: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Regular polygon. Args: centre, radius, sides (int). Sides clamp to 30-120."""
    @staticmethod
    def custom(contour: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Custom shape from one or more contours (one positional arg per contour; extra contours are holes). Each is a list of vec2, or an array("f") of flat x, y pairs."""
    @staticmethod
    def combine(shapes: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """One compound shape from several, each source transform baked into its copy. Draw with fill_rule = image.NON_ZERO to fill the union (EVEN_ODD leaves overlaps hollow). Rasterises in one pass, capped at 1024 points."""
    @staticmethod
    def stroke(width: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Replace this shape with its stroked outline. Returns self.
Args: width (float), flags (OR of ALIGN_*/PATH_*/JOIN_*/CAP_*), miter_limit=4.0."""
    @staticmethod
    def bounds(*args: Any, **kwargs: Any) -> Any:
        """Device-space bounding rect (local bbox run through the current transform)."""
    transform: Any
    """The shape 3x3 transform (mat3), applied when drawn / measured.
s.transform = mat3().translate(x, y).scale(sx, sy).rotate(deg). A gradient/image brush follows this transform."""
    ALIGN_OUTER: Any
    """Stroke alignment: outside the path."""
    ALIGN_INNER: Any
    """Stroke alignment: inside the path."""
    ALIGN_CENTER: Any
    """Stroke alignment: centered on the path."""
    PATH_CLOSED: Any
    """Path is closed (endpoint connected to start)."""
    PATH_OPEN: Any
    """Path is open (endpoint not connected)."""
    JOIN_MITER: Any
    """Stroke join: miter (sharp corner)."""
    JOIN_ROUND: Any
    """Stroke join: rounded corner."""
    JOIN_BEVEL: Any
    """Stroke join: bevelled (flat cut)."""
    CAP_BUTT: Any
    """Stroke cap: flat, ends at the endpoint."""
    CAP_ROUND: Any
    """Stroke cap: rounded semicircle."""
    CAP_SQUARE: Any
    """Stroke cap: square, extends past the endpoint."""

class color:
    """Color factory: color.rgb(), color.hsv(), color.oklch(); palette (color.red ...); color.ramp(), color.max_chroma()."""
    def __add__(self, other: Any) -> Any: ...
    def __sub__(self, other: Any) -> Any: ...
    def __mul__(self, other: Any) -> Any: ...
    @staticmethod
    def rgb(r: Any, g: Any, b: Any, a: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Create a color from RGB values (0-255 each). Optional 4th arg: alpha (0-255)."""
    @staticmethod
    def hsv(h: Any, s: Any, v: Any, a: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Create a color from HSV components (0-255 each; hue wraps, s/v clamp). Optional alpha."""
    @staticmethod
    def oklch(l: Any, c: Any, h: Any, a: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Create a color from OKLCH components (0-255 each, not CSS units: l = 0-1 lightness, c = 0-0.35 chroma, h = 256 counts per turn). Optional alpha."""
    @staticmethod
    def ramp(stops: Any, count: Any, *args: Any, **kwargs: Any) -> Any:
        """Sample a gradient into a list of count colours (1-1024). stops: sequence of (position 0-1, color), up to 16 - same form as brush.gradient."""
    @staticmethod
    def max_chroma(l: Any = ..., h: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """The most chroma an OKLCH colour can carry at that lightness and hue (0-255)."""
    COMPLEMENT: Any
    """Harmony: 2 colours, opposite each other."""
    SPLIT: Any
    """Harmony: 3 colours, either side of the opposite."""
    TRIAD: Any
    """Harmony: 3 colours, evenly spaced thirds."""
    TETRAD: Any
    """Harmony: 4 colours, two complementary pairs."""
    SQUARE: Any
    """Harmony: 4 colours, evenly spaced quarters."""
    ANALOGOUS: Any
    """Harmony: 3 colours, neighbours either side."""
    white: Any
    """White."""
    black: Any
    """Black."""
    red: Any
    """Red."""
    green: Any
    """Green."""
    blue: Any
    """Blue."""
    grey: Any
    """Grey."""
    light_grey: Any
    """Light grey."""
    dark_grey: Any
    """Dark grey."""
    orange: Any
    """Orange."""
    yellow: Any
    """Yellow."""
    cyan: Any
    """Cyan."""
    lime: Any
    """Lime green."""
    navy: Any
    """Navy blue."""
    grape: Any
    """Grape / purple."""
    brown: Any
    """Brown."""
    taupe: Any
    """Taupe."""
    smoke: Any
    """Smoke (pale grey-blue)."""
    latte: Any
    """Latte (warm beige)."""
    transparent: Any
    """Fully transparent (alpha 0)."""

class brush:
    """Advanced fill brush factory. Assign to screen.pen before drawing.
brush.gradient(), brush.image(), brush.pattern(), brush.erase(), and effect brushes (blur, pixelate, duotone, glitch, ...)."""
    @staticmethod
    def gradient(type: Any, x1: Any, y1: Any, x2: Any, y2: Any, stops: Any, transform: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Gradient brush. Args: type (brush.LINEAR / RADIAL / CONICAL), x1, y1, x2, y2, stops (list of (position 0-1, color), up to 16). Optional: transform (mat3).
LINEAR: p1/p2 are the axis ends. RADIAL: p1 is centre, |p2-p1| the radius. CONICAL: p1 is centre, p1->p2 where the ramp starts (stops are fractions of a turn, clockwise)."""
    @staticmethod
    def geometry(x1: Any = ..., y1: Any = ..., x2: Any = ..., y2: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Move a gradient brush without rebuilding it (cheap; stops unchanged). Optional: transform (mat3). Raises TypeError on any other brush."""
    @staticmethod
    def image(img: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Image brush. Args: img (image). Optional: transform (mat3) for positioning."""
    @staticmethod
    def pattern(c1: Any = ..., c2: Any = ..., index: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Checkerboard pattern brush. Args: c1, c2 (colors), index (0-37) or an 8-element row-bitmask tuple."""
    @staticmethod
    def erase(*args: Any, **kwargs: Any) -> Any:
        """Erase/window brush. No args punches fully-transparent holes (dst-out) with AA edges; pass a color for a translucent window. Use to clear a fresh image()."""
    @staticmethod
    def pixelate(size: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Mosaic the shape area; block size in pixels."""
    @staticmethod
    def blur(radius: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Box-blur the shape area from the target. Args: radius (int)."""
    @staticmethod
    def lighten(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Add amount (0-255) to each channel of the backdrop."""
    @staticmethod
    def darken(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Subtract amount (0-255) from each channel of the backdrop."""
    @staticmethod
    def monochrome(*args: Any, **kwargs: Any) -> Any:
        """Greyscale the shape area (green-biased luminance)."""
    @staticmethod
    def dither(*args: Any, **kwargs: Any) -> Any:
        """Ordered-dither the shape area to a 4-level palette (screen-aligned)."""
    @staticmethod
    def palette_dither(palette: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Ordered-dither the shape area to a restricted palette (list of colours). Args: strength=64."""
    @staticmethod
    def invert(*args: Any, **kwargs: Any) -> Any:
        """Photonegative the shape area."""
    @staticmethod
    def threshold(level: Any = ..., lo: Any = ..., hi: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Two-level luminance threshold: <= level -> colour lo, else hi."""
    @staticmethod
    def saturation(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Saturation: amount>0 boosts, <0 desaturates (-256 = greyscale)."""
    @staticmethod
    def contrast(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Contrast around mid-grey: amount>0 more, <0 less."""
    @staticmethod
    def duotone(shadow: Any = ..., highlight: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Map luminance onto a shadow->highlight two-colour ramp (e.g. sepia)."""
    @staticmethod
    def crt(spacing: Any = ..., darkness: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """CRT tube scanlines: darken every spacing-th row by darkness (0-255)."""
    @staticmethod
    def grid(spacing: Any = ..., darkness: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Gentle pixel grid: darken every spacing-th row and column by darkness (0-255)."""
    @staticmethod
    def vignette(strength: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Darken by distance from the centre (strength 0-255)."""
    @staticmethod
    def noise(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Per-pixel film grain, +/- amount. Optional interval (ms, 0=static)."""
    @staticmethod
    def glitch(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """VHS channel-shift glitch bands; amount sets how many bands."""
    @staticmethod
    def oilpaint(radius: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Oil paint: dominant colour in a radius, eased back by strength=255."""
    @staticmethod
    def phosphor(tint: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """CRT phosphor glow toward tint (e.g. green or amber)."""
    @staticmethod
    def nightvision(*args: Any, **kwargs: Any) -> Any:
        """Night vision: green amplify + grain + edge darkening."""
    @staticmethod
    def chromatic(offset: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Chromatic aberration: shift R left / B right by offset px."""
    LINEAR: Any
    """Gradient type: linear (along the p1->p2 axis)."""
    RADIAL: Any
    """Gradient type: radial (outward from p1)."""
    CONICAL: Any
    """Gradient type: conical (sweeping around p1, from the p1->p2 direction)."""

class text:
    """Text layout utilities: text.scroll()."""
    @staticmethod
    def scroll(text: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Create a scrolling-text update() function.
Args: text (str), font_face=None, font_size=None, target=None, speed=25, gap=None, align="middle".
Returns an update function."""

class RTC:
    @staticmethod
    def datetime(*args: Any, **kwargs: Any) -> Any:
        """Get or set datetime. Returns (year, month, day, hour, minute, second, weekday).
Pass a tuple to set: rtc.datetime((2025, 1, 1, 12, 0, 0, 2))."""
    @staticmethod
    def localtime_to_rtc(*args: Any, **kwargs: Any) -> Any:
        """Write current system time to the hardware RTC chip."""
    @staticmethod
    def rtc_to_localtime(*args: Any, **kwargs: Any) -> Any:
        """Read the hardware RTC and set the system clock."""
    @staticmethod
    def time_from_ntp(*args: Any, **kwargs: Any) -> Any:
        """Fetch current time via NTP and sync to RTC. Requires network."""
    @staticmethod
    def set_timer(ticks: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Start a countdown timer. Args: ticks (int), enable_interrupt=True."""
    @staticmethod
    def timer_elapsed(*args: Any, **kwargs: Any) -> Any:
        """True if the timer has elapsed. Clears the timer flag."""
    @staticmethod
    def set_alarm(arg1: Any = ..., arg2: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Set a relative wake alarm. Args: hours=0, minutes=0, seconds=0 (relative to now)."""
    @staticmethod
    def clear_alarm(*args: Any, **kwargs: Any) -> Any:
        """Cancel any active alarm and clear interrupt flags."""
    @staticmethod
    def alarm_status(*args: Any, **kwargs: Any) -> Any:
        """True if the alarm has fired (bool)."""

rtc: RTC
"""Real-time clock: get/set datetime, alarms, countdown timers."""

loop: run
"""Current animation loop context (None outside a loop). Provides loop.ticks and loop.progress."""

class vec2:
    """2D vector / point. Fields: .x, .y
Usage: pos = vec2(80, 60)"""
    def __init__(self, x: Any = ..., y: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...
    def __add__(self, other: Any) -> Any: ...
    def __sub__(self, other: Any) -> Any: ...
    def __mul__(self, other: Any) -> Any: ...
    def __truediv__(self, other: Any) -> Any: ...
    x: Any
    """X component (float)."""
    y: Any
    """Y component (float)."""
    @staticmethod
    def length(*args: Any, **kwargs: Any) -> Any:
        """Magnitude (Euclidean length) of this vector."""
    @staticmethod
    def length_squared(*args: Any, **kwargs: Any) -> Any:
        """Squared magnitude (faster than length() - no square root)."""
    @staticmethod
    def normalized(*args: Any, **kwargs: Any) -> Any:
        """Return a unit vector in the same direction."""
    @staticmethod
    def perpendicular(*args: Any, **kwargs: Any) -> Any:
        """Return a vector perpendicular to this one (rotated 90 deg)."""
    @staticmethod
    def abs(*args: Any, **kwargs: Any) -> Any:
        """Return component-wise absolute value."""
    @staticmethod
    def dot(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Dot product with another vec2."""
    @staticmethod
    def cross(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Cross product (scalar z-component) with another vec2."""
    @staticmethod
    def distance(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Euclidean distance to another vec2."""
    @staticmethod
    def distance_squared(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Squared distance to another vec2 (faster than distance())."""
    @staticmethod
    def angle(*args: Any, **kwargs: Any) -> Any:
        """Angle of this vector in radians (atan2(y, x))."""
    @staticmethod
    def angle_to(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Angle from this vector to another, in radians."""
    @staticmethod
    def rotated(angle: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Return this vector rotated by angle (radians)."""
    @staticmethod
    def lerp(other: Any = ..., t: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Linear interpolation toward other. t=0 returns self, t=1 returns other."""
    @staticmethod
    def reflect(normal: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Reflect this vector around the given normal vec2."""
    @staticmethod
    def clamp_length(max_length: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Return this vector clamped to at most max_length magnitude."""
    @staticmethod
    def transform(matrix: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Apply a mat3 transformation to this vector, in place."""

class rect:
    """Rectangle. Fields: .x, .y, .w, .h (and .r, .b edges)
Usage: bounds = rect(0, 0, 160, 120)"""
    def __init__(self, x: Any = ..., y: Any = ..., w: Any = ..., h: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...
    x: Any
    """Left edge (float). Alias: l."""
    y: Any
    """Top edge (float). Alias: t."""
    w: Any
    """Width (float)."""
    h: Any
    """Height (float)."""
    l: Any
    """Left edge (alias of x)."""
    t: Any
    """Top edge (alias of y)."""
    r: Any
    """Right edge (x + w)."""
    b: Any
    """Bottom edge (y + h)."""
    @staticmethod
    def deflate(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Shrink by amount on each side, in place. Returns self. deflate(a) or deflate(x, y)."""
    @staticmethod
    def inflate(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Grow by amount on each side, in place. Returns self. inflate(a) or inflate(x, y)."""
    @staticmethod
    def intersection(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Return the intersection of this rect with another. Empty rect if they do not overlap."""
    @staticmethod
    def intersects(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """True if this rect overlaps with other (bool)."""
    @staticmethod
    def contains(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """True if this rect fully contains another rect or a point (vec2)."""
    @staticmethod
    def empty(*args: Any, **kwargs: Any) -> Any:
        """True if this rect has zero area."""
    @staticmethod
    def offset(p: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Shift by (x, y), in place. Returns self. Also accepts a single vec2."""

class image:
    """RGBA pixel buffer. Not zeroed on creation. Also a namespace: image.load(file), image.OFF / X2 / X4, image.NEAREST / BILINEAR / BICUBIC."""
    def __init__(self, width: Any = ..., height: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...
    def __buffer__(self, flags: int, /) -> memoryview: ...
    @staticmethod
    def load(path_or_bytes: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Load a PNG/JPEG/GIF from a path or buffer. Returns an image, or an indexed_image when palettised. Optional width, height decode straight to that size (PNG/JPEG only)."""
    @staticmethod
    def qr(text: Any, ecc: Any = ..., border: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Encode text as a QR code: a two-colour palette image, one pixel per module, with a border-module quiet zone. Scale it up when blitting rather than here. Args: text, ecc=image.QR_MEDIUM, border=4. Raises ValueError if the text is too long."""
    @staticmethod
    def load_into(path_or_bytes: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Load a PNG/JPEG into this buffer in place (no allocation)."""
    @staticmethod
    def window(area: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Sub-image view (shares pixels). Args: a rect, or x, y, w, h."""
    @staticmethod
    def spritesheet(cols: Any = ..., rows: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """A cols x rows grid over this image, as a spritesheet. Optional 3rd arg: per-frame timings."""
    @staticmethod
    def sprite(x: Any = ..., y: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """The spritesheet cell at grid (x, y) as a sub-image view."""
    width: Any
    """Width in pixels (read-only)."""
    height: Any
    """Height in pixels (read-only)."""
    raw: Any
    """Framebuffer as a bytearray view (by reference). R, G, B, A per pixel, premultiplied."""
    stride: Any
    """Bytes from one row of raw to the next. Index raw as y * stride + x * 4."""
    pen: Any
    """Current fill brush/color."""
    font: Any
    """Current font (vector_font or pixel_font)."""
    clip: Any
    """Clip rect (rect). Assign to restrict drawing (shapes only)."""
    alpha: Any
    """Global layer alpha 0-255. Read from the source side of a blit."""
    cursor: Any
    """Text caret (vec2)."""
    antialias: Any
    """Anti-aliasing mode: image.OFF, image.X2, or image.X4."""
    fill_rule: Any
    """Winding fill rule: image.EVEN_ODD (default) or image.NON_ZERO."""
    has_palette: Any
    """True if this image is palettised (read-only)."""
    palette_size: Any
    """Entries in the colour table, 0 if not palettised (read-only)."""
    palette: Any
    """The colour table as a mutable sequence, or None when not palettised."""
    @staticmethod
    def clear(*args: Any, **kwargs: Any) -> Any:
        """Fill the whole image with the current pen."""
    @staticmethod
    def rectangle(rect: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Filled rectangle. Args: a rect, or x, y, w, h."""
    @staticmethod
    def hspan(x: Any = ..., y: Any = ..., w: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Horizontal 1px-tall run in the current pen (fast path)."""
    @staticmethod
    def vspan(x: Any = ..., y: Any = ..., h: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Vertical 1px-wide run in the current pen (fast path)."""
    @staticmethod
    def line(a: Any = ..., b: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Line between two points (vec2)."""
    @staticmethod
    def circle(c: Any = ..., r: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Filled circle at centre c (vec2) with radius r."""
    @staticmethod
    def triangle(a: Any = ..., b: Any = ..., c: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Filled triangle from three points (vec2)."""
    @staticmethod
    def get(p: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Read the pixel colour at p (vec2). Returns a color."""
    @staticmethod
    def put(p: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Set the pixel at p (vec2) to the current pen."""
    @staticmethod
    def shape(s: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Draw a shape (or a list of shapes) with the current pen."""
    @staticmethod
    def shapes(entries: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Batched shape draw. Each entry is a shape or (shape, brush/color)."""
    @staticmethod
    def text(text: Any, at: Any = ..., font_size: Any = ..., align: Any = ..., overflow: Any = ..., line_height: Any = ..., word_spacing: Any = ..., transform: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Draw text with the current font; returns the drawn bounding rect. at: vec2 for one run, rect for word-wrap, or omit to continue at the cursor. Kwargs: font_size, align, overflow, line_height, word_spacing, transform (a mat3 applied to the glyphs after layout)."""
    @staticmethod
    def measure_text(text: Any, at: Any = ..., font_size: Any = ..., line_height: Any = ..., word_spacing: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Measure text in the current font. Returns (width, height)."""
    @overload
    @staticmethod
    def blit(src: Any, point: Any, *args: Any, **kwargs: Any) -> Any:
        """Blit another image. Forms: blit(src, point), blit(src, dst_rect[, filter]), blit(src, src_rect, dst_rect[, filter])."""
    @overload
    @staticmethod
    def blit(src: Any, dst_rect: Any, filter: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Blit another image. Forms: blit(src, point), blit(src, dst_rect[, filter]), blit(src, src_rect, dst_rect[, filter])."""
    @overload
    @staticmethod
    def blit(src: Any, src_rect: Any, dst_rect: Any, filter: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Blit another image. Forms: blit(src, point), blit(src, dst_rect[, filter]), blit(src, src_rect, dst_rect[, filter])."""
    @staticmethod
    def blit_hspan(src: Any = ..., p: Any = ..., len: Any = ..., uv0: Any = ..., uv1: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Blit a horizontal texture span (advanced)."""
    @staticmethod
    def blit_vspan(src: Any = ..., p: Any = ..., len: Any = ..., uv0: Any = ..., uv1: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Blit a vertical texture span (advanced)."""
    @staticmethod
    def batch(commands: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Run a list of (method, *args) draw commands in one C loop."""
    @staticmethod
    def add_glyph(arg1: Any = ..., fn: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Register an inline glyph renderer for text() markup."""
    @staticmethod
    def blur(radius: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Box-blur the whole image in place. Optional strength=1.0."""
    @staticmethod
    def bloom(*args: Any, **kwargs: Any) -> Any:
        """Soft halo around bright pixels. Args: threshold=180, intensity=150, radius=4.0, strength=1.0."""
    @staticmethod
    def edgeglow(*args: Any, **kwargs: Any) -> Any:
        """Glowing coloured Sobel edges on black. Args: strength=220."""
    @staticmethod
    def wave(*args: Any, **kwargs: Any) -> Any:
        """Animated sine warp. Args: horizontal=4, vertical=4, strength=1.0, bilinear=False."""
    @staticmethod
    def zoom(*args: Any, **kwargs: Any) -> Any:
        """Radial zoom blur from the centre. Args: strength=200."""
    @staticmethod
    def dither(*args: Any, **kwargs: Any) -> Any:
        """Ordered-dither the whole image in place."""
    @staticmethod
    def onebit(*args: Any, **kwargs: Any) -> Any:
        """Convert to 1-bit black/white in place."""
    @staticmethod
    def monochrome(*args: Any, **kwargs: Any) -> Any:
        """Convert to monochrome in place."""
    @staticmethod
    def invert(*args: Any, **kwargs: Any) -> Any:
        """Photonegative the whole image in place."""
    @staticmethod
    def threshold(level: Any = ..., lo: Any = ..., hi: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Two-level luminance threshold to colours lo/hi."""
    @staticmethod
    def saturation(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Adjust saturation (amount>0 boosts, -256 = greyscale)."""
    @staticmethod
    def contrast(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Adjust contrast around mid-grey (amount>0 more)."""
    @staticmethod
    def duotone(shadow: Any = ..., highlight: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Map luminance onto a shadow->highlight ramp."""
    @staticmethod
    def crt(spacing: Any = ..., darkness: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """CRT tube scanlines. Optional strength=1.0."""
    @staticmethod
    def grid(spacing: Any = ..., darkness: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Gentle pixel grid. Optional strength=1.0."""
    @staticmethod
    def vignette(strength: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Darken by distance from the image centre."""
    @staticmethod
    def gameboy(*args: Any, **kwargs: Any) -> Any:
        """Map the whole image to the 4 Game Boy greens."""
    @staticmethod
    def noise(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Per-pixel film grain. Args: interval=0 (ms), strength=1.0."""
    @staticmethod
    def glitch(amount: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """VHS channel-shift glitch bands. Optional strength=1.0."""
    @staticmethod
    def oilpaint(radius: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Oil paint: dominant colour in a radius, eased back by strength=255."""
    @staticmethod
    def cga(*args: Any, **kwargs: Any) -> Any:
        """CGA 4-colour palette."""
    @staticmethod
    def palette_dither(palette: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Map to a restricted palette (list of colours). Args: strength=64."""
    @staticmethod
    def phosphor(tint: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """CRT phosphor glow toward tint."""
    @staticmethod
    def synthwave(*args: Any, **kwargs: Any) -> Any:
        """Synthwave: neon palette dither with a bloom glow."""
    @staticmethod
    def c64(*args: Any, **kwargs: Any) -> Any:
        """Commodore 64 16-colour palette."""
    @staticmethod
    def nightvision(*args: Any, **kwargs: Any) -> Any:
        """Green amplify + grain + edge darkening."""
    @staticmethod
    def chromatic(offset: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Chromatic aberration RGB split. Optional strength=1.0."""
    OFF: Any
    """Anti-aliasing off."""
    X2: Any
    """2x anti-aliasing supersample."""
    X4: Any
    """4x anti-aliasing supersample."""
    EVEN_ODD: Any
    """Fill rule: even-odd winding (holes in overlapping paths)."""
    NON_ZERO: Any
    """Fill rule: non-zero winding."""
    NEAREST: Any
    """Texture filter: nearest-neighbour (pixelated, fastest)."""
    BILINEAR: Any
    """Texture filter: bilinear interpolation (smooth)."""
    BICUBIC: Any
    """Texture filter: bicubic interpolation (highest quality, slowest)."""
    LEFT: Any
    """Text align: left (horizontal)."""
    CENTER: Any
    """Text align: centre (either axis)."""
    RIGHT: Any
    """Text align: right (horizontal)."""
    TOP: Any
    """Text align: top (vertical)."""
    MIDDLE: Any
    """Text align: middle (vertical)."""
    BOTTOM: Any
    """Text align: bottom (vertical)."""
    CLIP: Any
    """Text overflow: clip to bounds."""
    ELLIPSES: Any
    """Text overflow: truncate with an ellipsis."""
    QR_LOW: Any
    """QR error correction: recovers ~7%."""
    QR_MEDIUM: Any
    """QR error correction: recovers ~15% (image.qr default)."""
    QR_QUARTILE: Any
    """QR error correction: recovers ~25%."""
    QR_HIGH: Any
    """QR error correction: recovers ~30%."""

class mat3:
    """2D affine transform (3x3).
Methods: .rotate(deg), .rotate_radians(rad), .translate(x, y), .scale(x, y), .multiply(other), .inverse(); mat3.trs(t, deg, scale).
Used with shape.transform, brush.gradient(..., transform=) and vec2.transform()."""
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        ...
    def __mul__(self, other: Any) -> Any: ...
    @staticmethod
    def trs(t: Any = ..., degrees: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Translate, rotate and scale in one step (one allocation). Args: t (vec2), degrees, scale=1.0. Static."""
    @staticmethod
    def rotate(degrees: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Rotate by degrees. Modifies and returns this transform."""
    @staticmethod
    def rotate_radians(radians: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Rotate by radians. Modifies and returns this transform."""
    @staticmethod
    def translate(p: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Translate by (x, y). Also accepts a single vec2. Modifies and returns this transform."""
    @staticmethod
    def scale(x: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Scale by (x, y). Pass one value to scale uniformly. Modifies and returns this transform."""
    @staticmethod
    def multiply(other: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Multiply this transform by another. Modifies and returns this transform."""
    @staticmethod
    def inverse(*args: Any, **kwargs: Any) -> Any:
        """Return the inverse as a new transform, leaving this one unchanged."""

class font:
    """Vector (.af) / pixel (.ppf) font. Load with font.load(path). ROM fonts as attributes (font.sins, font.lexend, ...)."""
    @staticmethod
    def load(arg1: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Load a font from a path (sniffed by extension). Returns a vector_font (.af) or pixel_font (.ppf)."""
    sins: Any
    """ROM pixel font: sins (default system font)."""
    absolute: Any
    """ROM pixel font: absolute."""
    ark: Any
    """ROM pixel font: ark."""
    awesome: Any
    """ROM pixel font: awesome."""
    bacteria: Any
    """ROM pixel font: bacteria."""
    compass: Any
    """ROM pixel font: compass."""
    corset: Any
    """ROM pixel font: corset."""
    curse: Any
    """ROM pixel font: curse."""
    desert: Any
    """ROM pixel font: desert."""
    fear: Any
    """ROM pixel font: fear."""
    futile: Any
    """ROM pixel font: futile."""
    holotype: Any
    """ROM pixel font: holotype."""
    hungry: Any
    """ROM pixel font: hungry."""
    ignore: Any
    """ROM pixel font: ignore."""
    kobold: Any
    """ROM pixel font: kobold."""
    lookout: Any
    """ROM pixel font: lookout."""
    loser: Any
    """ROM pixel font: loser."""
    manticore: Any
    """ROM pixel font: manticore."""
    match: Any
    """ROM pixel font: match."""
    memo: Any
    """ROM pixel font: memo."""
    more: Any
    """ROM pixel font: more."""
    nope: Any
    """ROM pixel font: nope."""
    outflank: Any
    """ROM pixel font: outflank."""
    saga: Any
    """ROM pixel font: saga."""
    salty: Any
    """ROM pixel font: salty."""
    smart: Any
    """ROM pixel font: smart."""
    teatime: Any
    """ROM pixel font: teatime."""
    torch: Any
    """ROM pixel font: torch."""
    troll: Any
    """ROM pixel font: troll."""
    unfair: Any
    """ROM pixel font: unfair."""
    vest: Any
    """ROM pixel font: vest."""
    winds: Any
    """ROM pixel font: winds."""
    yesterday: Any
    """ROM pixel font: yesterday."""
    yolk: Any
    """ROM pixel font: yolk."""
    ziplock: Any
    """ROM pixel font: ziplock."""
    badge_symbols: Any
    """ROM vector font: Badgeware icons."""
    cherry_bomb: Any
    """ROM vector font: Cherry Bomb One."""
    dseg7: Any
    """ROM vector font: DSEG7 seven-segment digits."""
    dynapuff: Any
    """ROM vector font: DynaPuff."""
    indie_flower: Any
    """ROM vector font: Indie Flower."""
    lexend: Any
    """ROM vector font: Lexend."""
    material_symbols: Any
    """ROM vector font: Material Symbols icons."""
    mona_sans: Any
    """ROM vector font: Mona Sans."""
    permanent_marker: Any
    """ROM vector font: Permanent Marker."""
    phosphor: Any
    """ROM vector font: Phosphor icons."""
    tilt_neon: Any
    """ROM vector font: Tilt Neon."""

class run:
    """Run an animation loop. Use as a decorator @run or call run(fn). Optional: run(duration=ms).
The update() function is called every frame; return a value to exit."""
    def __init__(self, update: Any, duration: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...
    ticks: Any
    """Milliseconds elapsed since this loop started."""
    progress: Any
    """Loop progress 0.0-1.0 (only meaningful when duration was set)."""
    result: Any
    """Return value from the update function (set when the loop exits)."""
    duration: Any
    """Total loop duration in ms (or None for infinite)."""

class tween:
    """Interpolate between two values (float, vec2, rect or mat3) shaped by an easing curve.
tween(start, end, duration=1.0, easing=tween.LINEAR). Read with .at(t), or self-time with .start()/.now/.done."""
    def __init__(self, start: Any, end: Any, duration: Any = ..., easing: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...
    @staticmethod
    def at(t: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Value at progress t (0..1, or elapsed seconds if a duration was set). Clamps; returns the endpoint type."""
    @staticmethod
    def start(*args: Any, **kwargs: Any) -> Any:
        """Start (or restart) self-timing from the current clock; returns self. Optional t for an explicit clock value."""
    @staticmethod
    def stop(*args: Any, **kwargs: Any) -> Any:
        """Stop self-timing. elapsed holds at 0 and done reads False until the next start()."""
    from_: Any
    """Start endpoint (read-only)."""
    to: Any
    """End endpoint (read-only)."""
    duration: Any
    """Duration (read-only; 1.0 = normalised 0..1)."""
    elapsed: Any
    """Time since start(), in the same unit as duration (0 before the first)."""
    now: Any
    """Value at the current clock time; needs start()."""
    done: Any
    """True once duration has elapsed since start()."""
    running: Any
    """True between start() and stop()."""
    LINEAR: Any
    """Constant rate."""
    QUAD_IN: Any
    """Quadratic ease-in."""
    QUAD_OUT: Any
    """Quadratic ease-out."""
    QUAD_INOUT: Any
    """Quadratic ease-in-out."""
    CUBIC_IN: Any
    """Cubic ease-in."""
    CUBIC_OUT: Any
    """Cubic ease-out."""
    CUBIC_INOUT: Any
    """Cubic ease-in-out."""
    QUART_IN: Any
    """Quartic ease-in."""
    QUART_OUT: Any
    """Quartic ease-out."""
    QUART_INOUT: Any
    """Quartic ease-in-out."""
    QUINT_IN: Any
    """Quintic ease-in."""
    QUINT_OUT: Any
    """Quintic ease-out."""
    QUINT_INOUT: Any
    """Quintic ease-in-out."""
    SINE_IN: Any
    """Sine ease-in."""
    SINE_OUT: Any
    """Sine ease-out."""
    SINE_INOUT: Any
    """Sine ease-in-out."""
    EXPO_IN: Any
    """Exponential ease-in."""
    EXPO_OUT: Any
    """Exponential ease-out."""
    EXPO_INOUT: Any
    """Exponential ease-in-out."""
    CIRC_IN: Any
    """Circular ease-in."""
    CIRC_OUT: Any
    """Circular ease-out."""
    CIRC_INOUT: Any
    """Circular ease-in-out."""
    BACK_IN: Any
    """Back ease-in (overshoots the start)."""
    BACK_OUT: Any
    """Back ease-out (overshoots the end)."""
    BACK_INOUT: Any
    """Back ease-in-out (overshoots both ends)."""
    ELASTIC_IN: Any
    """Elastic ease-in (overshoots)."""
    ELASTIC_OUT: Any
    """Elastic ease-out (overshoots)."""
    ELASTIC_INOUT: Any
    """Elastic ease-in-out (overshoots)."""
    BOUNCE_IN: Any
    """Bounce ease-in."""
    BOUNCE_OUT: Any
    """Bounce ease-out."""
    BOUNCE_INOUT: Any
    """Bounce ease-in-out."""

class spritesheet:
    """A grid over an image, returned by image.spritesheet(cols, rows). Carves cells and optionally times them.
Methods: .sprite(x, y), .frame(n), .at(ms), .range(...)."""
    cols: Any
    """Grid columns (read-only)."""
    rows: Any
    """Grid rows (read-only)."""
    frames: Any
    """How many cells this sheet range covers (read-only, >= 1)."""
    duration: Any
    """One pass through the range in ms (read-only), or 0 when untimed (an atlas)."""
    loop: Any
    """Whether the sequence wraps (default True). A one-shot holds on its last frame."""
    direction: Any
    """How a rectangular range is walked: spritesheet.ROWS or COLUMNS."""
    source: Any
    """The image these cells are carved from (read-only)."""
    elapsed: Any
    """Milliseconds since start(), or 0 before the first (read-only)."""
    now: Any
    """The cell at the current clock time, as a sub-image view; needs start()."""
    done: Any
    """True once a non-looping sequence has run out since start() (read-only)."""
    running: Any
    """True between start() and stop() (read-only)."""
    @staticmethod
    def sprite(x: Any = ..., y: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """The cell at grid (x, y) as a sub-image view. Grid-absolute (same on a narrowed range)."""
    @staticmethod
    def frame(index: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """The cell at a position in this sheet sequence (range-relative). Clamps."""
    @staticmethod
    def range(origin: Any = ..., dest: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """A new sheet over the same pixels, covering the inclusive cell range origin..dest (vec2). Kwargs: interval, loop, direction. Given backwards, plays backwards."""
    @staticmethod
    def interval(ms: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """interval() reads timings as a tuple (one per frame); interval(ms) sets a uniform rate; interval(sequence) sets one value per frame."""
    @staticmethod
    def index(ms: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Which frame covers ms, honouring per-frame timings. Wraps while looping. No allocation."""
    @staticmethod
    def at(ms: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """The cell covering ms into the sequence, as a sub-image view. Wraps; a free-running clock goes straight in."""
    @staticmethod
    def start(*args: Any, **kwargs: Any) -> Any:
        """Start (or restart) self-timing from the current clock; returns self. Optional t for an explicit clock value."""
    @staticmethod
    def stop(*args: Any, **kwargs: Any) -> Any:
        """Stop self-timing. elapsed holds at 0 and done reads False until the next start()."""
    ROWS: Any
    """Walk a rectangular range along each row in turn (default)."""
    COLUMNS: Any
    """Walk a rectangular range down each column in turn."""

class indexed_image:
    """A palettised (1 byte/pixel) image, returned by image.load() for a GIF or indexed PNG. A blit source, never a render target; its .palette stays writable."""
    width: Any
    """Width in pixels (read-only)."""
    height: Any
    """Height in pixels (read-only)."""
    raw: Any
    """Pixels as a bytearray view (read-only). One byte per pixel, each a palette index."""
    stride: Any
    """Bytes from one row of raw to the next. Index raw as y * stride + x."""
    alpha: Any
    """Layer alpha 0-255. Read from the source side of a blit, so set it before blitting."""
    has_palette: Any
    """Always True (read-only)."""
    palette_size: Any
    """Entries in the colour table (read-only)."""
    palette: Any
    """The colour table as a mutable sequence. Writing one entry recolours every pixel indexing it."""
    @staticmethod
    def window(area: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Sub-image view (shares pixels and palette). Args: a rect, or x, y, w, h."""
    @staticmethod
    def spritesheet(cols: Any = ..., rows: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """A cols x rows grid over this image, as a spritesheet. Omit the grid to use the one a loaded GIF carries."""
    @staticmethod
    def sprite(x: Any = ..., y: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """The spritesheet cell at grid (x, y) as a sub-image view (shares pixels and palette)."""
    @staticmethod
    def get(p: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Read the pixel colour at p (vec2), resolved through the palette."""

class pixel_font:
    """A bitmap font (.ppf), rendered at integer scales. Produced by font.load(). Fields: .height, .name."""
    height: Any
    """Glyph cell height in pixels (read-only)."""
    name: Any
    """Font name (read-only)."""

class vector_font:
    """A scalable vector font (.af), drawn at a point size. Produced by font.load()."""

class State:
    """Persistent JSON state (saved to /state/{app}.json).
Static methods: State.save(app, data), State.load(app, defaults), State.modify(app, data), State.delete(app)."""
    @staticmethod
    def save(app: Any = ..., data: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Save a dict to /state/{app}.json."""
    @staticmethod
    def load(app: Any = ..., defaults: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Load state, updating defaults dict in-place. Returns True if a saved file was found."""
    @staticmethod
    def modify(app: Any = ..., data: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Merge data dict into existing saved state and re-save."""
    @staticmethod
    def delete(app: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Delete /state/{app}.json."""

class algorithm:
    """Geometry algorithms.
algorithm.clip_line(p1, p2, rect) - clip a line to a rect (mutates p1/p2).
algorithm.dda(origin, angle, depth) - ray march on a grid.
algorithm.raycast(...) - 2D raycaster."""
    @staticmethod
    def clip_line(p1: Any = ..., p2: Any = ..., bounds: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Clip a line segment to a rect, updating p1/p2 (vec2) in place. Returns False if entirely outside."""
    @staticmethod
    def dda(origin: Any = ..., angle: Any = ..., depth: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Ray-march a tile grid (DDA). Args: origin (vec2), angle (radians), depth (max tiles).
Returns a list of (point, cell, edge, offset, distance) hit tuples up to depth."""
    @staticmethod
    def raycast(origin: Any = ..., angle: Any = ..., fov: Any = ..., rays: Any = ..., max_dist: Any = ..., map: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """2D raycaster over a byte tilemap. Args: origin (vec2), angle (radians), fov (radians), rays (int), max_dist, map (bytearray), width, height, screen_width.
Returns one hit-list per ray."""

def clamp(v: Any = ..., vmin: Any = ..., vmax: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Clamp v between vmin and vmax. Returns a number."""

def rnd(v1: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Random integer 0..v1 (inclusive), or rnd(v1, v2) for v1..v2."""

def frnd(v1: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Random float 0.0..v1, or frnd(v1, v2) for v1..v2."""

def launch(path: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Launch an app module at the given path. Calls on_exit() if defined."""

def reset(*args: Any, **kwargs: Any) -> Any:
    """Soft-reset the badge (machine.reset())."""

def fatal_error(arg1: Any = ..., error: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Show a fatal error overlay (switches to HIRES). Args: title (str), error (str or Exception)."""

def file_exists(path: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Returns True if the path exists."""

def is_dir(path: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Returns True if the path is a directory."""

def free(*args: Any, **kwargs: Any) -> Any:
    """Print free heap memory in KB (with delta). Calls gc.collect() first."""

def add_glyph(arg1: Any = ..., fn: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Register an inline glyph renderer for text() markup ([name] / [name:a,b]). fn(image, params, measure). Pass fn=None to remove."""

def add_sprite(arg1: Any = ..., img: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Register a named sprite for the [sprite:name] text() markup renderer."""

def wait_for_button_or_alarm(arg1: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Block until a button is pressed or the RTC alarm fires. Sleeps the badge after timeout ms on battery. Pass timeout=None to wait forever."""
