"""Project source atoms into claim/evidence lane JSON and YAML pills without asserting proof."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FRAMEWORK = ROOT / "canon" / "claim-evidence" / "framework.v1.json"
JSON_DIR = ROOT / "canon" / "claim-evidence" / "claims"
YAML_DIR = ROOT / "canon" / "pills" / "claim-evidence"
INDEX = ROOT / "canon" / "claim-evidence" / "index.v1.json"


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def write_or_check(path: Path, body: str, check: bool) -> None:
    if check:
        if not path.is_file() or path.read_text(encoding="utf-8") != body:
            raise RuntimeError(f"Lane projection drift: {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(body, encoding="utf-8")
    temp.replace(path)


def source_atom(pill: dict) -> tuple[dict, dict]:
    metadata = pill.get("_metadata") or {}
    source_name = metadata.get("source_path")
    if not source_name:
        return {}, {"state": "ORIGINAL_SOURCE_PATH_MISSING"}
    path = ROOT / source_name
    if not path.is_file():
        return {}, {"state": "ORIGINAL_SOURCE_MISSING", "path": source_name, "expected_sha256": metadata.get("sha256")}
    actual = sha(path)
    if metadata.get("sha256") and actual != "sha256:" + metadata["sha256"]:
        raise RuntimeError(f"Original source changed since pill generation: {path}")
    try:
        atom = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid source JSON: {path}") from exc
    return atom, {"state": "SOURCE_HASH_MATCHES_PILL", "path": source_name, "sha256": actual}


def lane_from_path(path: str) -> str:
    root = path.split("/", 1)[0]
    return {"axioms": "axioms", "physics": "physics", "master-equation": "master_equation", "ten-laws": "ten_laws", "trinity": "trinity"}.get(root, "other")


def is_claim(pill: dict, path: Path) -> bool:
    face = pill.get("face") or {}
    if face.get("target_type") == "claim":
        return True
    if face.get("target_type") in ("definition", "evidence", "paper"):
        return False
    return "/01_canonical/" in rel(path) and bool(face.get("node_id"))


def make_record(path: Path, pill: dict, framework: dict) -> dict:
    face = pill.get("face") or {}
    veins = pill.get("veins") or {}
    atom, original = source_atom(pill)
    source_path = (pill.get("_metadata") or {}).get("source_path") or rel(path)
    node_id = face.get("node_id") or atom.get("nodeID")
    claim_id = face.get("claim_id") or atom.get("claimID")
    if not node_id:
        raise RuntimeError(f"Claim lacks a stable node ID: {path}")
    identifier = "tp:claim-evidence/" + hashlib.sha256(rel(path).encode("utf-8")).hexdigest()[:20]
    lane = lane_from_path(source_path)
    statement = atom.get("statementTechnical") or face.get("plain")
    story = atom.get("statementPlain")
    kill = atom.get("falsificationCondition") or veins.get("falsificationCondition")
    candidate_refs = [edge.get("target") for edge in (atom.get("edges") or veins.get("edges") or []) if isinstance(edge, dict) and str(edge.get("target") or "").startswith("tp:evidence:")]
    record = {
        "schema_version": "claim-evidence-record/1.0",
        "id": identifier,
        "node_id": node_id,
        "claim_id": claim_id,
        "source_role": "example" if "/06_EXAMPLES/" in rel(path) else "source_atom",
        "review_status": "REVIEW_REQUIRED",
        "claim_text": statement,
        "framework_lane": {"value": lane, "status": "PROPOSED_FROM_SOURCE_PATH"},
        "physics_claim_type": {"value": None, "status": "UNCLASSIFIED"},
        "defense_class": "UNCLASSIFIED",
        "evidence_needed": [],
        "evidence_present": [],
        "candidate_evidence_refs": sorted(set(candidate_refs)),
        "evidence_gap": "BURDEN_AND_SUPPORT_NOT_YET_REVIEWED",
        "kill_condition": {"text": kill, "status": "SOURCE_STATED_UNREVIEWED" if kill else "MISSING"},
        "story_rendering": {"text": story, "status": "SOURCE_PLAIN_STATEMENT_NOT_PROOF" if story else "MISSING"},
        "beacon": {"node_id": node_id, "claim_id": claim_id, "source_pill": rel(path), "source_pill_sha256": sha(path), "original_atom": original},
        "log_receipts": [{"kind": "source_pill_hash", "path": rel(path), "sha256": sha(path)}] + ([{"kind": "original_atom_hash", "path": original["path"], "sha256": original["sha256"]}] if original.get("sha256") else []),
        "paper_ids": [],
        "source_claim_class": atom.get("claimClass") or veins.get("claimClass"),
        "source_verification_status": atom.get("verificationStatus") or veins.get("verificationStatus"),
        "framework_ref": rel(FRAMEWORK),
        "framework_sha256": sha(FRAMEWORK),
    }
    if record["framework_lane"]["value"] not in framework["framework_lanes"] or record["defense_class"] not in framework["defense_classes"]:
        raise RuntimeError(f"Invalid lane record: {path}")
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    framework = json.loads(FRAMEWORK.read_text(encoding="utf-8"))
    entries = []
    for path in sorted((ROOT / "mothership" / "pills").rglob("*.pill.yaml")):
        pill = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not is_claim(pill, path):
            continue
        record = make_record(path, pill, framework)
        filename = record["id"].rsplit("/", 1)[-1]
        json_path = JSON_DIR / (filename + ".json")
        yaml_path = YAML_DIR / (filename + ".pill.yaml")
        write_or_check(json_path, json.dumps(record, ensure_ascii=False, indent=2) + "\n", args.check)
        write_or_check(yaml_path, yaml.safe_dump(record, allow_unicode=True, sort_keys=False, width=1000), args.check)
        entries.append({"id": record["id"], "node_id": record["node_id"], "claim_id": record["claim_id"], "json": rel(json_path), "yaml_pill": rel(yaml_path), "framework_lane": record["framework_lane"]})
    index = {"schema_version": "claim-evidence-index/1.0", "framework": rel(FRAMEWORK), "framework_sha256": sha(FRAMEWORK), "count": len(entries), "records": entries}
    write_or_check(INDEX, json.dumps(index, ensure_ascii=False, indent=2) + "\n", args.check)
    print(f"{'PASS' if args.check else 'Built'}: {len(entries)} claim evidence records and YAML pills")


if __name__ == "__main__":
    main()
