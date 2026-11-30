"""CocoIndex Flow B: extract corpus graph (chunks, entities, triples, proposals)."""

from __future__ import annotations

import asyncio
import json
import os
import pathlib
import re
import uuid
from collections.abc import AsyncIterator
from typing import Any

import asyncpg
import cocoindex as coco
import numpy as np
from cocoindex.connectors import localfs
from cocoindex.ops.text import RecursiveSplitter
from cocoindex.resources.file import FileLike, PatternFilePathMatcher

from db.client import DEFAULT_DSN


PG_POOL = coco.ContextKey[asyncpg.Pool]("pg_pool")
EMBEDDER = coco.ContextKey[Any]("embedder")


def _simple_extract_entities(text: str, source_file: str) -> list[dict[str, Any]]:
    """Stub entity extractor: finds capitalized phrases as entities."""
    seen = set()
    entities = []
    for match in re.finditer(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", text):
        label = match.group(0)
        key = label.lower()
        if key in seen or len(label) < 4:
            continue
        seen.add(key)
        entities.append(
            {
                "label": label,
                "kind": "concept",
                "source_file": source_file,
            }
        )
    return entities


def _simple_extract_triples(text: str, source_file: str) -> list[dict[str, Any]]:
    """Stub triple extractor: very simple SVO patterns."""
    triples = []
    for match in re.finditer(r"\b([A-Z][a-z]+(?:\s+[a-z]+){0,5})\s+(is|was|means|implies|supports|challenges)\s+([a-z]+\s+(?:[a-z]+\s){0,5}[a-z]+)", text, re.IGNORECASE):
        triples.append(
            {
                "subject": match.group(1).strip(),
                "predicate": match.group(2).strip(),
                "object": match.group(3).strip(),
                "source_file": source_file,
                "confidence": 0.3,
            }
        )
    return triples


@coco.fn(memo=True)
async def chunk_file(file: FileLike) -> list[tuple[int, str]]:
    """Split a markdown file into text chunks."""
    text = await file.read_text()
    splitter = RecursiveSplitter()
    chunks = splitter.split(text, chunk_size=500, chunk_overlap=50)
    return [(i, c.text) for i, c in enumerate(chunks)]


@coco.fn(memo=True)
async def embed_chunk(chunk_index: int, text: str, source_file: str) -> tuple[int, str, str, list[float]]:
    """Embed a single chunk and return its vector."""
    embedder = coco.use_context(EMBEDDER)
    vector = await embedder.embed(text)
    return chunk_index, source_file, text, vector.tolist()


@coco.fn(memo=True)
async def extract_entities(text: str, source_file: str) -> list[dict[str, Any]]:
    """Extract entities from text (stub heuristic)."""
    return _simple_extract_entities(text, source_file)


@coco.fn(memo=True)
async def extract_triples(text: str, source_file: str) -> list[dict[str, Any]]:
    """Extract SPO triples from text (stub heuristic)."""
    return _simple_extract_triples(text, source_file)


@coco.fn
async def store_corpus(
    file: FileLike,
    chunks: list[tuple[int, str, str, list[float]]],
    entities: list[dict[str, Any]],
    triples: list[dict[str, Any]],
) -> None:
    """Persist chunks, entities, and triples to the corpus graph."""
    pool = coco.use_context(PG_POOL)
    source_file = str(file.file_path.path)
    embedder = coco.use_context(EMBEDDER)

    async with pool.acquire() as conn:
        for chunk_index, _, text, vector in chunks:
            await conn.execute(
                """
                INSERT INTO corpus_chunks (source_file, chunk_index, text, embedding)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (source_file, chunk_index) DO UPDATE SET
                    text = EXCLUDED.text,
                    embedding = EXCLUDED.embedding
                """,
                source_file,
                chunk_index,
                text,
                json.dumps(vector),
            )

        entity_ids = {}
        for entity in entities:
            label = entity["label"]
            # Deterministic entity id from source + label.
            entity_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source_file}:{label}"))
            entity_ids[label] = entity_id
            emb = await embedder.embed(label)
            await conn.execute(
                """
                INSERT INTO corpus_entities (id, label, kind, source_file, embedding)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT (id) DO UPDATE SET
                    label = EXCLUDED.label,
                    kind = EXCLUDED.kind,
                    source_file = EXCLUDED.source_file,
                    embedding = EXCLUDED.embedding
                """,
                entity_id,
                label,
                entity["kind"],
                source_file,
                json.dumps(emb.tolist()),
            )

        for triple in triples:
            await conn.execute(
                """
                INSERT INTO corpus_triples (subject, predicate, object, source_file, confidence)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT DO NOTHING
                """,
                triple["subject"],
                triple["predicate"],
                triple["object"],
                source_file,
                triple.get("confidence"),
            )

        await _propose_links_for_source(conn, source_file)


@coco.fn
async def propose_links() -> None:
    """Generate link_proposals by matching corpus entity labels to canon node titles/aliases."""
    pool = coco.use_context(PG_POOL)
    async with pool.acquire() as conn:
        canon_rows = await conn.fetch(
            "SELECT id, title, aliases FROM canon_nodes WHERE status != 'blocked'"
        )
        entity_rows = await conn.fetch("SELECT id, label FROM corpus_entities")

        proposals = []
        for canon in canon_rows:
            canon_id = canon["id"]
            targets = {canon["title"].lower()}
            targets.update(a.lower() for a in (canon["aliases"] or []))
            for entity in entity_rows:
                label = entity["label"].lower()
                if label in targets or any(label in t or t in label for t in targets):
                    proposals.append((canon_id, entity["id"], 0.7))

        for canon_id, entity_id, score in proposals:
            await conn.execute(
                """
                INSERT INTO link_proposals (canon_node_id, corpus_entity_id, score, status)
                VALUES ($1, $2, $3, 'pending')
                ON CONFLICT (canon_node_id, corpus_entity_id) DO UPDATE SET
                    score = EXCLUDED.score,
                    status = 'pending'
                """,
                canon_id,
                entity_id,
                score,
            )


async def _propose_links_for_source(conn: asyncpg.Connection, source_file: str) -> None:
    """Match entities from one source file against canon nodes and write proposals."""
    canon_rows = await conn.fetch(
        "SELECT id, title, aliases FROM canon_nodes WHERE status != 'blocked'"
    )
    entity_rows = await conn.fetch(
        "SELECT id, label FROM corpus_entities WHERE source_file = $1", source_file
    )

    proposals = []
    for canon in canon_rows:
        canon_id = canon["id"]
        targets = {canon["title"].lower()}
        targets.update(a.lower() for a in (canon["aliases"] or []))
        for entity in entity_rows:
            label = entity["label"].lower()
            if label in targets or any(label in t or t in label for t in targets):
                proposals.append((canon_id, entity["id"], 0.7))

    for canon_id, entity_id, score in proposals:
        await conn.execute(
            """
            INSERT INTO link_proposals (canon_node_id, corpus_entity_id, score, status)
            VALUES ($1, $2, $3, 'pending')
            ON CONFLICT (canon_node_id, corpus_entity_id) DO UPDATE SET
                score = EXCLUDED.score,
                status = 'pending'
            """,
            canon_id,
            entity_id,
            score,
        )


@coco.lifespan
async def coco_lifespan(builder: coco.EnvironmentBuilder) -> AsyncIterator[None]:
    """Set up CocoIndex state DB, Postgres pool, and embedder."""
    builder.settings.db_path = pathlib.Path("./cocoindex_flow_b.db")
    dsn = os.environ.get("TP_DATABASE_URL", DEFAULT_DSN)
    pool = await asyncpg.create_pool(dsn, min_size=1, max_size=4)
    if pool is None:
        raise RuntimeError("Could not create Postgres pool")
    builder.provide(PG_POOL, pool)

    try:
        from cocoindex.ops.sentence_transformers import SentenceTransformerEmbedder

        embedder = SentenceTransformerEmbedder("sentence-transformers/all-MiniLM-L6-v2")
        builder.provide(EMBEDDER, embedder)
    except Exception as exc:
        await pool.close()
        raise RuntimeError(f"Could not load embedder: {exc}") from exc

    try:
        yield
    finally:
        await asyncio.wait_for(pool.close(), timeout=10.0)


@coco.fn
async def app_main(corpus_dir: pathlib.Path) -> None:
    """Flow B: watch markdown files, extract corpus graph, propose links."""
    files = localfs.walk_dir(
        corpus_dir,
        recursive=True,
        path_matcher=PatternFilePathMatcher(
            included_patterns=["**/*.md"],
            excluded_patterns=["**/broken/**"],
        ),
    )

    async def process_file(file: FileLike) -> None:
        chunks_with_text = await chunk_file(file)
        embedded_chunks = []
        for idx, text in chunks_with_text:
            embedded_chunks.append(await embed_chunk(idx, text, str(file.file_path.path)))

        full_text = await file.read_text()
        entities = await extract_entities(full_text, str(file.file_path.path))
        triples = await extract_triples(full_text, str(file.file_path.path))

        await store_corpus(file, embedded_chunks, entities, triples)

    await coco.mount_each(process_file, files.items())


app = coco.App(
    coco.AppConfig(name="FlowBCorpusExtraction"),
    app_main,
    corpus_dir=pathlib.Path("fixtures"),
)
