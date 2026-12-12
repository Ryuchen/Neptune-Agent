"""Read local evidence without importing or executing it."""

import hashlib
import json
import os
import stat
from contextlib import contextmanager
from pathlib import Path

MAX_FILE = 512 * 1024 * 1024
MAX_LOG = 16 * 1024 * 1024
MAX_LINE = 64 * 1024
MAX_EVENTS = 10_000


@contextmanager
def _regular(path: Path, limit: int):
    path = Path(path)
    if path.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"{path.name} 不是普通文件")
    flags = (
        os.O_RDONLY
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    with os.fdopen(os.open(path, flags), "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
            raise ValueError(f"要求普通文件且不超过 {limit} 字节")
        yield stream
        after = os.fstat(stream.fileno())
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError("读取期间输入发生了变化")


def fingerprint(path: Path) -> dict:
    """Hash in fixed-size chunks. Only report a coarse file signature."""
    path = Path(path)
    digest = hashlib.sha256()
    size = 0
    prefix = b""
    with _regular(path, MAX_FILE) as stream:
        while chunk := stream.read(1024 * 1024):
            if not size:
                prefix = chunk[:16]
            size += len(chunk)
            if size > MAX_FILE:
                raise ValueError("文件超过限制")
            digest.update(chunk)
    types = {
        b"MZ": "MZ",
        b"\x7fELF": "ELF",
        b"PK\x03\x04": "ZIP",
        b"%PDF-": "PDF",
        b"\x89PNG\r\n\x1a\n": "PNG",
        b"\xff\xd8\xff": "JPEG",
    }
    kind = next(
        (name for sig, name in types.items() if prefix.startswith(sig)),
        "unknown" if size else "empty",
    )
    return {"name": path.name, "bytes": size, "sha256": digest.hexdigest(), "magic": kind}


def read_events(path: Path):
    """Read bounded JSON Lines. Malformed input is never silently discarded."""
    with _regular(Path(path), MAX_LOG) as stream:
        total = count = 0
        while raw := stream.readline(MAX_LINE + 1):
            total += len(raw)
            if len(raw) > MAX_LINE or total > MAX_LOG:
                raise ValueError("日志文件或单行过大")
            if not raw.strip():
                continue
            count += 1
            if count > MAX_EVENTS:
                raise ValueError("日志最多 10000 条事件")
            try:
                entry = json.loads(raw.decode("utf-8-sig"))
            except (ValueError, RecursionError) as exc:
                raise ValueError(f"事件 {count} 不是有效的 UTF-8 JSON") from exc
            if not isinstance(entry, dict):
                raise ValueError(f"事件 {count} 必须是 JSON 对象")  # noqa: TRY004 - malformed serialized input
            yield entry
