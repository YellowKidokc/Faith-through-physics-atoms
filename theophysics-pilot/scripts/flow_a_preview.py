"""Flow A dry-run preview: parse fixtures and print SQL that would run."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from validators.pill_parser import parse_pills


def _preview(pill: Any, content_hash: str) -> list[str]:
    """Return SQL statements that Flow A would execute for this pill."""
    node = pill.pill.canon
    node_class = type(node).__name__.lower()
    payload = {k: v for k, v in node.model_dump().items() if k not in {
        "id", "title", "aliases", "layer", "grade", "status", "created", "last_updated",
        "sources", "corpus_refs", "class_",
    } and v is not None}

    sql = [
        "-- Upsert canon node",
        f"""INSERT INTO canon_nodes (id, node_class, title, aliases, layer, grade, status,
    created, last_updated, sources, corpus_refs, payload, source_file, content_hash)
VALUES (
    '{node.id}', '{node_class}', '{node.title.replace(chr(39), chr(39)+chr(39))}',
    {node.aliases or '{}'}, '{node.layer}', '{node.grade}', '{node.status}',
    '{node.created}', '{node.last_updated}', {node.sources or '{}'},
    {node.corpus_refs or '{}'}, '{json.dumps(payload)}',
    '{str(pill.path)}', '{content_hash}'
)
ON CONFLICT (id) DO UPDATE SET
    node_class = EXCLUDED.node_class, title = EXCLUDED.title, ...;""",
    ]

    for edge in pill.pill.edges or []:
        sql.append(
            f"""INSERT INTO canon_edges (id, edge_type, from_node, to_node, contract_ref,
    confidence, open, source_file)
VALUES ('{edge.id}', '{edge.edge_type}', '{edge.from_node}', '{edge.to_node}',
    {f"'{edge.contract_ref}'" if edge.contract_ref else 'NULL'},
    {edge.confidence if edge.confidence is not None else 'NULL'},
    {edge.open if edge.open is not None else 'NULL'},
    '{str(pill.path)}')
ON CONFLICT (id) DO UPDATE SET edge_type = EXCLUDED.edge_type, ...;"""
        )
    return sql


def main() -> int:
    parser = argparse.ArgumentParser(description="Flow A dry-run preview")
    parser.add_argument("--dir", type=Path, default=Path("fixtures"))
    args = parser.parse_args()

    pills = parse_pills(args.dir)
    for pill in pills:
        print(f"-- Source: {pill.path}")
        for stmt in _preview(pill, "<hash>"):
            print(stmt)
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
