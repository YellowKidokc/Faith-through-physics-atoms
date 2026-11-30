#!/usr/bin/env python3
"""CocoIndex pipeline: index the full Lean formalization corpus into SQLite.

Reads CLEAN_FILES_LOCATIONS.csv, resolves each Lean file, extracts
doc-comment/declaration/markdown chunks, embeds them, and stores them in a
local SQLite table for downstream cross-tagging against the broader Faith
Through Physics corpus.
"""
from __future__ import annotations

import csv
import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

import cocoindex as coco
import numpy as np
from cocoindex.connectors import sqlite
from sentence_transformers import SentenceTransformer

DEFAULT_CSV = Path(r"\\192.168.2.50\h_hp\Desktop\CLEAN_FILES_LOCATIONS.csv")
DEFAULT_DB = Path(r"E:\faiththruphysics-vectors\lean-cocoindex.db")
DEFAULT_MODEL = Path(r"X:\05_MODELS\M19_03_EMBEDDINGS_FAST")

EMBEDDER = coco.ContextKey[SentenceTransformer]("embedder")
SQLITE_DB = coco.ContextKey[sqlite.ManagedConnection]("sqlite_db")


@dataclass
class LeanChunk:
    id: str
    source: str
    filename: str
    chunk_type: str
    title: str
    text: str
    embedding: bytes
    created_at: str


def chunk_id(filename: str, chunk_type: str, text: str, index: int) -> str:
    base = f"{filename}|{chunk_type}|{index}|{text[:80]}"
    return hashlib.sha256(base.encode("utf-8")).hexdigest()[:24]


def extract_lean_chunks(text: str, filename: str) -> list[dict]:
    chunks = []
    # Doc-comment blocks /-! ... -/ and /-- ... -/
    doc_blocks = list(re.finditer(r"(?s)/-(!|-)\s*(.*?)\s*-\/", text))
    for i, m in enumerate(doc_blocks):
        body = re.sub(r"\s+", " ", m.group(2)).strip()
        if len(body.split()) >= 5:
            chunks.append({
                "type": "lean_doc",
                "title": f"doc block {i + 1}",
                "text": body,
            })
    # Theorem / definition / structure / lemma blocks with optional preceding doc comment
    theorem_blocks = re.finditer(
        r"(?s)(/--\s*(.*?)\s*--/)?\s*(theorem|def|structure|lemma)\s+(\w+)", text)
    for i, m in enumerate(theorem_blocks):
        name = m.group(4)
        doc = re.sub(r"\s+", " ", m.group(2) or "").strip()
        decl_type = m.group(3)
        chunks.append({
            "type": "lean_decl",
            "title": f"{decl_type} {name}",
            "text": f"{name}: {doc}".strip() if doc else name,
        })
    out = []
    for idx, c in enumerate(chunks):
        c["id"] = chunk_id(filename, c["type"], c["text"], idx)
        out.append(c)
    return out


def extract_markdown_chunks(text: str, filename: str) -> list[dict]:
    chunks = []
    parts = re.split(r"(?m)^(#+)\s+", text)
    current_title = "intro"
    for i in range(1, len(parts), 2):
        heading = parts[i + 1].split("\n", 1)[0].strip()
        body = parts[i + 1][len(heading):].strip() if len(parts[i + 1]) > len(heading) else ""
        if heading:
            current_title = heading
        body = re.sub(r"(?s)<!--.*?-->", " ", body)
        body = re.sub(r"\s+", " ", body).strip()
        if len(body.split()) >= 10:
            chunks.append({
                "type": "markdown",
                "title": current_title,
                "text": body,
            })
    out = []
    for idx, c in enumerate(chunks):
        c["id"] = chunk_id(filename, c["type"], c["text"], idx)
        out.append(c)
    return out


def resolve_csv_path(raw: str) -> Path | None:
    """Best-effort resolution of a path from the CSV."""
    raw = raw.strip()
    if not raw:
        return None
    p = Path(raw)
    if p.exists():
        return p
    if len(raw) >= 2 and raw[1] == ":":
        drive = raw[0].upper()
        rest = raw[2:].lstrip("\\/")
        unc = Path(rf"\\192.168.2.50\h_hp\{rest}")
        if unc.exists():
            return unc
    return None


def load_lean_file_list(csv_path: Path) -> list[Path]:
    """Load the CSV and return a list of reachable Lean file paths."""
    files: list[Path] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            inbox = resolve_csv_path(row.get("inbox_path", ""))
            original = resolve_csv_path(row.get("original_location", ""))
            chosen = inbox or original
            if chosen is None:
                continue
            if chosen.suffix.lower() == ".lean" and chosen.exists():
                files.append(chosen)
    seen: set[str] = set()
    out: list[Path] = []
    for p in files:
        key = str(p.resolve())
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


@coco.lifespan
def coco_lifespan(builder: coco.EnvironmentBuilder) -> Iterator[None]:
    builder.settings.db_path = DEFAULT_DB.with_suffix(".state.db")
    builder.provide(EMBEDDER, SentenceTransformer(str(DEFAULT_MODEL), device="cpu"))
    conn = sqlite.connect(DEFAULT_DB, load_vec="auto")
    builder.provide(SQLITE_DB, conn)
    yield
    conn.close()


@coco.fn(memo=True)
async def process_file_path(
    file_path: Path,
    table: sqlite.TableTarget[LeanChunk],
) -> None:
    try:
        raw = file_path.read_text(encoding="utf-8")
    except Exception as exc:
        raise RuntimeError(f"failed to read {file_path}: {exc}") from exc

    filename = file_path.name
    if filename.endswith(".lean"):
        chunks = extract_lean_chunks(raw, filename)
    elif filename.endswith(".md"):
        chunks = extract_markdown_chunks(raw, filename)
    else:
        return

    if not chunks:
        return

    embedder = coco.use_context(EMBEDDER)
    texts = [c["text"] for c in chunks]
    vectors = embedder.encode(
        texts,
        batch_size=8,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    now = datetime.now(timezone.utc).isoformat()
    for c, vec in zip(chunks, vectors):
        table.declare_row(row=LeanChunk(
            id=c["id"],
            source=str(file_path),
            filename=filename,
            chunk_type=c["type"],
            title=c["title"],
            text=c["text"],
            embedding=vec.astype(np.float32).tobytes(),
            created_at=now,
        ))


@coco.fn
async def app_main(csv_path: Path) -> None:
    DEFAULT_DB.parent.mkdir(parents=True, exist_ok=True)

    table = await sqlite.mount_table_target(
        SQLITE_DB,
        table_name="lean_chunks",
        table_schema=await sqlite.TableSchema.from_class(LeanChunk, primary_key=["id"]),
    )

    lean_files = load_lean_file_list(csv_path)
    if not lean_files:
        raise RuntimeError(f"no reachable Lean files found in {csv_path}")

    items = [(str(p.resolve()), p) for p in lean_files]
    await coco.mount_each(process_file_path, items, table)


app = coco.App(
    coco.AppConfig(name="LeanIndexer"),
    app_main,
    csv_path=DEFAULT_CSV,
)
