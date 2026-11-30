"""Postgres client helpers for the pilot."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import psycopg


DEFAULT_DSN = os.environ.get(
    "TP_DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/theophysics_pilot"
)


def get_connection(dsn: str | None = None) -> psycopg.Connection:
    """Open a psycopg connection."""
    return psycopg.connect(dsn or DEFAULT_DSN)


def content_hash(data: dict[str, Any]) -> str:
    """Stable sha256 for a dict."""
    payload = json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def apply_migrations(dsn: str | None = None, migrations_dir: Path | None = None) -> None:
    """Apply all *.up.sql migrations in order."""
    if migrations_dir is None:
        migrations_dir = Path(__file__).resolve().parent / "migrations"

    files = sorted(migrations_dir.glob("*.up.sql"))
    with get_connection(dsn) as conn:
        with conn.cursor() as cur:
            for path in files:
                cur.execute(path.read_text(encoding="utf-8"))
        conn.commit()


def reset_migrations(dsn: str | None = None, migrations_dir: Path | None = None) -> None:
    """Apply all *.down.sql migrations in reverse order."""
    if migrations_dir is None:
        migrations_dir = Path(__file__).resolve().parent / "migrations"

    files = sorted(migrations_dir.glob("*.down.sql"), reverse=True)
    with get_connection(dsn) as conn:
        with conn.cursor() as cur:
            for path in files:
                cur.execute(path.read_text(encoding="utf-8"))
        conn.commit()
