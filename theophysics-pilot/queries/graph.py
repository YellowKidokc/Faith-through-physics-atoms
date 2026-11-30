"""Query CLI for navigating the Theophysics canon graph.

Examples:
    python -m queries.graph --series https://faiththruphysics.com/id/series-resurrection-evidence
    python -m queries.graph --paper https://faiththruphysics.com/id/paper-habermas-ch03 --depth 2
    python -m queries.graph --class claim --layer theology --status unread --format table
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any

from db.client import get_connection


@dataclass(frozen=True)
class CanonNode:
    id: str
    node_class: str
    title: str
    layer: str
    grade: str
    status: str


@dataclass(frozen=True)
class CanonEdge:
    id: str
    edge_type: str
    from_node: str
    to_node: str


def list_nodes(
    node_class: str | None = None,
    layer: str | None = None,
    status: str | None = None,
    limit: int = 100,
) -> list[CanonNode]:
    """Return canon nodes matching optional filters."""
    conditions = ["1=1"]
    params: list[Any] = []
    if node_class:
        conditions.append("node_class = %s")
        params.append(node_class)
    if layer:
        conditions.append("layer = %s")
        params.append(layer)
    if status:
        conditions.append("status = %s")
        params.append(status)

    sql = (
        "SELECT id, node_class, title, layer, grade, status FROM canon_nodes "
        f"WHERE {' AND '.join(conditions)} ORDER BY node_class, title LIMIT %s"
    )
    params.append(limit)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return [CanonNode(*row) for row in cur.fetchall()]


def get_node_with_edges(node_id: str, depth: int = 1) -> dict[str, Any]:
    """Return a node plus its inbound/outbound edges up to a given depth."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, node_class, title, layer, grade, status FROM canon_nodes WHERE id = %s",
                (node_id,),
            )
            row = cur.fetchone()
            if row is None:
                return {"node": None, "edges": []}

            node = CanonNode(*row)
            edges: list[CanonEdge] = []
            if depth >= 1:
                cur.execute(
                    """
                    SELECT id, edge_type, from_node, to_node FROM canon_edges
                    WHERE from_node = %s OR to_node = %s
                    ORDER BY edge_type
                    """,
                    (node_id, node_id),
                )
                edges = [CanonEdge(*r) for r in cur.fetchall()]

            return {"node": node, "edges": [asdict(e) for e in edges]}


def get_paper_overview(paper_id: str) -> dict[str, Any]:
    """Return a paper and its directly linked claims, series, and domains."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, node_class, title, layer, grade, status FROM canon_nodes WHERE id = %s",
                (paper_id,),
            )
            row = cur.fetchone()
            if row is None or row[1] != "paper":
                return {"paper": None, "claims": [], "series": [], "domains": []}

            paper = CanonNode(*row)
            claims: list[CanonNode] = []
            series: list[CanonNode] = []
            domains: list[CanonNode] = []

            cur.execute(
                """
                SELECT n.id, n.node_class, n.title, n.layer, n.grade, n.status
                FROM canon_edges e
                JOIN canon_nodes n ON n.id = e.to_node
                WHERE e.from_node = %s AND e.edge_type = 'paper_has_claim'
                ORDER BY n.title
                """,
                (paper_id,),
            )
            claims = [CanonNode(*r) for r in cur.fetchall()]

            cur.execute(
                """
                SELECT n.id, n.node_class, n.title, n.layer, n.grade, n.status
                FROM canon_edges e
                JOIN canon_nodes n ON n.id = e.to_node
                WHERE e.from_node = %s AND e.edge_type = 'paper_in_series'
                ORDER BY n.title
                """,
                (paper_id,),
            )
            series = [CanonNode(*r) for r in cur.fetchall()]

            cur.execute(
                """
                SELECT n.id, n.node_class, n.title, n.layer, n.grade, n.status
                FROM canon_edges e
                JOIN canon_nodes n ON n.id = e.to_node
                WHERE e.from_node = %s AND e.edge_type = 'paper_in_domain'
                ORDER BY n.title
                """,
                (paper_id,),
            )
            domains = [CanonNode(*r) for r in cur.fetchall()]

            return {
                "paper": asdict(paper),
                "claims": [asdict(c) for c in claims],
                "series": [asdict(s) for s in series],
                "domains": [asdict(d) for d in domains],
            }


def get_series_overview(series_id: str) -> dict[str, Any]:
    """Return a series and the papers/claims it contains."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, node_class, title, layer, grade, status FROM canon_nodes WHERE id = %s",
                (series_id,),
            )
            row = cur.fetchone()
            if row is None or row[1] != "series":
                return {"series": None, "papers": [], "claims": []}

            series = CanonNode(*row)
            papers: list[CanonNode] = []
            claims: list[CanonNode] = []

            cur.execute(
                """
                SELECT n.id, n.node_class, n.title, n.layer, n.grade, n.status
                FROM canon_edges e
                JOIN canon_nodes n ON n.id = e.from_node
                WHERE e.to_node = %s AND e.edge_type = 'paper_in_series'
                ORDER BY n.title
                """,
                (series_id,),
            )
            papers = [CanonNode(*r) for r in cur.fetchall()]

            for paper in papers:
                cur.execute(
                    """
                    SELECT n.id, n.node_class, n.title, n.layer, n.grade, n.status
                    FROM canon_edges e
                    JOIN canon_nodes n ON n.id = e.to_node
                    WHERE e.from_node = %s AND e.edge_type = 'paper_has_claim'
                    ORDER BY n.title
                    """,
                    (paper.id,),
                )
                claims.extend(CanonNode(*r) for r in cur.fetchall())

            return {
                "series": asdict(series),
                "papers": [asdict(p) for p in papers],
                "claims": [asdict(c) for c in claims],
            }


def get_domain_overview(domain_id: str) -> dict[str, Any]:
    """Return a domain and the papers/claims inside it."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, node_class, title, layer, grade, status FROM canon_nodes WHERE id = %s",
                (domain_id,),
            )
            row = cur.fetchone()
            if row is None or row[1] != "domain":
                return {"domain": None, "papers": [], "claims": []}

            domain = CanonNode(*row)
            papers: list[CanonNode] = []
            claims: list[CanonNode] = []

            cur.execute(
                """
                SELECT n.id, n.node_class, n.title, n.layer, n.grade, n.status
                FROM canon_edges e
                JOIN canon_nodes n ON n.id = e.from_node
                WHERE e.to_node = %s AND e.edge_type = 'paper_in_domain'
                ORDER BY n.title
                """,
                (domain_id,),
            )
            papers = [CanonNode(*r) for r in cur.fetchall()]

            cur.execute(
                """
                SELECT n.id, n.node_class, n.title, n.layer, n.grade, n.status
                FROM canon_edges e
                JOIN canon_nodes n ON n.id = e.from_node
                WHERE e.to_node = %s AND e.edge_type = 'claim_in_domain'
                ORDER BY n.title
                """,
                (domain_id,),
            )
            claims = [CanonNode(*r) for r in cur.fetchall()]

            return {
                "domain": asdict(domain),
                "papers": [asdict(p) for p in papers],
                "claims": [asdict(c) for c in claims],
            }


def _render_table(nodes: Sequence[CanonNode]) -> None:
    if not nodes:
        print("No nodes found.")
        return
    widths = {
        "id": max(len(n.id) for n in nodes),
        "class": max(len(n.node_class) for n in nodes),
        "title": max(len(n.title) for n in nodes),
        "layer": max(len(n.layer) for n in nodes),
        "grade": 5,
        "status": max(len(n.status) for n in nodes),
    }
    header = (
        f"{'id':<{widths['id']}}  "
        f"{'class':<{widths['class']}}  "
        f"{'title':<{widths['title']}}  "
        f"{'layer':<{widths['layer']}}  "
        f"{'grade':<{widths['grade']}}  "
        f"{'status':<{widths['status']}}"
    )
    print(header)
    print("-" * len(header))
    for n in nodes:
        print(
            f"{n.id:<{widths['id']}}  "
            f"{n.node_class:<{widths['class']}}  "
            f"{n.title:<{widths['title']}}  "
            f"{n.layer:<{widths['layer']}}  "
            f"{n.grade:<{widths['grade']}}  "
            f"{n.status:<{widths['status']}}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Query the Theophysics canon graph.")
    parser.add_argument("--series", help="Overview of a series node by ID")
    parser.add_argument("--domain", help="Overview of a domain node by ID")
    parser.add_argument("--paper", help="Overview of a paper node by ID")
    parser.add_argument("--node-id", help="Fetch one node and its edges")
    parser.add_argument("--class", dest="node_class", help="Filter by node class")
    parser.add_argument("--layer", help="Filter by layer")
    parser.add_argument("--status", help="Filter by status")
    parser.add_argument("--depth", type=int, default=1, help="Depth for --node-id")
    parser.add_argument("--limit", type=int, default=100, help="Max rows to return")
    parser.add_argument(
        "--format", choices=["json", "table"], default="table", help="Output format"
    )
    args = parser.parse_args(argv)

    if args.series:
        result = get_series_overview(args.series)
    elif args.domain:
        result = get_domain_overview(args.domain)
    elif args.paper:
        result = get_paper_overview(args.paper)
    elif args.node_id:
        result = get_node_with_edges(args.node_id, depth=args.depth)
    else:
        nodes = list_nodes(
            node_class=args.node_class,
            layer=args.layer,
            status=args.status,
            limit=args.limit,
        )
        if args.format == "json":
            print(json.dumps([asdict(n) for n in nodes], indent=2))
        else:
            _render_table(nodes)
        return 0

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        # Simple nested table rendering for overview results.
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
