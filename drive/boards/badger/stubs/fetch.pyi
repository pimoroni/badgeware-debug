"""Badgeware fetch module, from badgeware-ide 7c0014a simulator/completions.js."""

from typing import Any, overload

class url:
    """Fetch a URL, connecting WiFi if needed. url(url, every=None, headers=None, debug=False).
True on the frame a fresh response arrives, so `if feed:` each frame. every=seconds repeats the fetch. Errors are kept in .error rather than raised."""
    def __init__(self, url: Any, every: Any = ..., headers: Any = ..., debug: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...
    done: Any
    """Advance the fetch; True on the frame a fresh response arrives. Same as `if feed:`."""
    @staticmethod
    def to(arg1: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Save the response to a file instead of memory, for large downloads. Returns the url, so it can be chained: fetch.url(...).to("/cache.json")."""
    @staticmethod
    def json(*args: Any, **kwargs: Any) -> Any:
        """Parse the response as JSON. None for an empty response, such as a poll with nothing new."""
    @staticmethod
    def json_lines(*args: Any, **kwargs: Any) -> Any:
        """Parse a JSON Lines response (one JSON value per line, as ntfy sends) into a list. Empty for an empty response."""
    @staticmethod
    def data(*args: Any, **kwargs: Any) -> Any:
        """The response as text (str). Not for responses saved with .to(); read .path instead."""
    path: Any
    """Where a .to() download was saved, or None."""
    state: Any
    """Short text to show while fetching: WiFi status, "Fetching", "Done" or "Error: ..."."""
    error: Any
    """The last error (an exception), or None after a successful fetch."""

class AsyncFetch:
    """Async fetcher. AsyncFetch(host, port=None, use_tls=True, debug=False).
Call .fetch(path) then poll .update() until it returns AsyncFetch.DONE."""
    def __init__(self, host: Any = ..., *args: Any, **kwargs: Any) -> None:
        ...
    @staticmethod
    def fetch(path: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Start a fetch. Args: path (relative), file=None, interval=None, headers=None, data=None, method=None, blocking=False."""
    @staticmethod
    def update(*args: Any, **kwargs: Any) -> Any:
        """Advance the fetch. Returns the current status; compare to AsyncFetch.DONE."""
    @staticmethod
    def finish(*args: Any, **kwargs: Any) -> Any:
        """Block (yielding to the event loop) until the fetch is DONE."""
    @staticmethod
    def to_json(*args: Any, **kwargs: Any) -> Any:
        """Parse the fetched stream as JSON."""
    @staticmethod
    def on_complete(handler: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Register a completion callback handler(fetch)."""
    @staticmethod
    def on_error(handler: Any = ..., *args: Any, **kwargs: Any) -> Any:
        """Register an error callback handler(fetch)."""
    status: Any
    """Current status: AsyncFetch.IDLE / FETCHING / DONE / ERROR."""
    duration: Any
    """Milliseconds since the last update."""
    source: Any
    """The requested path."""
    destination: Any
    """Target file path, or None for a stream."""
    http_status: Any
    """HTTP response status code."""
    http_response_headers: Any
    """Dict of response headers."""
    stream: Any
    """A readable stream over the fetched content."""
    body: Any
    """The response bytes (memoryview), without a copy."""
    @staticmethod
    def reset(*args: Any, **kwargs: Any) -> Any:
        """Drop any pending fetch and its connection."""
    IDLE: Any
    """Status: idle (0)."""
    FETCHING: Any
    """Status: fetching (1)."""
    DONE: Any
    """Status: done (2)."""
    ERROR: Any
    """Status: error (3)."""

class HTTPException:
    """Raised on HTTP errors during a fetch."""
