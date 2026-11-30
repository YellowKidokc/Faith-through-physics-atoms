"""Pilot gate tests.

Gate 1: all valid fixtures validate; the broken fixture fails loudly.
Gate 2: Flow A populated the canon graph with typed nodes and edges.
Gate 3: Flow B produced at least one link_proposal from corpus to canon.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from db.client import get_connection
from validators.pill_parser import PillValidationError, parse_pill


FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"


def test_gate_1_all_valid_fixtures_parse() -> None:
    """All valid fixtures must parse without error."""
    valid_files = sorted(FIXTURES_DIR.glob("[0-9][0-9]_*.md"))
    valid_files = [p for p in valid_files if "broken" not in p.name]
    assert len(valid_files) >= 10, f"Expected at least 10 valid fixtures, found {len(valid_files)}"

    parsed = []
    for path in valid_files:
        parsed.append(parse_pill(path))

    classes = {type(p.pill.canon).__name__ for p in parsed}
    expected_classes = {"Work", "Claim", "Testimony", "Crossing", "Block"}
    assert expected_classes.issubset(classes), f"Missing original node classes: {expected_classes - classes}"


def test_gate_1_broken_fixture_fails_loudly() -> None:
    """The deliberately broken fixture must fail validation with a useful error."""
    broken = FIXTURES_DIR / "broken" / "11_broken_invalid_class.md"
    assert broken.exists()

    with pytest.raises(PillValidationError) as exc_info:
        parse_pill(broken)

    error = str(exc_info.value)
    assert "broken" in error.lower() or "not_a_real_class" in error


@pytest.mark.skipif(
    os.environ.get("TP_DATABASE_URL") is None,
    reason="Postgres not configured (set TP_DATABASE_URL to run DB gates)",
)
def test_gate_2_flow_a_populated_canon_graph() -> None:
    """Flow A ingested pills into canon_nodes and canon_edges."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM canon_nodes")
            node_count = cur.fetchone()[0]
            assert node_count >= 10, f"Expected >=10 canon nodes, found {node_count}"

            cur.execute("SELECT node_class, COUNT(*) FROM canon_nodes GROUP BY node_class")
            class_counts = {row[0]: row[1] for row in cur.fetchall()}
            expected_classes = {
                "work", "claim", "testimony", "crossing", "block",
                "paper", "series", "domain",
            }
            assert expected_classes.issubset(class_counts.keys()), (
                f"Missing node classes: {expected_classes - class_counts.keys()}"
            )

            cur.execute("SELECT COUNT(*) FROM canon_edges")
            edge_count = cur.fetchone()[0]
            assert edge_count >= 1, f"Expected >=1 canon edges, found {edge_count}"


@pytest.mark.skipif(
    os.environ.get("TP_DATABASE_URL") is None,
    reason="Postgres not configured (set TP_DATABASE_URL to run DB gates)",
)
def test_gate_3_flow_b_produced_link_proposals() -> None:
    """Flow B extracted corpus entities and proposed links to canon nodes."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM corpus_entities")
            entity_count = cur.fetchone()[0]
            assert entity_count >= 1, f"Expected >=1 corpus entities, found {entity_count}"

            cur.execute("SELECT COUNT(*) FROM corpus_triples")
            triple_count = cur.fetchone()[0]
            assert triple_count >= 1, f"Expected >=1 corpus triples, found {triple_count}"

            cur.execute("SELECT COUNT(*) FROM link_proposals WHERE status = 'pending'")
            proposal_count = cur.fetchone()[0]
            assert proposal_count >= 1, f"Expected >=1 pending link_proposals, found {proposal_count}"


def test_schema_generated_files_exist() -> None:
    """Generated schema artifacts must be present."""
    generated_dir = Path(__file__).resolve().parent.parent / "schema" / "generated"
    assert (generated_dir / "theophysics.jsonschema.json").exists()
    assert (generated_dir / "theophysics_pydantic.py").exists()


def test_migrations_files_exist() -> None:
    """Up/down migration files must be present."""
    migrations_dir = Path(__file__).resolve().parent.parent / "db" / "migrations"
    assert (migrations_dir / "001_pilot.up.sql").exists()
    assert (migrations_dir / "001_pilot.down.sql").exists()
