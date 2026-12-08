"""Monthly check of deadlines.yaml: entries not verified for 90 days, and sources that fail or redirect.

Maintenance only, run by .github/workflows/deadlines-check.yml; the pq-readiness command never calls it. Prints one
JSON object per problem ({"id", "title", "reason"}); the workflow opens a `data` issue for each.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any

from pq_readiness.deadlines import Deadline, load

MAX_AGE = dt.timedelta(days=90)
USER_AGENT = "pq-readiness-deadline-check"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


def fetch_status(url: str) -> tuple[int, str]:
    """HTTP status and Location header of a GET without following redirects."""
    opener = urllib.request.build_opener(_NoRedirect)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with opener.open(request, timeout=30) as response:
            return response.status, ""
    except urllib.error.HTTPError as error:
        return error.code, error.headers.get("Location", "")


def source_problem(url: str, fetch: Callable[[str], tuple[int, str]] = fetch_status) -> str | None:
    try:
        status, location = fetch(url)
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return f"source {url} fails: {error}"
    if 300 <= status < 400:
        return f"source {url} redirects to {location or 'an unknown location'}"
    if status != 200:
        return f"source {url} answers HTTP {status}"
    return None


def problems(
    deadlines: list[Deadline], today: dt.date, fetch: Callable[[str], tuple[int, str]] = fetch_status
) -> list[dict[str, str]]:
    found = []
    for deadline in deadlines:
        reasons = []
        if today - deadline.last_verified > MAX_AGE:
            reasons.append(f"last verified on {deadline.last_verified.isoformat()}, more than 90 days ago")
        if problem := source_problem(deadline.source, fetch):
            reasons.append(problem)
        if reasons:
            found.append({"id": deadline.id, "title": deadline.title, "reason": "; ".join(reasons)})
    return found


def main() -> int:
    for problem in problems(load(), dt.date.today()):
        print(json.dumps(problem))
    return 0


if __name__ == "__main__":
    sys.exit(main())
