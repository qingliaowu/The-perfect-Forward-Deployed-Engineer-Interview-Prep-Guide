"""Shared helpers for the Python practice scripts.

Small, standard-library-only utilities that several drills reuse:
severity levels, JSON loading, text normalization, and keyword matching.
Keeping them in one place avoids copy-pasting the same enum and text
handling across every prototype.
"""

from __future__ import annotations

from enum import Enum
import json
from pathlib import Path
from typing import Any, Iterable


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


def load_json(path: Path) -> Any:
    """Read and parse a UTF-8 JSON file."""
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def normalize_text(value: str) -> str:
    """Trim surrounding whitespace and collapse internal runs to single spaces."""
    return " ".join(str(value).split())


def combined_text(*parts: str) -> str:
    """Join text fragments with spaces and lowercase for case-insensitive matching."""
    return " ".join(parts).lower()


def contains_any(text: str, needles: Iterable[str]) -> bool:
    """Return True if any needle appears in text."""
    return any(needle in text for needle in needles)
