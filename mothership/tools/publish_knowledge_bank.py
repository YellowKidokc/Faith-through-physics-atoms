"""Package the reviewed-data graph through mothership for a site to consume.

This publishes a read-only candidate feed. It does not add records to the
approved/canonized axiom feed or change human decisions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "canon"
MOTHERSHIP_OUTPUT = ROOT / "mothership" / "knowledge" / "knowledge-bank.v1.json"
SITE_OUTPUTS = {
    "axiom-navigator": Path("D:/React/G_APPS/axiom-navigator/client/public/data/mothership-knowledge-bank.json"),
    "from-kimi-new-app": Path("D:/React/G_APPS/from-kimi-new-app/public/data/mothership-knowledge-bank.json"),
}
SOURCES = {
    "knowledge_bank": CANON / "knowledge-bank" / "knowledge-bank.v1.json",
    "claim_evidence_index": CANON / "claim-evidence" / "index.v1.json",
    "claim_evidence_framework": CANON / "claim-evidence" / "framework.v1.json",
    "science_registry": CANON / "science" / "registry.v1.json",
    "science_candidates": CANON / "science" / "candidates.v1.json",
}


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def package() -> dict:
    manifest = {name: {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path)} for name, path in SOURCES.items()}
    index = read(SOURCES["claim_evidence_index"])
    claim_records = []
    for entry in index["records"]:
        path = ROOT / entry["json"]
        record = read(path)
        if record["id"] != entry["id"]:
            raise RuntimeError(f"Claim identity mismatch: {path}")
        source = ROOT / record["beacon"]["source_pill"]
        if sha(source) != record["beacon"]["source_pill_sha256"]:
            raise RuntimeError(f"Claim source changed: {source}")
        claim_records.append(record)
    bank = read(SOURCES["knowledge_bank"])
    node_ids = {node["id"] for node in bank["nodes"]}
    if any(edge["from"] not in node_ids or edge["to"] not in node_ids for edge in bank["edges"]):
        raise RuntimeError("Knowledge bank contains an edge without both endpoints")
    return {
        "schema_version": "mothership-knowledge-feed/1.0",
        "status": "REVIEW_DATA_ONLY_NOT_CANON_ADMISSION",
        "rule": "Lexical/facet links are discovery aids. Only source-checked and reviewed edges support a paper; this feed does not create an approved axiom.",
        "source_manifest": manifest,
        "knowledge_bank": bank,
        "claim_evidence_framework": read(SOURCES["claim_evidence_framework"]),
        "claim_evidence_records": claim_records,
        "science_registry": read(SOURCES["science_registry"]),
        "science_candidates": read(SOURCES["science_candidates"]),
    }


def write_or_check(path: Path, content: bytes, check: bool) -> None:
    if check:
        if not path.is_file() or path.read_bytes() != content:
            raise RuntimeError(f"Mothership feed drift: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_bytes(content)
    temp.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", choices=SITE_OUTPUTS, default="axiom-navigator")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    feed = package()
    payload = (json.dumps(feed, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    write_or_check(MOTHERSHIP_OUTPUT, payload, args.check)
    write_or_check(SITE_OUTPUTS[args.site], payload, args.check)
    print(f"{'PASS' if args.check else 'Published'}: {len(feed['knowledge_bank']['nodes'])} nodes, {len(feed['claim_evidence_records'])} claim records; mothership and {args.site} bytes match")


if __name__ == "__main__":
    main()
