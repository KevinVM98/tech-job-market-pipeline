from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from html import unescape
from typing import Any


def clean_html(value: str | None) -> str | None:
    """Remove basic HTML tags and normalize whitespace."""

    if not value:
        return None

    text = unescape(value)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def normalize_text(value: Any) -> str | None:
    """Convert a value to a clean string or None."""

    if value is None:
        return None

    text = str(value).strip()

    if not text:
        return None

    return re.sub(r"\s+", " ", text)


def normalize_tags(value: Any) -> list[str]:
    """Normalize tags into a list of clean strings."""

    if value is None:
        return []

    if isinstance(value, list):
        return [str(tag).strip() for tag in value if str(tag).strip()]

    if isinstance(value, str):
        return [tag.strip() for tag in value.split(",") if tag.strip()]

    return []


def parse_unix_timestamp(value: Any) -> str | None:
    """Parse Unix timestamp into ISO format."""

    if value is None:
        return None

    try:
        timestamp = int(value)
    except (TypeError, ValueError):
        return None

    return datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO format."""

    return datetime.now(timezone.utc).isoformat()


def make_hash(*values: Any) -> str:
    """Create a deterministic SHA256 hash from multiple values."""

    joined = "|".join("" if value is None else str(value) for value in values)

    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def build_job_id(source: str, source_job_id: str | None, canonical_url: str | None) -> str:
    """Build a stable internal job id."""

    if source_job_id:
        raw_id = f"{source}:{source_job_id}"
    elif canonical_url:
        raw_id = f"{source}:{canonical_url}"
    else:
        raw_id = f"{source}:unknown"

    return make_hash(raw_id)