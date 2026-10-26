"""로그 파일을 텍스트로 읽는다. UTF-8이 아니면 CP949로 다시 시도한다."""

from __future__ import annotations

from pathlib import Path


def read_text(path: Path) -> tuple[str, str]:
    data = Path(path).read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        return data.decode("utf-8-sig"), "UTF-8"

    for encoding, label in (("utf-8", "UTF-8"), ("cp949", "CP949")):
        try:
            return data.decode(encoding), label
        except UnicodeDecodeError:
            continue

    return data.decode("utf-8", errors="replace"), "UTF-8 (일부 대체)"
