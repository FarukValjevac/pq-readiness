"""Colors and symbols for the terminal, the same as stackexpiry's.

Styling is on only when the stream is a terminal, `NO_COLOR` is unset or empty and `--no-color` was not given; a pipe,
a file or CI gets exactly the plain text.
"""

from __future__ import annotations

import os
import sys
from typing import TextIO

CODES = {
    "bold": "1",
    "dim": "2",
    "critical": "1;31",
    "high": "1;31",
    "medium": "33",
    "low": "36",
    "ok": "32",
}
SYMBOLS = {"action": "✗", "warning": "!", "ok": "✓"}

plain = False  # set by --no-color
_windows_ready: bool | None = None


def enabled(stream: TextIO | None = None) -> bool:
    """Whether `stream` (default: stdout) may get colors and symbols."""
    stream = stream or sys.stdout
    if plain or os.environ.get("NO_COLOR"):
        return False
    isatty = getattr(stream, "isatty", None)
    return bool(isatty and isatty()) and _windows_terminal()


def color(text: str, kind: str, stream: TextIO | None = None) -> str:
    """`text` in the color for `kind` (a severity, `ok`, `bold` or `dim`), or unchanged when styling is off."""
    return f"\033[{CODES[kind]}m{text}\033[0m" if enabled(stream) else text


def symbol(kind: str, stream: TextIO | None = None) -> str:
    """`✗ `, `! ` or `✓ ` to put before a word, or nothing when styling is off."""
    return f"{SYMBOLS[kind]} " if enabled(stream) else ""


def _windows_terminal() -> bool:
    """On Windows, switch on escape codes in the console once; stay plain if that fails."""
    global _windows_ready
    if sys.platform != "win32":
        return True
    if _windows_ready is None:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        _windows_ready = bool(
            kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            and kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        )
    return _windows_ready
