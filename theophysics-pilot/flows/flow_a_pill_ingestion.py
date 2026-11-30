"""CocoIndex Flow A: ingest yellow pills into the canon graph."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import pathlib
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import date
from typing import Any

import asyncpg
import cocoindex as coco
import yaml
from cocoindex.connectors import localfs
from cocoindex.resources.file import FileLike, PatternFilePathMatcher

from db.client import DEFAULT_DSN, content_hash
from schema.generated.theophysics_pydantic import Edge, YellowPill
from validators.pill_parser import ParsedPill, parse_pill


PG_POOL = coco.ContextKey[asyncpg.Pool]("pg_pool")


@dataclass
class CanonUpsert:
    """Result of upserting one pill into the canon graph."""

    node_id: str
    node_class: str
    title: str
    edges_upserted: int


def _node_payload(node: Any) -> dict[str, Any]:
    """Strip base fields to leave class-specific payload (JSON-serializable)."""
    base = {"id", "title", "aliases", "layer", "grade", "status", "created", "last_updated", "sources", "corpus_refs"}
    return {k: v for k, v in node.model_dump(mode="json").items() if k not in base and v is not None}


@coco.fn(memo=True)
async def parse_and_validate(file: FileLike) -> ParsedPill:
    """Parse a markdown file into a validated yellow pill."""
    text = await file.read_text()
    path = pathlib.Path(str(file.file_path.path))
    # Write to a temp file so parse_pill can use Path semantics.
    # In production this would read directly from bytes; temp file keeps the
    # existing parser reusable for the pilot.
    tmp = pathlib.Path("/tmp") / f"tp_pill_{hashlib.sha1(path.as_posix().encode()).hexdigest()}.md"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(text, encoding="utf-8")
    return parse_pill(tmp, fix_missing_id=False)


@coco.fn
async def upsert_canon(pill: ParsedPill) -> CanonUpsert:
    """Write a validated pill into Postgres canon tables."""
    pool = coco.use_context(PG_POOL)
    node = pill.pill.canon
    node_class = type(node).__name__.lower()
    payload = _node_payload(node)
    raw = json.loads(node.model_dump_json())
    h = content_hash(pill.raw_frontmatter)

    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO canon_nodes (id, node_class, title, aliases, layer, grade, status,
                                     created, last_updated, sources, corpus_refs, payload,
                                     source_file, content_hash)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14)
            ON CONFLICT (id) DO UPDATE SET
                node_class = EXCLUDED.node_class,
                title = EXCLUDED.title,
                aliases = EXCLUDED.aliases,
                layer = EXCLUDED.layer,
                grade = EXCLUDED.grade,
                status = EXCLUDED.status,
                created = EXCLUDED.created,
                last_updated = EXCLUDED.last_updated,
                sources = EXCLUDED.sources,
                corpus_refs = EXCLUDED.corpus_refs,
                payload = EXCLUDED.payload,
                source_file = EXCLUDED.source_file,
                content_hash = EXCLUDED.content_hash,
                updated_at = now()
            """,
            node.id,
            node_class,
            node.title,
            node.aliases,
            node.layer,
            node.grade,
            node.status,
            node.created,
            node.last_updated,
            node.sources,
            node.corpus_refs,
            json.dumps(payload),
            str(pill.path),
            h,
        )

        edges = pill.pill.edges or []
        for edge in edges:
            await conn.execute(
                """
                INSERT INTO canon_edges (id, edge_type, from_node, to_node, contract_ref,
                                         confidence, open, source_file)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                ON CONFLICT (id) DO UPDATE SET
                    edge_type = EXCLUDED.edge_type,
                    from_node = EXCLUDED.from_node,
                    to_node = EXCLUDED.to_node,
                    contract_ref = EXCLUDED.contract_ref,
                    confidence = EXCLUDED.confidence,
                    open = EXCLUDED.open,
                    source_file = EXCLUDED.source_file
                """,
                edge.id,
                edge.edge_type,
                edge.from_node,
                edge.to_node,
                edge.contract_ref,
                edge.confidence,
                edge.open,
                str(pill.path),
            )

    return CanonUpsert(node_id=node.id, node_class=node_class, title=node.title, edges_upserted=len(edges))


@coco.lifespan
async def coco_lifespan(builder: coco.EnvironmentBuilder) -> AsyncIterator[None]:
    """Set up CocoIndex state DB and Postgres pool."""
    builder.settings.db_path = pathlib.Path("./cocoindex_flow_a.db")
    dsn = os.environ.get("TP_DATABASE_URL", DEFAULT_DSN)
    pool = await asyncpg.create_pool(dsn, min_size=1, max_size=4)
    if pool is None:
        raise RuntimeError("Could not create Postgres pool")
    builder.provide(PG_POOL, pool)
    try:
        yield
    finally:
        await asyncio.wait_for(pool.close(), timeout=10.0)


@coco.fn
async def app_main(corpus_dir: pathlib.Path) -> None:
    """Flow A: watch markdown files and upsert validated pills."""
    files = localfs.walk_dir(
        corpus_dir,
        recursive=True,
        path_matcher=PatternFilePathMatcher(
            included_patterns=["**/*.md"],
            excluded_patterns=["**/broken/**"],
        ),
    )

    async def process_file(file: FileLike) -> None:
        pill = await parse_and_validate(file)
        await upsert_canon(pill)

    await coco.mount_each(process_file, files.items())


app = coco.App(
    coco.AppConfig(name="FlowAPillIngestion"),
    app_main,
    corpus_dir=pathlib.Path("fixtures"),
)
