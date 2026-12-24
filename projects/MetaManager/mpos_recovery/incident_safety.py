"""Exact-fingerprint quarantine for an archived FDB that crashed Firebird."""
import hashlib
from pathlib import Path

CRASH_SIZE = 52969472
CRASH_SHA256 = "c647771951bf08053d4ea8e7891726d341b63c61672e48e2e6fedf2e95bcafd4"


def known_server_crash_sample(path):
    source = Path(path)
    if not source.is_file() or source.stat().st_size != CRASH_SIZE:
        return False
    digest = hashlib.sha256()
    with source.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest() == CRASH_SHA256
