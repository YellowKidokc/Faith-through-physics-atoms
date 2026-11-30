"""Tests that existing pills validate against the LinkML schema."""

from __future__ import annotations

from pathlib import Path

import pytest

try:
    import json

    import yaml
    from jsonschema import validate
    from linkml.generators.jsonschemagen import JsonSchemaGenerator

    LINKML_AVAILABLE = True
except ImportError:  # pragma: no cover
    LINKML_AVAILABLE = False


SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "pill.yaml"
DEMO_PILL = (
    Path(__file__).resolve().parent.parent
    / "pills"
    / "demo-v12"
    / "02_claim_atoms"
    / "demo-claim.pill.yaml"
)
CLAIM_BEACON_SCHEMA_PATH = (
    Path(__file__).resolve().parent.parent / "schemas" / "claim-beacon.yaml"
)
SAMPLE_BRIDGE_RECORD = (
    Path(__file__).resolve().parent.parent / "schemas" / "sample-bridge-record.yaml"
)


@pytest.mark.skipif(not LINKML_AVAILABLE, reason="linkml not installed")
def test_demo_pill_validates_against_linkml_schema() -> None:
    """The demo pill should conform to schemas/pill.yaml."""
    assert SCHEMA_PATH.exists(), f"Schema not found: {SCHEMA_PATH}"
    assert DEMO_PILL.exists(), f"Demo pill not found: {DEMO_PILL}"

    json_schema = json.loads(JsonSchemaGenerator(SCHEMA_PATH).serialize())
    pill = yaml.safe_load(DEMO_PILL.read_text(encoding="utf-8"))
    validate(instance=pill, schema=json_schema)


@pytest.mark.skipif(not LINKML_AVAILABLE, reason="linkml not installed")
def test_claim_beacon_bridge_record_validates() -> None:
    """A sample bridge record should conform to schemas/claim-beacon.yaml."""
    assert CLAIM_BEACON_SCHEMA_PATH.exists()
    assert SAMPLE_BRIDGE_RECORD.exists()

    json_schema = json.loads(
        JsonSchemaGenerator(CLAIM_BEACON_SCHEMA_PATH).serialize()
    )
    record = yaml.safe_load(SAMPLE_BRIDGE_RECORD.read_text(encoding="utf-8"))
    validate(instance=record, schema=json_schema)



