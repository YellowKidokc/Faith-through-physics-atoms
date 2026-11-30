"""Parse and validate yellow-pill frontmatter from Markdown files."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from schema.generated.theophysics_pydantic import YellowPill


class PillValidationError(Exception):
    """Raised when a pill fails validation."""

    def __init__(self, path: Path, reason: str) -> None:
        self.path = path
        self.reason = reason
        super().__init__(f"{path}: {reason}")


@dataclass
class ParsedPill:
    """A parsed pill with its source file and raw frontmatter."""

    path: Path
    pill: YellowPill
    raw_frontmatter: dict[str, Any]
    body: str


def _split_frontmatter(text: str) -> tuple[dict[str, Any], str] | None:
    """Split YAML frontmatter from markdown body."""
    match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.DOTALL)
    if not match:
        return None
    try:
        frontmatter = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML frontmatter: {exc}") from exc
    if not isinstance(frontmatter, dict):
        raise ValueError("YAML frontmatter is not a mapping")
    return frontmatter, text[match.end():]


def _ensure_id(frontmatter: dict[str, Any], path: Path) -> tuple[dict[str, Any], bool]:
    """Return (frontmatter, minted) with a deterministic id if absent."""
    canon = frontmatter.get("canon")
    if not isinstance(canon, dict):
        return frontmatter, False
    if canon.get("id"):
        return frontmatter, False

    # Deterministic UUID5 from the file path.
    file_id = str(uuid.uuid5(uuid.NAMESPACE_URL, path.resolve().as_posix()))
    canon_id = f"https://faiththruphysics.com/id/{file_id}"
    canon = {**canon, "id": canon_id}
    return {**frontmatter, "canon": canon}, True


def parse_pill(path: Path, fix_missing_id: bool = False) -> ParsedPill:
    """Parse and validate a single pill file."""
    text = path.read_text(encoding="utf-8")
    split = _split_frontmatter(text)
    if split is None:
        raise PillValidationError(path, "No YAML frontmatter found")

    frontmatter, body = split
    frontmatter, minted = _ensure_id(frontmatter, path)

    if fix_missing_id and minted:
        # Write the generated id back to the file.
        new_text = f"---\n{yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)}---\n{body}"
        path.write_text(new_text, encoding="utf-8")

    try:
        pill = YellowPill(**frontmatter)
    except Exception as exc:
        raise PillValidationError(path, f"Validation failed: {exc}") from exc

    return ParsedPill(path=path, pill=pill, raw_frontmatter=frontmatter, body=body)


def parse_pills(root: Path, fix_missing_id: bool = False) -> list[ParsedPill]:
    """Parse all *.md files under root recursively."""
    results: list[ParsedPill] = []
    for path in sorted(root.rglob("*.md")):
        results.append(parse_pill(path, fix_missing_id=fix_missing_id))
    return results
