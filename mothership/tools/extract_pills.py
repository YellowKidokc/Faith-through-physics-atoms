"""Extract Faith Through Physics pills embedded in HTML or Markdown.

Pills are embedded as JSON-LD inside HTML `<script type="application/ld+json">`
tags. This module recovers them so downstream pipelines (CocoIndex, search,
RethinkDB sync) can treat rendered HTML as a first-class pill source.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def extract_pills_from_html(html_text: str) -> list[dict[str, Any]]:
    """Return all pills found as JSON-LD in the HTML string."""
    pills: list[dict[str, Any]] = []
    for match in re.finditer(
        r'<script\s+type="application/ld\+json"\s*>(.*?)</script>',
        html_text,
        re.DOTALL | re.IGNORECASE,
    ):
        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict):
            continue
        graph = data.get("@graph") if isinstance(data.get("@graph"), list) else [data]
        for node in graph:
            if isinstance(node, dict) and (
                "pill" in node or ("face" in node and "veins" in node)
            ):
                pill = node.get("pill") if "pill" in node else node
                if isinstance(pill, dict):
                    pills.append(pill)
    return pills


def extract_pills_from_file(path: Path) -> list[dict[str, Any]]:
    """Extract pills from an HTML file on disk."""
    return extract_pills_from_html(path.read_text(encoding="utf-8"))
