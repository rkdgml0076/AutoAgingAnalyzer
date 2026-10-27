"""FAIL 문구를 찾고, 그 줄의 로그 날짜를 남긴다.

FAIL 문구는 아래 FAIL_RULES만 고치면 된다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class FailRule:
    name: str
    patterns: tuple[str, ...]
    excludes: tuple[str, ...] = ()


# 이 문구가 로그에 있으면 그 줄은 FAIL이다.
FAIL_RULES = (
    FailRule("Attach FAIL", ("Searching time 300 secs",)),
    FailRule("Recevied Ack FAIL", ("[INFO]DELIVERY ACK FAIL",)),
    FailRule("LWM2M Connect FAIL", ("[LWM2M]Device failed to connect oneM2M Server",)),
    FailRule("Metering FAIL", ("Metering fail",)),
    FailRule("NRST Reset", ("[RESET]NRST Reset",)),
)

_STAMP = re.compile(
    r"(?P<y>\d{4})-(?P<mo>\d{2})-(?P<d>\d{2})[ T](?P<h>\d{2}):(?P<m>\d{2}):(?P<s>\d{2})"
)


@dataclass(frozen=True)
class Finding:
    name: str
    status: str
    line_no: int | None
    content: str
    logged_on: date | None = None


@dataclass(frozen=True)
class Analysis:
    findings: list[Finding]
    dates: frozenset[date]


def analyze(text: str) -> Analysis:
    findings: list[Finding] = []
    dates: set[date] = set()
    current: date | None = None
    for line_no, line in enumerate(text.splitlines(), start=1):
        stamp = _STAMP.search(line)
        if stamp:
            current = date(int(stamp["y"]), int(stamp["mo"]), int(stamp["d"]))
            dates.add(current)
        raw = line.rstrip("\r")
        for rule in FAIL_RULES:
            if any(pattern in raw for pattern in rule.patterns) and not any(
                item in raw for item in rule.excludes
            ):
                findings.append(Finding(rule.name, "FAIL", line_no, raw, current))
    return Analysis(findings, frozenset(dates))


def fails_in_range(findings: list[Finding], start: date, end: date) -> list[Finding]:
    return [
        item
        for item in findings
        if item.status == "FAIL" and item.logged_on is not None and start <= item.logged_on <= end
    ]
