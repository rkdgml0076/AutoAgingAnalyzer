"""정상 문구와 FAIL 문구를 찾고, 로그 공백으로 POWER OFF를 확인한다.

전체 판정은 FAIL 문구가 하나도 없으면 PASS다.
FAIL 문구는 아래 FAIL_RULES만 고치면 된다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta

POWER_OFF_GAP = timedelta(hours=1, minutes=10)

PASS_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("METER", ("METER",)),
    ("Attach", ("Attach",)),
    ("LWM2M Connect", ("LWM2M Connect",)),
    ("SEND DATA", ("SEND DATA",)),
    ("Delivery ACK", ("Delivery ACK",)),
    ("Server ACK", ("Server ACK",)),
)

RESET_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("NRST RESET", ("NRST RESET",)),
    ("POWER ON RESET", ("POWER ON RESET",)),
)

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
_CLOCK = re.compile(r"(?<!\d)(?P<h>\d{2}):(?P<m>\d{2}):(?P<s>\d{2})(?!\d)")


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


def line_matches_fail(line: str, name: str) -> bool:
    for rule in FAIL_RULES:
        if rule.name != name:
            continue
        return any(pattern in line for pattern in rule.patterns) and not any(
            item in line for item in rule.excludes
        )
    return False


def _line_dates(lines: list[str]) -> list[date | None]:
    found: list[date | None] = []
    current: date | None = None
    for line in lines:
        stamp = _STAMP.search(line)
        if stamp:
            current = date(int(stamp["y"]), int(stamp["mo"]), int(stamp["d"]))
        found.append(current)
    return found


def _checklist(
    lines: list[str],
    rules: tuple[tuple[str, tuple[str, ...]], ...],
) -> list[Finding]:
    findings: list[Finding] = []
    for name, patterns in rules:
        hits = _match_lines(lines, patterns)
        if not hits:
            findings.append(Finding(name, "없음", None, ""))
            continue
        findings.extend(
            Finding(name, "PASS", line_no, _line(lines, line_no)) for line_no in hits
        )
    return findings


def _match_lines(
    lines: list[str],
    patterns: tuple[str, ...],
    excludes: tuple[str, ...] = (),
) -> list[int]:
    hits: list[int] = []
    for line_no, line in enumerate(lines, start=1):
        if any(pattern in line for pattern in patterns) and not any(item in line for item in excludes):
            hits.append(line_no)
    return hits


def _line(lines: list[str], line_no: int) -> str:
    return lines[line_no - 1].rstrip("\r")


def _power_off(text: str) -> list[Finding]:
    points = _timestamps(text)
    gaps: list[Finding] = []
    for (line_no, started), (next_line, ended) in zip(points, points[1:]):
        quiet = ended - started
        if quiet < POWER_OFF_GAP:
            continue
        gaps.append(
            Finding(
                "POWER OFF",
                "PASS",
                line_no,
                f"공백 {_format_gap(quiet)} · {next_line}줄에서 재개",
            )
        )
    if gaps:
        return gaps
    return [Finding("POWER OFF", "없음", None, "1시간 10분 이상 공백 없음")]


def _timestamps(text: str) -> list[tuple[int, datetime]]:
    points: list[tuple[int, datetime]] = []
    current = datetime(2000, 1, 1)
    for line_no, line in enumerate(text.splitlines(), start=1):
        stamp = _STAMP.search(line)
        if stamp:
            current = datetime(
                int(stamp["y"]),
                int(stamp["mo"]),
                int(stamp["d"]),
                int(stamp["h"]),
                int(stamp["m"]),
                int(stamp["s"]),
            )
            points.append((line_no, current))
            continue
        clock = _CLOCK.search(line)
        if clock is None:
            continue
        marked = current.replace(
            hour=int(clock["h"]),
            minute=int(clock["m"]),
            second=int(clock["s"]),
            microsecond=0,
        )
        if points and marked < points[-1][1]:
            marked += timedelta(days=1)
        current = marked
        points.append((line_no, marked))
    return points


def _format_gap(quiet: timedelta) -> str:
    minutes = int(quiet.total_seconds() // 60)
    hours, mins = divmod(minutes, 60)
    return f"{hours}시간 {mins}분"
