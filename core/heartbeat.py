"""구성원 생존 파일을 남기고, 관리자가 무응답을 결과자료에 기록한다."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path

from core.event_log import forget_event_source, log_file_name, normalize_dir, state_path

ALIVE_INTERVAL = timedelta(minutes=1)
STALE_AFTER = timedelta(minutes=5)
_INVALID = re.compile(r'[<>:"/\\|?*\r\n]+')


def settings_path() -> Path:
    return state_path().parent / "heartbeat.json"


def computer_name() -> str:
    return os.environ.get("COMPUTERNAME", "").strip() or "PC"


def _safe_name(name: str) -> str:
    return _INVALID.sub("_", name).strip(" .") or "PC"


def alive_file(directory: Path | str, name: str | None = None) -> Path:
    return Path(directory) / f"{_safe_name(name or computer_name())}.txt"


def load_settings(path: Path | None = None) -> dict[str, str | bool]:
    file = path or settings_path()
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    role = data.get("role", "구성원")
    if role == "Head":
        role = "관리자"
    if role not in ("구성원", "관리자"):
        role = "구성원"
    return {
        "enabled": bool(data.get("enabled", False)),
        "role": role,
        "alive_dir": normalize_dir(str(data.get("alive_dir", "") or "")),
        "note": str(data.get("note", "") or ""),
    }


def save_settings(
    *,
    enabled: bool,
    role: str,
    alive_dir: str,
    note: str,
    path: Path | None = None,
) -> None:
    file = path or settings_path()
    file.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "enabled": bool(enabled),
        "role": role if role in ("구성원", "관리자") else "구성원",
        "alive_dir": normalize_dir(alive_dir),
        "note": note.replace("\r\n", "\n").strip(),
    }
    file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def write_alive(
    directory: Path | str,
    note: str = "",
    *,
    name: str | None = None,
    now: datetime | None = None,
) -> Path:
    moment = now or datetime.now()
    host = name or computer_name()
    target = alive_file(directory, host)
    target.parent.mkdir(parents=True, exist_ok=True)
    cleaned = note.replace("\r\n", "\n").strip()
    lines = [
        f"time: {moment:%Y-%m-%d %H:%M:%S}",
        f"computer: {host}",
        f"note: {cleaned}",
    ]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def parse_alive(text: str) -> tuple[datetime | None, str, str]:
    stamp: datetime | None = None
    host = ""
    note = ""
    for raw in text.splitlines():
        line = raw.strip()
        if line.lower().startswith("time:"):
            value = line.split(":", 1)[1].strip()
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
                try:
                    stamp = datetime.strptime(value, fmt)
                    break
                except ValueError:
                    continue
        elif line.lower().startswith("computer:"):
            host = line.split(":", 1)[1].strip()
        elif line.lower().startswith("note:"):
            note = line.split(":", 1)[1].strip()
    return stamp, host, note


def read_alive(path: Path) -> tuple[datetime | None, str, str]:
    try:
        return parse_alive(path.read_text(encoding="utf-8"))
    except OSError:
        return None, "", ""


def list_alive(
    directory: Path | str,
    *,
    now: datetime | None = None,
    stale: timedelta = STALE_AFTER,
    exclude: str | None = None,
) -> list[tuple[str, str, datetime | None, str]]:
    """생존 신고 목록 (디바이스, 상태, 마지막 신고 시간, 신고 내용)."""
    moment = now or datetime.now()
    root = Path(directory)
    skip = _safe_name(exclude) if exclude else ""
    found: list[tuple[str, str, datetime | None, str]] = []
    try:
        files = sorted(root.glob("*.txt"))
    except OSError:
        return []
    for path in files:
        host = path.stem
        if skip and _safe_name(host) == skip:
            continue
        stamp, named, note = read_alive(path)
        label = named or host
        if stamp is None:
            found.append((label, "무응답", None, note))
            continue
        status = "무응답" if moment - stamp >= stale else "생존"
        found.append((label, status, stamp, note))
    return found


def list_stale(
    directory: Path | str,
    *,
    now: datetime | None = None,
    stale: timedelta = STALE_AFTER,
    exclude: str | None = None,
) -> list[tuple[str, datetime | None, str]]:
    """무응답 디바이스 목록 (디바이스, 마지막 신고 시간, 신고 내용)."""
    return [
        (host, stamp, note)
        for host, status, stamp, note in list_alive(
            directory, now=now, stale=stale, exclude=exclude
        )
        if status == "무응답"
    ]


def member_source(host: str) -> str:
    return f"alive/{_safe_name(host)}.txt"


def member_upload_label(host: str) -> str:
    return f"{host}_무응답"


def missing_upload_rows(
    stale_items: list[tuple[str, datetime | None, str]],
) -> list[tuple[str, str, list[tuple[str, str, str, str]]]]:
    """upload_new_fail_logs용 (표시이름, 경로, 줄들)."""
    groups: list[tuple[str, str, list[tuple[str, str, str, str]]]] = []
    for host, stamp, note in stale_items:
        when = f"{stamp:%Y-%m-%d %H:%M:%S}" if stamp else ""
        detail = note.strip() or "생존 신호 없음"
        if when:
            content = f"{detail} (마지막 신고 시간 {when})"
        else:
            content = f"{detail} (신고 시간 없음)"
        groups.append(
            (member_upload_label(host), member_source(host), [("무응답", "", when, content)])
        )
    return groups


def delete_member_report(
    host: str,
    *,
    alive_dir: Path | str,
    upload_dir: Path | str | None = None,
    seen_file: Path | None = None,
) -> list[Path]:
    """구성원 생존 파일과 무응답 FAIL_LOG를 지운다."""
    removed: list[Path] = []
    alive = alive_file(alive_dir, host)
    if alive.is_file():
        alive.unlink()
        removed.append(alive)
    if upload_dir:
        target = Path(upload_dir) / log_file_name(member_upload_label(host))
        if target.is_file():
            target.unlink()
            removed.append(target)
        forget_event_source(
            member_source(host),
            directory=upload_dir,
            seen_file=seen_file,
        )
    return removed
