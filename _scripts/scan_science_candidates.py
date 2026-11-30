"""Find named science concepts in source atoms; emit review candidates as JSON."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "canon" / "science" / "registry.v1.json"
OUTPUT = ROOT / "canon" / "science" / "candidates.v1.json"
SOURCE_DIRS = ("axioms", "physics", "master-equation", "information-theory", "ten-laws", "theology", "unification", "_definitions", "claim-atom-standard-1.0", "_protocol", "demo-v12", "_information_object_standard", "_fixtures", "_vocab")


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def scan() -> dict:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    sightings = []
    hypothesis_candidates = []
    scanned_sources = 0
    scanned_atoms = 0
    for dirname in SOURCE_DIRS:
        for path in sorted((ROOT / dirname).rglob("*")):
            if not path.is_file() or path.suffix.lower() not in (".jsonld", ".md") or path.name == "README.md":
                continue
            scanned_sources += 1
            content = path.read_text(encoding="utf-8", errors="replace")
            atom_id = None
            if path.suffix.lower() == ".jsonld":
                scanned_atoms += 1
                try:
                    atom = json.loads(content)
                    atom_id = atom.get("nodeID") or atom.get("@id")
                    labels = []
                    for field, value in (("claimClass", atom.get("claimClass")), ("axiomRegistry.newType", (atom.get("axiomRegistry") or {}).get("newType")), ("axiomRegistry.logicalForce", (atom.get("axiomRegistry") or {}).get("logicalForce"))):
                        if isinstance(value, str) and any(token in value.casefold() for token in ("hypothesis", "prediction")):
                            labels.append({"field": field, "value": value})
                    if labels:
                        hypothesis_candidates.append({"atom_id": atom_id, "name": atom.get("name"), "source_path": path.relative_to(ROOT).as_posix(), "source_sha256": sha(path), "source_labels": labels, "review_status": "SOURCE_LABEL_ONLY_NOT_CONFIRMED"})
                except json.JSONDecodeError:
                    pass
            for concept in registry["concepts"]:
                found = []
                for pattern in concept["patterns"]:
                    for match in re.finditer(r"(?<![\w])" + re.escape(pattern) + r"(?![\w])", content, re.IGNORECASE):
                        line = content.count("\n", 0, match.start()) + 1
                        line_text = content.splitlines()[line - 1]
                        context_warning = "modified_model_context" if concept["id"] == "tp:science/schrodinger-equation" and "modified" in line_text.casefold() else None
                        found.append({"term": match.group(), "line": line, "offset": match.start(), "excerpt": content[max(0, match.start()-80):min(len(content), match.end()+80)].replace("\n", " "), "context_warning": context_warning})
                if found:
                    found.sort(key=lambda m: m["offset"])
                    sightings.append({"concept_id": concept["id"], "source_path": path.relative_to(ROOT).as_posix(), "source_sha256": sha(path), "atom_id": atom_id, "mentions": found, "relationship": "mentions", "review_status": "UNREVIEWED_MATCH"})
    return {"schema_version": "science-candidate-scan/1.0", "registry_path": REGISTRY.relative_to(ROOT).as_posix(), "registry_sha256": sha(REGISTRY), "scanned_sources": scanned_sources, "scanned_jsonld_atoms": scanned_atoms, "rule": "Mentions and source labels are retrieval leads only. They do not establish agreement, scientific standing, evidential support, or a valid bridge.", "sightings": sightings, "hypothesis_candidates": hypothesis_candidates}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = scan()
    if args.check:
        if json.loads(OUTPUT.read_text(encoding="utf-8")) != result:
            raise SystemExit("Science scan drift: rerun without --check")
    else:
        temporary = OUTPUT.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(OUTPUT)
    print(f"{'PASS' if args.check else 'Built'}: {result['scanned_jsonld_atoms']} JSON-LD atoms, {len(result['sightings'])} source/concept sightings, {len(result['hypothesis_candidates'])} source-labelled hypothesis candidates")


if __name__ == "__main__":
    main()
