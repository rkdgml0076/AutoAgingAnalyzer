"""한 줄을 시각, 레벨, 내용으로 나눈다. 맞지 않으면 원문만 남긴다."""

from __future__ import annotations

import re
from dataclasses import dataclass

LEVELS = ("TRACE", "DEBUG", "INFO", "WARN", "ERROR", "FATAL", "SEVERE")

_LEVEL = r"TRACE|DEBUG|INFO|WARNING|WARN|ERROR|FATAL|SEVERE"
_LEVEL_TOKEN = rf"(?P<level>{_LEVEL})(?=\]|\s|$|[-:])"
_TS = r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d{1,6})?"
_TIME = r"\d{2}:\d{2}:\d{2}(?:[.,]\d{1,6})?"

_PATTERNS = (
    re.compile(rf"^(?P<ts>{_TS})\s+\[?{_LEVEL_TOKEN}\]?\s*[-:]?\s*(?P<msg>.*)$"),
    re.compile(rf"^(?P<ts>{_TIME})\s+\[?{_LEVEL_TOKEN}\]?\s*[-:]?\s*(?P<msg>.*)$"),
    re.compile(rf"^\[(?P<level>{_LEVEL})\]\s*[-:]?\s*(?P<msg>.*)$"),
    re.compile(rf"^(?P<level>{_LEVEL})\s*[-:]\s*(?P<msg>.*)$"),
    re.compile(rf"^(?P<ts>{_TS})\s+(?P<msg>.*)$"),
)

_CANONICAL = {
    "TRACE": "TRACE",
    "DEBUG": "DEBUG",
    "INFO": "INFO",
    "WARN": "WARN",
    "WARNING": "WARN",
    "ERROR": "ERROR",
    "FATAL": "FATAL",
    "SEVERE": "SEVERE",
}


@dataclass(frozen=True)
class LogRecord:
    line_no: int
    timestamp: str
    level: str
    message: str
    raw: str


def parse_lines(text: str) -> list[LogRecord]:
    records: list[LogRecord] = []
    for index, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        records.append(parse_line(line, index))
    return records


def parse_line(line: str, line_no: int) -> LogRecord:
    raw = line.rstrip("\r")
    for pattern in _PATTERNS:
        match = pattern.match(raw)
        if match is None:
            continue
        groups = match.groupdict()
        level = _CANONICAL.get(groups.get("level") or "", "")
        timestamp = groups.get("ts") or ""
        message = groups.get("msg") or ""
        return LogRecord(line_no, timestamp, level, message, raw)
    return LogRecord(line_no, "", "", raw, raw)
