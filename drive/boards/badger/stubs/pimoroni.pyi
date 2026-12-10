"""Badgeware pimoroni module, from badgeware-ide 7c0014a simulator/completions.js."""

from typing import Any, overload

class Button:
    """Debounced button with repeat/hold. Button(button, invert=True, repeat_time=200, hold_time=1000).
Methods: .read(), .raw(); property .is_pressed."""
    def __init__(self, pin: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

class RGBLED:
    """PWM RGB LED. RGBLED(r, g, b, invert=True). Method: .set_rgb(r, g, b) with 0-255 channels."""
    def __init__(self, arg1: Any = ..., arg2: Any = ..., arg3: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

class PWMLED:
    """Single brightness-controlled LED. PWMLED(pin, invert=False).
Methods: .brightness(0.0-1.0), .on(), .off(), .toggle()."""
    def __init__(self, pin: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

class Analog:
    """Analog input. Analog(pin, amplifier_gain=1, resistor=0, offset=0).
Methods: .read_voltage(), .read_current()."""
    def __init__(self, pin: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

class AnalogMux:
    """Analog multiplexer. AnalogMux(addr0, addr1=None, addr2=None, en=None, muxed_pin=None).
Methods: .select(addr), .read(), .configure_pull(addr, pull), .disable()."""
    def __init__(self, addr0: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

class Buzzer:
    """Piezo buzzer. Method: .set_tone(freq, duty=0.5)."""
    def __init__(self, pin: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

class PID:
    """PID controller. Set .setpoint, then call .calculate(value, value_change=None)."""
    def __init__(self, kp: Any = ..., ki: Any = ..., kd: Any = ..., sample_rate: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

class ShiftRegister:
    """Shift register reader. Methods: .read(), .is_set(mask); iterable/indexable for individual bits."""
    def __init__(self, clk: Any = ..., lat: Any = ..., dat: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...

NORMAL_DIR: Any
"""Motor/encoder direction: normal (0x00)."""

REVERSED_DIR: Any
"""Motor/encoder direction: reversed (0x01)."""
