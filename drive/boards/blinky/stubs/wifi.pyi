"""Badgeware wifi module, from badgeware-ide 7c0014a simulator/completions.js."""

from typing import Any, overload

def connect(*args: Any, **kwargs: Any) -> Any:
    """Start connecting, then call each frame to advance it. Returns True once connected.
Args: ssid=None, psk=None, timeout=60, retries=5. With no ssid or psk, uses the details from Config (secrets.py)."""

def disconnect(*args: Any, **kwargs: Any) -> Any:
    """Disconnect from the network."""

def status(*args: Any, **kwargs: Any) -> Any:
    """Return (status_code, status_text)."""

def get_status(index: Any = ..., *args: Any, **kwargs: Any) -> Any:
    """Human-readable text for a status code."""

def is_connected(*args: Any, **kwargs: Any) -> Any:
    """True if currently connected (bool)."""

def ip(*args: Any, **kwargs: Any) -> Any:
    """Current IPv4 address (str) or None."""

def ipv4(*args: Any, **kwargs: Any) -> Any:
    """Current IPv4 address (str) or None."""

def ipv6(*args: Any, **kwargs: Any) -> Any:
    """Current IPv6 address (str) or None."""

def subnet(*args: Any, **kwargs: Any) -> Any:
    """Subnet mask (str) or None."""

def gateway(*args: Any, **kwargs: Any) -> Any:
    """Gateway address (str) or None."""

def nameserver(*args: Any, **kwargs: Any) -> Any:
    """DNS server address (str) or None."""
