"""Minimal stdlib helpers shared across collector and indexer scripts.

Kept intentionally tiny and dependency-free so every script stays easy to read
and test offline.  ``atomic_json_write`` remains in ``collect.py`` so existing
imports across the repository do not churn unnecessarily.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any


def utc(value: dt.datetime) -> dt.datetime:
    """Validate that a datetime is timezone-aware and convert it to UTC."""
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Capture time must be timezone-aware")
    return value.astimezone(dt.timezone.utc)


def timestamp(value: dt.datetime) -> str:
    """Format a timezone-aware datetime as second-precision UTC ISO-8601."""
    return utc(value).isoformat(timespec="seconds").replace("+00:00", "Z")


def read_json(path: Path) -> Any:
    """Read and decode a JSON file, returning None on I/O or decode failure."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def close_quietly(response: Any) -> None:
    """Close an HTTP response or HTTPError without letting cleanup mask the cause.

    On Python 3.9, closing an ``HTTPError`` that has no attached body can raise
    ``KeyError`` inside stdlib tempfile teardown, replacing the real HTTP status
    code with an unrelated exception.
    """
    try:
        response.close()
    except Exception:  # noqa: BLE001 - cleanup must never replace the reported error
        pass
