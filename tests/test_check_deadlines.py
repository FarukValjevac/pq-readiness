import importlib.util
import urllib.error
from datetime import date
from pathlib import Path
from types import ModuleType

from pq_readiness.deadlines import Deadline


def _load_script() -> ModuleType:
    path = Path(__file__).parent.parent / "scripts" / "check_deadlines.py"
    spec = importlib.util.spec_from_file_location("check_deadlines", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = _load_script()
TODAY = date(2026, 12, 8)


def deadline(last_verified: date, source: str = "https://example.org/a") -> Deadline:
    return Deadline(
        "some-id", "Some deadline", date(2031, 1, 1), "final", "deprecation", last_verified, "fix", source, {}, ()
    )


def ok(url: str) -> tuple[int, str]:
    return 200, ""


def test_old_last_verified_is_a_problem_and_a_current_one_is_not() -> None:
    old = check.problems([deadline(date(2026, 9, 1))], TODAY, ok)
    assert [p["id"] for p in old] == ["some-id"] and "more than 90 days ago" in old[0]["reason"]
    assert check.problems([deadline(date(2026, 12, 1))], TODAY, ok) == []


def test_redirecting_or_failing_source_is_a_problem() -> None:
    def redirect(url: str) -> tuple[int, str]:
        return 301, "https://example.org/b"

    def not_found(url: str) -> tuple[int, str]:
        return 404, ""

    def unreachable(url: str) -> tuple[int, str]:
        raise urllib.error.URLError("no route")

    fresh = deadline(date(2026, 12, 1))
    assert "redirects to https://example.org/b" in check.problems([fresh], TODAY, redirect)[0]["reason"]
    assert "HTTP 404" in check.problems([fresh], TODAY, not_found)[0]["reason"]
    assert "fails" in check.problems([fresh], TODAY, unreachable)[0]["reason"]


def test_both_reasons_in_one_problem() -> None:
    def redirect(url: str) -> tuple[int, str]:
        return 302, ""

    [problem] = check.problems([deadline(date(2026, 1, 1))], TODAY, redirect)
    assert "90 days" in problem["reason"] and "redirects" in problem["reason"]
