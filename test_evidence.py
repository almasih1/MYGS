from __future__ import annotations

import re
import shlex
from dataclasses import dataclass
from typing import Any

_COUNT_RE = re.compile(
    r"\b(\d+)\s+(passed|failed|errors?|skipped|xfailed|xpassed|deselected)\b",
    re.IGNORECASE,
)
_NO_TESTS_RE = re.compile(r"\bno tests ran\b", re.IGNORECASE)


def _is_pytest_command(command: list[str]) -> bool:
    for index, token in enumerate(command):
        base = token.rsplit("/", 1)[-1]
        if base in ("pytest", "py.test"):
            return True
        if token == "-m" and index + 1 < len(command) and command[index + 1] in (
            "pytest",
            "py.test",
        ):
            return True
    return False


@dataclass
class TestRun:
    command: str
    ok: bool
    output: str
    exit_code: int | None
    pytest: bool
    executed: int | None = None
    passed: int | None = None
    failed: int | None = None
    errors: int | None = None
    skipped: int | None = None
    reason: str = ""
    timed_out: bool = False

    def status_text(self) -> str:
        state = "passed" if self.ok else "failed"
        parts = [state]
        if self.pytest:
            parts.append(
                "executed={executed}, passed={passed}, failed={failed}, "
                "errors={errors}, skipped={skipped}".format(
                    executed=self.executed if self.executed is not None else "unknown",
                    passed=self.passed if self.passed is not None else "unknown",
                    failed=self.failed if self.failed is not None else "unknown",
                    errors=self.errors if self.errors is not None else "unknown",
                    skipped=self.skipped if self.skipped is not None else "unknown",
                )
            )
        else:
            parts.append("executed=unknown (non-pytest command)")
        parts.append(
            "exit_code={}".format(self.exit_code if self.exit_code is not None else "none")
        )
        if self.timed_out:
            parts.append("timeout=true")
        if self.reason:
            parts.append(f"reason={self.reason}")
        return ", ".join(parts)

    def to_dict(self) -> dict[str, Any]:
        return {
            "command": self.command,
            "ok": self.ok,
            "exit_code": self.exit_code,
            "pytest": self.pytest,
            "executed": self.executed,
            "passed": self.passed,
            "failed": self.failed,
            "errors": self.errors,
            "skipped": self.skipped,
            "reason": self.reason,
            "timed_out": self.timed_out,
        }


def _parse_pytest_counts(output: str) -> dict[str, int] | None:
    if _NO_TESTS_RE.search(output):
        return {"passed": 0, "failed": 0, "errors": 0, "skipped": 0}
    lines = [line.strip() for line in (output or "").splitlines() if line.strip()]
    for line in reversed(lines[-12:]):
        matches = _COUNT_RE.findall(line)
        if not matches:
            continue
        counts = {"passed": 0, "failed": 0, "errors": 0, "skipped": 0}
        for amount, label in matches:
            key = label.lower()
            if key.startswith("error"):
                key = "errors"
            elif key in ("xfailed", "xpassed", "deselected"):
                continue
            counts[key] = counts.get(key, 0) + int(amount)
        return counts
    return None


def evaluate_test_run(
    command: str,
    *,
    exit_code: int | None,
    output: str,
    timed_out: bool = False,
    start_error: str = "",
) -> TestRun:
    try:
        parts = shlex.split(command or "python -m pytest")
    except ValueError:
        parts = (command or "").split()
    pytest = _is_pytest_command(parts)
    result = TestRun(
        command=command,
        ok=False,
        output=output or "",
        exit_code=exit_code,
        pytest=pytest,
        timed_out=timed_out,
    )
    if start_error:
        result.reason = f"failed to start tests: {start_error}"
        return result
    if timed_out:
        result.reason = "tests timed out"
        return result
    if pytest:
        counts = _parse_pytest_counts(output or "")
        if counts is None:
            result.reason = "no test summary with executed counts (zero tests is not pass)"
            return result
        result.passed = counts["passed"]
        result.failed = counts["failed"]
        result.errors = counts["errors"]
        result.skipped = counts["skipped"]
        result.executed = result.passed + result.failed + result.errors
        if result.executed == 0:
            result.reason = "zero tests executed"
            return result
        if exit_code != 0:
            result.reason = f"test command exited with {exit_code}"
            return result
        if result.failed or result.errors:
            result.reason = "test summary reports failed or errored tests"
            return result
        result.ok = True
        return result
    if exit_code != 0:
        result.reason = (
            f"test command exited with {exit_code}"
            if exit_code is not None
            else "test command has no exit code"
        )
        return result
    result.ok = True
    return result
