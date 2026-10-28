"""FAIL LOG에 처음 나타난 항목을 공유 폴더에 남긴다."""

from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime
from pathlib import Path

EVENT_DIR = Path(r"\\175.125.86.35\NTmoreShare\SW\20_Project\WATERMETER\12_LOG\AutoAgingAnalzer")

_LOCK = threading.Lock()
_INVALID = re.compile(r'[<>:"/\\|?*\r\n]+')


def state_path() -> Path:
    root = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(root) / "AutoAgingAnalyzer" / "uploaded_fail_logs.json"


def settings_path() -> Path:
    return state_path().parent / "upload_dir.txt"


def load_event_dir(path: Path | None = None) -> str:
    file = path or settings_path()
    try:
        text = normalize_dir(file.read_text(encoding="utf-8"))
    except OSError:
        return str(EVENT_DIR)
    return text or str(EVENT_DIR)


def save_event_dir(text: str, path: Path | None = None) -> None:
    file = path or settings_path()
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(normalize_dir(text), encoding="utf-8")


def normalize_dir(text: str) -> str:
    cleaned = text.strip().strip('"')
    if not cleaned:
        return ""
    return os.path.normpath(cleaned)


def _load_seen(path: Path) -> set[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return set()
    if not isinstance(data, list):
        return set()
    return {item for item in data if isinstance(item, str)}


def _save_seen(path: Path, seen: set[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(sorted(seen), ensure_ascii=False, indent=2), encoding="utf-8")


def event_key(source: str, name: str, line: str, content: str) -> str:
    return f"{source}\n{name}\t{line}\t{content}"


def _folder_key(directory: Path | str) -> str:
    return os.path.normcase(normalize_dir(str(directory)))


def _safe_name(name: str) -> str:
    cleaned = _INVALID.sub("_", name).strip(" .")
    return cleaned or "log"


def upload_new_fail_logs(
    groups: list[tuple[str, str, list[tuple[str, str, str, str]]]],
    *,
    condition: str,
    directory: Path = EVENT_DIR,
    seen_file: Path | None = None,
    now: datetime | None = None,
) -> list[Path]:
    """이 폴더에 아직 없는 FAIL만 쓴다. groups는 (표시 이름, 전체 경로, FAIL 줄)이다.

    FAIL 줄은 (항목, 줄 번호, 날짜, 내용)이다.
    """
    moment = now or datetime.now()
    record = seen_file or state_path()
    folder = _folder_key(directory)
    legacy_folder = _folder_key(EVENT_DIR)
    written: list[Path] = []
    with _LOCK:
        seen = _load_seen(record)
        for label, source, findings in groups:
            pending = []
            for name, line, logged_on, content in findings:
                base = event_key(source, name, line, content)
                key = f"{folder}\n{base}"
                if key in seen or (folder == legacy_folder and base in seen):
                    continue
                pending.append((key, name, line, logged_on, content))
            if not pending:
                continue
            directory.mkdir(parents=True, exist_ok=True)
            target = _new_file(directory, label, moment, len(written))
            target.write_text(
                _body(label, source, condition, moment, pending),
                encoding="utf-8-sig",
            )
            written.append(target)
            seen.update(key for key, *_rest in pending)
            _save_seen(record, seen)
    return written


def _new_file(directory: Path, label: str, moment: datetime, index: int) -> Path:
    stamp = f"{moment:%Y%m%d_%H%M%S}_{index:02d}"
    return directory / f"FAIL_{stamp}_{_safe_name(label)}.txt"


def _body(
    label: str,
    source: str,
    condition: str,
    moment: datetime,
    findings: list[tuple[str, str, str, str, str]],
) -> str:
    lines = [
        f"확인: {moment:%Y-%m-%d %H:%M:%S}",
        f"컴퓨터: {os.environ.get('COMPUTERNAME', '')}",
        f"조건: {condition}",
        f"파일: {label}",
        f"경로: {source}",
        "",
        "항목\t줄\t날짜\t내용",
    ]
    lines.extend(
        f"{name}\t{line}\t{logged_on}\t{content}" for _key, name, line, logged_on, content in findings
    )
    return "\n".join(lines) + "\n"
