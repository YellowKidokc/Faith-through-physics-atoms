#!/usr/bin/env python3
"""Cross-tag Lean formalization chunks against the Faith Through Physics canon.

Reads the SQLite database produced by lean_index.py, loads canon text from
mothership pills and selected markdown corpora, embeds both sides with the same
model, and writes a JSONL file of high-similarity cross-tags.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import yaml
from sentence_transformers import SentenceTransformer

DEFAULT_DB = Path(r"E:\faiththruphysics-vectors\lean-cocoindex.db")
DEFAULT_MODEL = Path(r"X:\05_MODELS\M19_03_EMBEDDINGS_FAST")
DEFAULT_OUT = Path(r"E:\faiththruphysics-vectors\lean-cross-tags.jsonl")

CANON_GLOBS: list[str] = [
    "mothership/pills/**/*.pill.yaml",
    "mothership/pills/**/*.yaml",
    "axioms/**/*.md",
    "canon/**/*.md",
    "_docs/**/*.md",
    "_INBOX_HARVEST_TRUTH_CARDS/**/*.md",
]

ROOT = Path(__file__).resolve().parent


@dataclass
class TextChunk:
    id: str
    source: str
    title: str
    text: str
    embedding: np.ndarray | None = None


def cos_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def load_lean_chunks(db_path: Path) -> list[TextChunk]:
    conn = sqlite3.connect(str(db_path))
    conn.enable_load_extension(True)
    # sqlite-vec may or may not be present; we only need raw bytes here.
    try:
        conn.load_extension("vec0")
    except Exception:
        pass
    rows = conn.execute(
        "SELECT id, source, filename, chunk_type, title, text, embedding FROM lean_chunks"
    ).fetchall()
    conn.close()

    chunks = []
    for row in rows:
        chunk_id, source, filename, chunk_type, title, text, emb_bytes = row
        vec = np.frombuffer(emb_bytes, dtype=np.float32)
        chunks.append(TextChunk(
            id=chunk_id,
            source=source,
            title=f"{chunk_type}: {title}",
            text=text,
            embedding=vec,
        ))
    return chunks


def extract_pill_text(path: Path, data: dict) -> str:
    """Pull the meaningful text out of a pill YAML."""
    parts: list[str] = []
    face = data.get("face", {}) if isinstance(data.get("face"), dict) else {}
    veins = data.get("veins", {}) if isinstance(data.get("veins"), dict) else {}

    for key in ("name", "term", "plain", "statement", "description"):
        val = face.get(key)
        if isinstance(val, str) and val.strip():
            parts.append(val.strip())

    for key in ("moduleTitle", "moduleID", "domain", "treeBranch", "questionType",
                "logicalForce", "falsificationCondition", "propagationTest",
                "worldviewsEliminated", "intendedStatus", "importStatusReason"):
        val = veins.get(key) if isinstance(veins, dict) else None
        if isinstance(val, str) and val.strip():
            parts.append(f"{key}: {val.strip()}")

    keywords = veins.get("keywords") if isinstance(veins, dict) else None
    if isinstance(keywords, list):
        parts.append("keywords: " + ", ".join(str(k) for k in keywords if k))

    return "\n".join(parts)


def chunk_markdown(text: str, source: str) -> list[TextChunk]:
    """Split markdown on headers and return substantive chunks."""
    chunks: list[TextChunk] = []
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
            chunk_text = f"{current_title}\n{body}"
            chunk_id = hashlib.sha256(f"{source}|{current_title}|{body[:120]}".encode()).hexdigest()[:24]
            chunks.append(TextChunk(
                id=chunk_id,
                source=source,
                title=current_title,
                text=chunk_text,
            ))
    return chunks


def load_canon_chunks(root: Path, globs: Iterable[str]) -> list[TextChunk]:
    chunks: list[TextChunk] = []
    seen: set[str] = set()
    for pattern in globs:
        for path in root.glob(pattern):
            if not path.is_file():
                continue
            key = str(path.resolve())
            if key in seen:
                continue
            seen.add(key)
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            if path.suffix.lower() in (".yaml", ".yml") or path.name.endswith(".pill.yaml"):
                try:
                    data = yaml.safe_load(text)
                except Exception:
                    data = None
                if not isinstance(data, dict):
                    continue
                extracted = extract_pill_text(path, data)
                if len(extracted.split()) >= 5:
                    chunk_id = hashlib.sha256(f"{key}|{extracted[:120]}".encode()).hexdigest()[:24]
                    title = data.get("face", {}).get("name", path.stem) if isinstance(data.get("face"), dict) else path.stem
                    chunks.append(TextChunk(
                        id=chunk_id,
                        source=str(path),
                        title=title,
                        text=extracted,
                    ))
            elif path.suffix.lower() == ".md":
                chunks.extend(chunk_markdown(text, str(path)))
    return chunks


def embed_chunks(chunks: list[TextChunk], model: SentenceTransformer, batch_size: int = 32) -> None:
    texts = [c.text for c in chunks]
    for i in range(0, len(texts), batch_size):
        batch_texts = texts[i:i + batch_size]
        batch_vecs = model.encode(
            batch_texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        for chunk, vec in zip(chunks[i:i + batch_size], batch_vecs):
            chunk.embedding = vec.astype(np.float32)


def write_cross_tags(
    lean_chunks: list[TextChunk],
    canon_chunks: list[TextChunk],
    out_path: Path,
    threshold: float = 0.55,
    top_k: int = 5,
) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not canon_chunks:
        out_path.write_text("", encoding="utf-8")
        return 0

    canon_matrix = np.stack([c.embedding for c in canon_chunks])
    canon_norms = np.linalg.norm(canon_matrix, axis=1, keepdims=True)
    count = 0
    with out_path.open("w", encoding="utf-8") as f:
        for lean in lean_chunks:
            if lean.embedding is None:
                continue
            scores = canon_matrix @ lean.embedding / (canon_norms.squeeze() * np.linalg.norm(lean.embedding))
            top_idx = np.argpartition(scores, -top_k)[-top_k:]
            top_idx = top_idx[np.argsort(-scores[top_idx])]
            for idx in top_idx:
                score = float(scores[idx])
                if score < threshold:
                    continue
                canon = canon_chunks[idx]
                record = {
                    "lean_chunk_id": lean.id,
                    "lean_source": lean.source,
                    "lean_title": lean.title,
                    "lean_text": lean.text,
                    "canon_chunk_id": canon.id,
                    "canon_source": canon.source,
                    "canon_title": canon.title,
                    "canon_text": canon.text,
                    "score": round(score, 6),
                }
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
                count += 1
    return count


def main(
    db_path: Path = DEFAULT_DB,
    model_path: Path = DEFAULT_MODEL,
    out_path: Path = DEFAULT_OUT,
    threshold: float = 0.55,
    top_k: int = 5,
) -> None:
    print(f"Loading Lean chunks from {db_path}")
    lean_chunks = load_lean_chunks(db_path)
    print(f"  -> {len(lean_chunks)} Lean chunks")

    print(f"Loading canon chunks from {ROOT}")
    canon_chunks = load_canon_chunks(ROOT, CANON_GLOBS)
    print(f"  -> {len(canon_chunks)} canon chunks")

    print(f"Loading embedder from {model_path}")
    model = SentenceTransformer(str(model_path), device="cpu")

    print("Embedding canon chunks...")
    embed_chunks(canon_chunks, model)

    print(f"Writing cross-tags (threshold={threshold}, top_k={top_k}) to {out_path}")
    count = write_cross_tags(lean_chunks, canon_chunks, out_path, threshold, top_k)
    print(f"  -> {count} cross-tags written")

    # Print a small sample.
    if count > 0:
        print("\nSample matches:")
        with out_path.open("r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if i >= 5:
                    break
                rec = json.loads(line)
                print(f"  [{rec['score']:.3f}] {rec['lean_title']}  <->  {rec['canon_title']}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Cross-tag Lean chunks against canon")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--threshold", type=float, default=0.55)
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()
    main(args.db, args.model, args.out, args.threshold, args.top_k)
