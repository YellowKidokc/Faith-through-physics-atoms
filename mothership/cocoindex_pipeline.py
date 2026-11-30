"""CocoIndex pipeline: articles -> pills -> canon evaluation -> RethinkDB feed.

This is a prototype integration showing how CocoIndex can classify incoming
Markdown articles into Faith Through Physics pills, ask the mothership API for a
second opinion, and emit a feed that a RethinkDB sync worker can consume.

Run:
    cd mothership
    cocoindex update cocoindex_pipeline.py

Live mode:
    cocoindex update cocoindex_pipeline.py -L
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import uuid
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import cocoindex as coco
from cocoindex.connectors import localfs
from cocoindex.resources.file import FileLike, PatternFilePathMatcher


@coco.lifespan
async def coco_lifespan(builder: coco.EnvironmentBuilder) -> AsyncIterator[None]:
    """Configure CocoIndex state database location."""
    builder.settings.db_path = pathlib.Path("./cocoindex.db")
    yield


@dataclass
class ExtractedArticle:
    """Simple structured extraction from a Markdown article."""

    source_path: str
    title: str
    term: str
    plain: str
    claim: str
    status: str


@dataclass
class ClassifiedPill:
    """A pill plus its canon-engine second opinion."""

    pill: dict[str, Any]
    canon_receipt: dict[str, Any]
    source_path: str


@coco.fn(memo=True)
async def extract_article(file: FileLike) -> ExtractedArticle:
    """Extract a structured article from Markdown text."""
    text = await file.read_text()
    lines = text.splitlines()

    title = "Untitled"
    claim = ""
    status = "proposed"

    for i, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.lower().startswith("## claim"):
            # Take the next non-empty line as the claim.
            for candidate in lines[i + 1 :]:
                stripped = candidate.strip()
                if stripped and not stripped.startswith("##"):
                    claim = stripped
                    break
        elif line.lower().startswith("## status"):
            for candidate in lines[i + 1 :]:
                stripped = candidate.strip()
                if stripped and not stripped.startswith("##"):
                    status = stripped.lower()
                    break

    term = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:64]
    plain = " ".join(
        line.strip() for line in lines if line.strip() and not line.startswith("#")
    )[:500]

    return ExtractedArticle(
        source_path=str(file.file_path.path.as_posix()),
        title=title,
        term=term,
        plain=plain,
        claim=claim or title,
        status=status,
    )


@coco.fn(memo=True)
async def extract_pills_from_html_file(file: FileLike) -> list[ClassifiedPill]:
    """Recover pills already embedded in rendered HTML and re-run canon review."""
    from mothership.api import MothershipAPI
    from tools.extract_pills import extract_pills_from_html

    text = await file.read_text()
    pills = extract_pills_from_html(text)
    api = MothershipAPI()
    results: list[ClassifiedPill] = []
    for pill in pills:
        receipt = api.canon_evaluate(pill)
        results.append(
            ClassifiedPill(
                pill=pill,
                canon_receipt=receipt,
                source_path=str(file.file_path.path.as_posix()),
            )
        )
    return results


@coco.fn(memo=True)
async def classify_to_pill(article: ExtractedArticle) -> ClassifiedPill:
    """Turn an extracted article into a pill and run it past the canon engine."""
    pill_uuid = str(
        uuid.uuid5(uuid.NAMESPACE_URL, f"cocoindex:{article.source_path}")
    )
    now = datetime.now(timezone.utc).isoformat()

    pill: dict[str, Any] = {
        "face": {
            "uuid": pill_uuid,
            "node_id": f"tp:cocoindex/{article.term}",
            "claim_id": f"tp:COCOINDEX/{article.term.upper()}",
            "name": article.title,
            "term": article.term,
            "plain": article.plain,
            "status": article.status,
            "target_type": "claim",
        },
        "veins": {
            "@context": [
                "https://schema.org",
                "https://faiththruphysics.com/vocab/context.jsonld",
            ],
            "author": [{"@type": "Person", "name": "CocoIndex Pipeline"}],
            "aiContributionDeclared": True,
            "dateCreated": now[:10],
            "dateModified": now[:10],
            "version": "1.0.0",
            "claimClass": "analogy",
            "stage": "02_claim_atoms",
            "audienceLevel": "college",
            "evidenceType": "conceptual_mapping",
            "tags": ["cocoindex", "pipeline", article.status],
            "keywords": [article.term],
            "verificationStatus": "informal",
            "kernelChecked": False,
            "challengeStatus": "unchallenged",
            "edges": [],
        },
        "_metadata": {
            "source_path": article.source_path,
            "generated_at": now,
            "sha256": hashlib.sha256(
                json.dumps(article.claim, sort_keys=True).encode("utf-8")
            ).hexdigest(),
        },
    }

    # Second opinion: run the mothership canon engine on the generated pill.
    from mothership.api import MothershipAPI

    api = MothershipAPI()
    canon_receipt = api.canon_evaluate(pill)

    return ClassifiedPill(pill=pill, canon_receipt=canon_receipt, source_path=article.source_path)


@coco.fn
async def emit_targets(
    classified: ClassifiedPill,
    pills_dir: pathlib.Path,
    feed_dir: pathlib.Path,
) -> None:
    """Write the pill YAML and a RethinkDB feed document."""
    import yaml

    pills_dir.mkdir(parents=True, exist_ok=True)
    feed_dir.mkdir(parents=True, exist_ok=True)

    face = classified.pill.get("face", {})
    term = face.get("term") or face.get("name", "unknown")
    filename = f"{term}.pill.yaml"
    pill_path = pills_dir / filename
    feed_path = feed_dir / f"{term}.json"

    localfs.declare_file(
        pill_path,
        yaml.safe_dump(classified.pill, sort_keys=False, allow_unicode=True),
        create_parent_dirs=True,
    )

    feed_doc = {
        "id": face.get("uuid", ""),
        "term": face.get("term", ""),
        "claim_id": face.get("claim_id", ""),
        "status": face.get("status", ""),
        "canon_result": classified.canon_receipt["overall"],
        "rule_version": classified.canon_receipt["rule_version"],
        "source_path": classified.source_path,
        "indexed_at": datetime.now(timezone.utc).isoformat(),
    }
    localfs.declare_file(
        feed_path,
        json.dumps(feed_doc, indent=2, ensure_ascii=False) + "\n",
        create_parent_dirs=True,
    )


@coco.fn
async def app_main(
    inbox_dir: pathlib.Path,
    pills_dir: pathlib.Path,
    feed_dir: pathlib.Path,
) -> None:
    """CocoIndex app: watch inbox Markdown/HTML, classify/extract pills, emit feed."""
    md_files = localfs.walk_dir(
        inbox_dir,
        recursive=True,
        path_matcher=PatternFilePathMatcher(included_patterns=["**/*.md"]),
    )
    html_files = localfs.walk_dir(
        inbox_dir,
        recursive=True,
        path_matcher=PatternFilePathMatcher(included_patterns=["**/*.html"]),
    )

    async def process_markdown(file: FileLike, p_dir: pathlib.Path, f_dir: pathlib.Path) -> None:
        article = await extract_article(file)
        classified = await classify_to_pill(article)
        await emit_targets(classified, p_dir, f_dir)

    async def process_html(file: FileLike, p_dir: pathlib.Path, f_dir: pathlib.Path) -> None:
        classifieds = await extract_pills_from_html_file(file)
        for classified in classifieds:
            await emit_targets(classified, p_dir, f_dir)

    await coco.mount_each(process_markdown, md_files.items(), pills_dir, feed_dir)
    await coco.mount_each(process_html, html_files.items(), pills_dir, feed_dir)


app = coco.App(
    coco.AppConfig(name="MothershipCocoIndex"),
    app_main,
    inbox_dir=pathlib.Path("cocoindex_inbox"),
    pills_dir=pathlib.Path("pills/cocoindex"),
    feed_dir=pathlib.Path("cocoindex_feed"),
)
