"""One progress line on stderr, overwritten in place and gone before anything else is printed.

It shows only where colors would (see `style`), so a pipe, a file or CI gets nothing extra on stderr.
"""

from __future__ import annotations

import sys
import time
import warnings
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

from . import style

INTERVAL = 0.25  # seconds between updates, so that writing to the terminal does not slow the work down

type Progress = Callable[[int, int], None]


@contextmanager
def show_progress(template: str, clock: Callable[[], float] = time.monotonic) -> Iterator[Progress | None]:
    """A callback that shows `template` filled with (done, total), or None when progress must stay off.

    The line is cleared when the block ends, also after an error or Ctrl-C. Print nothing inside the block.
    Python warnings from any thread are held back until the line is cleared.
    """
    stream = sys.stderr
    if stream is None or not style.enabled(stream):  # stderr is None when it is closed
        yield None
        return
    width = 0
    next_update = clock()

    def update(done: int, total: int) -> None:
        nonlocal width, next_update
        now = clock()
        if now < next_update:
            return
        next_update = now + INTERVAL
        line = template.format(done, total)
        width = max(width, len(line))
        stream.write("\r" + line.ljust(width))
        stream.flush()

    held: list[tuple[Any, ...]] = []
    show_warning = warnings.showwarning
    warnings.showwarning = lambda *args: held.append(args)
    try:
        yield update
    finally:
        warnings.showwarning = show_warning
        if width:
            stream.write("\r" + " " * width + "\r")  # spaces, not an escape code, so that every terminal clears it
            stream.flush()
        for args in held:
            show_warning(*args)
