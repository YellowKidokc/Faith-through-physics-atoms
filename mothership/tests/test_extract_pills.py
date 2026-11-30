"""Tests for extracting pills from rendered HTML."""

from __future__ import annotations

import tempfile
from pathlib import Path

from tools.extract_pills import extract_pills_from_file, extract_pills_from_html


SAMPLE_HTML = """<!DOCTYPE html>
<html>
<head>
<script type="application/ld+json">
{
  "@context": ["https://schema.org"],
  "@graph": [
    {"@type": "FaithThroughPhysicsPaperPill", "pill": {"face": {"name": "Paper"}, "veins": {}}},
    {"face": {"name": "Claim"}, "veins": {"tags": ["test"]}}
  ]
}
</script>
</head>
<body><p>Hello</p></body>
</html>
"""


def test_extract_pills_from_html_finds_both_forms() -> None:
    pills = extract_pills_from_html(SAMPLE_HTML)
    assert len(pills) == 2
    assert pills[0]["face"]["name"] == "Paper"
    assert pills[1]["face"]["name"] == "Claim"


def test_extract_pills_from_file() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "test.html"
        path.write_text(SAMPLE_HTML, encoding="utf-8")
        pills = extract_pills_from_file(path)
        assert len(pills) == 2


def test_extract_pills_from_html_skips_invalid_json() -> None:
    html = '<script type="application/ld+json">not json</script>'
    assert extract_pills_from_html(html) == []


def test_extract_pills_from_html_skips_non_pill_graph() -> None:
    html = '<script type="application/ld+json">{"@graph": [{"@type": "Person", "name": "Ada"}]}</script>'
    assert extract_pills_from_html(html) == []
