from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import jsonschema

HERE = Path(__file__).resolve().parents[1]

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate(record: dict) -> dict:
    registry_path = HERE / "registry" / "category_registry.json"
    schema_path = HERE / "schemas" / "unified_record.schema.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(record)

    expected = [row["id"] for row in registry["categories"]]
    actual = [row["category_id"] for row in record["applicability_matrix"]]
    if actual != expected:
        missing = sorted(set(expected) - set(actual))
        extra = sorted(set(actual) - set(expected))
        duplicates = sorted({value for value in actual if actual.count(value) > 1})
        raise ValueError(f"Applicability matrix must equal registry order; missing={missing[:5]} extra={extra[:5]} duplicates={duplicates[:5]}")

    if record["registry"]["sha256"] != sha(registry_path):
        raise ValueError("Registry hash mismatch")
    if record["registry"]["category_count"] != len(expected):
        raise ValueError("Registry category count mismatch")

    applicable = [row for row in record["applicability_matrix"] if row["state"] == "applicable"]
    complete = [row for row in applicable if row["record_refs"]]
    computed = {
        "registry_total": len(expected),
        "accounted_for": len(actual),
        "applicable_total": len(applicable),
        "substantive_complete": len(complete),
    }
    if record["coverage"] != computed:
        raise ValueError(f"Coverage must be runner-computed: expected {computed}, got {record['coverage']}")

    for row in record["applicability_matrix"]:
        if row["state"] in {"not_applicable", "unknown", "not_assessed"} and not row["reason"]:
            raise ValueError(f"Category {row['category_id']} needs a reason for state {row['state']}")
        if row["state"] != "applicable" and row["record_refs"]:
            raise ValueError(f"Non-applicable category {row['category_id']} cannot claim substantive records")

    forbidden = {"runner_receipts", "human_rulings", "canonical_status", "execution_receipts"}
    leaked = forbidden.intersection(record["model_draft"])
    if leaked:
        raise ValueError(f"Model draft contains runner/human authority fields: {sorted(leaked)}")

    source_hashes = {item["sha256"] for item in record["source_manifest"]}
    for receipt in record["runner_receipts"]:
        if receipt.get("source_sha256") not in source_hashes:
            raise ValueError("Receipt is not bound to a current source hash")
        if receipt.get("outcome") == "PASSED" and (receipt.get("exit_code") != 0 or not receipt.get("log_sha256")):
            raise ValueError("A passing receipt requires exit code zero and a full log hash")

    return {"status": "PASS", "categories": len(expected), "applicable": len(applicable), "substantive_complete": len(complete), "receipts": len(record["runner_receipts"])}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/validate_record.py RECORD.json")
    target = Path(sys.argv[1])
    print(json.dumps(validate(json.loads(target.read_text(encoding="utf-8"))), indent=2))

