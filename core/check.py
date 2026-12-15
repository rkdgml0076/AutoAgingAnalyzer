"""FAIL 문구를 찾고, 그 줄의 로그 시각을 남긴다.

FAIL 문구는 아래 FAIL_RULES만 고치면 된다.
2시간 동안 새 시각이 없으면 그 시각을 종료로 본다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta

QUIET_GAP = timedelta(hours=2)


@dataclass(frozen=True)
class FailRule:
    name: str
    patterns: tuple[str, ...]


# 이 문구가 로그에 있으면 그 줄은 FAIL이다.
FAIL_RULES = (
    FailRule("Attach FAIL", ("Searching time 300 secs",)),
    FailRule("LWM2M Connect FAIL", ("[LWM2M]Device failed to connect oneM2M Server",)),
    FailRule("Metering FAIL", ("Metering fail",)),
    FailRule("NRST Reset", ("[RESET]NRST Reset",)),
    FailRule("Power On Reset", ("[RESET]Power On Reset",)),
    FailRule("Delivery Ack FAIL", ("[INFO]DELIVERY ACK FAIL",)),
    FailRule("Unconfirmed Server Ack", ("+NNMI:5",)),
)

_STAMP = re.compile(
    r"(?P<y>\d{4})-(?P<mo>\d{2})-(?P<d>\d{2})[ T](?P<h>\d{2}):(?P<m>\d{2}):(?P<s>\d{2})"
)

# 결과자료에만 남긴다. 화면의 PASS, FAIL에는 넣지 않는다.
ACK_WAIT = timedelta(minutes=2)
_SEND = re.compile(r"AT\+QLWULDATA(?:EX)?(?![A-Z0-9])")
_NNMI_CODE = re.compile(r"\+NNMI:(\d+)")
UNCONFIRMED_ACK = "Unconfirmed Server Ack"
ACK_GAPS = (
    ("Server Ack not Recevied", "+NNMI:4,A3011010", re.compile(r"\+NNMI:4,A3011010")),
    ("Server Ack not Recevied", "+NNMI:4,A4011010", re.compile(r"\+NNMI:4,A4011010")),
    ("Server Ack not Recevied", "+NNMI:4,B1011010", re.compile(r"\+NNMI:4,B1011010")),
    ("Delivert Ack not Recevied", "+QLWULDATASTATUS:4", re.compile(r"\+QLWULDATASTATUS:4(?!\d)")),
)
SERVER_ACKS = tuple(token for name, token, _pattern in ACK_GAPS if name == "Server Ack not Recevied")
SERVER_ACK_LABELS = {
    "+NNMI:4,A3011010": "프로토콜 1.5버전 ACK",
    "+NNMI:4,A4011010": "프로토콜 1.7버전 ACK",
    "+NNMI:4,B1011010": "프로토콜 2.0버전 ACK",
}
ACK_LABELS = {
    **SERVER_ACK_LABELS,
    "+QLWULDATASTATUS:4": "딜리버리 ACK",
}


@dataclass(frozen=True)
class Finding:
    name: str
    line_no: int | None
    content: str
    logged_at: datetime | None = None


@dataclass(frozen=True)
class Analysis:
    findings: list[Finding]
    stamps: tuple[datetime, ...]


def analyze(text: str) -> Analysis:
    findings: list[Finding] = []
    stamps: list[datetime] = []
    current: datetime | None = None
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
            stamps.append(current)
        raw = line.rstrip("\r")
        for rule in FAIL_RULES:
            if any(pattern in raw for pattern in rule.patterns):
                findings.append(Finding(rule.name, line_no, raw, current))
    return Analysis(findings, tuple(stamps))


def active_end(
    stamps: tuple[datetime, ...] | list[datetime],
    start: datetime,
    end_limit: datetime,
    now: datetime,
    quiet: timedelta = QUIET_GAP,
) -> datetime | None:
    """기간 안에서 2시간 공백이 생기기 전까지를 종료 시각으로 돌려준다."""
    chosen = [item for item in stamps if start <= item <= end_limit]
    if not chosen:
        return None
    closed = chosen[0]
    for item in chosen[1:]:
        if item - closed >= quiet:
            return closed
        closed = item
    horizon = min(now, end_limit)
    if horizon - closed >= quiet:
        return closed
    return horizon


def quiet_ended(
    stamps: tuple[datetime, ...] | list[datetime],
    start: datetime,
    end_limit: datetime,
    now: datetime,
    quiet: timedelta = QUIET_GAP,
) -> bool:
    """2시간 이상 로그가 비어 조회가 끝났으면 True다."""
    chosen = [item for item in stamps if start <= item <= end_limit]
    if not chosen:
        return False
    closed = chosen[0]
    for item in chosen[1:]:
        if item - closed >= quiet:
            return True
        closed = item
    return min(now, end_limit) - closed >= quiet


def text_in_effect(text: str, start: datetime | None, end: datetime | None) -> str:
    """판정에 쓰는 로그만 모은다. start가 None이면 전체, end가 None이면 빈 문자열이다."""
    if start is None:
        return text
    if end is None:
        return ""
    kept: list[str] = []
    current: datetime | None = None
    for line in text.splitlines():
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
        if current is not None and start <= current <= end:
            kept.append(line.rstrip("\r"))
    return "\n".join(kept)


def _clock(line: str) -> datetime | None:
    stamp = _STAMP.search(line)
    if stamp is None:
        return None
    return datetime(
        int(stamp["y"]),
        int(stamp["mo"]),
        int(stamp["d"]),
        int(stamp["h"]),
        int(stamp["m"]),
        int(stamp["s"]),
    )


def missing_ack_marks(
    text: str,
    horizon: datetime | None,
    server_acks: set[str] | None = None,
) -> tuple[tuple[str, str, str], ...]:
    """데이터 송신 후 2분이 지난 구간에 기대 문자열이 없으면 (이름, 송신 시각, 내용)을 돌려준다.

    AT+QLWULDATAEX 또는 AT+QLWULDATA 시각부터 2분이 지나기 전에는 보지 않는다.
    송신마다 따로 남긴다.
    """
    if not text.strip() or horizon is None:
        return ()
    rows: list[tuple[datetime, str]] = []
    current: datetime | None = None
    for line in text.splitlines():
        found = _clock(line)
        if found is not None:
            current = found
        if current is None:
            continue
        rows.append((current, line.rstrip("\r")))
    sends = [(index, moment) for index, (moment, line) in enumerate(rows) if _SEND.search(line)]
    missed: list[tuple[str, str, str]] = []
    allowed = SERVER_ACKS if server_acks is None else server_acks
    for index, send_at in sends:
        if horizon < send_at + ACK_WAIT:
            continue
        limit = send_at + ACK_WAIT
        chunk = "\n".join(line for moment, line in rows[index:] if moment <= limit)
        stamp = f"{send_at:%Y-%m-%d %H:%M:%S}"
        unknown = _unconfirmed_ack_lines(chunk) if allowed else []
        if unknown:
            missed.extend(
                (UNCONFIRMED_ACK, stamp, f"{stamp} 데이터 송신 후 2분 안에 미확인 Server ACK {line}")
                for line in unknown
            )
        for name, token, pattern in ACK_GAPS:
            if name == "Server Ack not Recevied" and (unknown or token not in allowed):
                continue
            if pattern.search(chunk) is None:
                label = ACK_LABELS.get(token, token)
                missed.append((name, stamp, f"{stamp} 데이터 송신 후 2분 안에 {label} 없음"))
    return tuple(missed)


def _unconfirmed_ack_lines(chunk: str) -> tuple[str, ...]:
    """+NNMI:5 이상은 수신됐지만 내용이 아직 정해지지 않은 Server ACK다."""
    found: list[str] = []
    seen: set[str] = set()
    for line in chunk.splitlines():
        codes = [int(item) for item in _NNMI_CODE.findall(line)]
        if any(code >= 5 for code in codes) and line not in seen:
            seen.add(line)
            found.append(line)
    return tuple(found)


def fails_in_range(findings: list[Finding], start: datetime, end: datetime) -> list[Finding]:
    return [
        item
        for item in findings
        if item.logged_at is not None and start <= item.logged_at <= end
    ]


def collect_upload_rows(
    text: str,
    findings: list[Finding],
    stamps: tuple[datetime, ...],
    *,
    ignore: bool,
    start: datetime,
    end_limit: datetime,
    now: datetime,
    enabled: set[str],
    server_acks: set[str] | None = None,
) -> list[tuple[str, str, str, str]]:
    """결과자료에 넣을 줄을 만든다. 화면 갱신과 분리해서 불러도 된다."""
    if ignore:
        chosen = [item for item in findings if item.name in enabled]
        scoped = text
        horizon: datetime | None = now
        closed = None
    else:
        end = active_end(stamps, start, end_limit, now)
        chosen = [] if end is None else [
            item for item in fails_in_range(findings, start, end) if item.name in enabled
        ]
        scoped = text_in_effect(text, start, end)
        quiet = quiet_ended(stamps, start, end_limit, now)
        closed = end if quiet and end is not None else None
        if end is None:
            horizon = None
        elif quiet:
            horizon = end + timedelta(minutes=2)
        else:
            horizon = end
    rows = [
        (
            item.name,
            "" if item.line_no is None else str(item.line_no),
            "" if item.logged_at is None else f"{item.logged_at:%Y-%m-%d %H:%M:%S}",
            item.content,
        )
        for item in chosen
    ]
    if closed is not None:
        stamp = f"{closed:%Y-%m-%d %H:%M:%S}"
        rows.append(("N/A", "", stamp, f"2시간 이상 로그가 비어 {stamp}에 종료"))
    rows.extend(
        (name, "", stamp, content)
        for name, stamp, content in missing_ack_marks(scoped, horizon, server_acks)
    )
    return rows
