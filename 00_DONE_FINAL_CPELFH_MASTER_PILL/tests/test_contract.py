from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_record import validate

HERE = Path(__file__).resolve().parents[1]

def main():
    checks = []
    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append(name)

    subprocess.run([sys.executable, str(HERE / "scripts" / "build_package.py")], check=True)
    registry = json.loads((HERE / "registry" / "category_registry.json").read_text(encoding="utf-8"))
    schema = json.loads((HERE / "schemas" / "unified_record.schema.json").read_text(encoding="utf-8"))
    template = json.loads((HERE / "templates" / "unified_record.template.json").read_text(encoding="utf-8"))
    yaml_template = yaml.safe_load((HERE / "templates" / "unified_record.template.yaml").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.Draft202012Validator(schema).validate(template)
    ids = [c["id"] for c in registry["categories"]]
    matrix_ids = [r["category_id"] for r in template["applicability_matrix"]]
    check("registry IDs unique", len(ids) == len(set(ids)))
    check("every category accounted for", ids == matrix_ids)
    check("249 CHAPEL fields imported", registry["counts"]["imported_chapel_fields"] == 249)
    check("13 CHAPEL stations imported", registry["counts"]["chapel_stations"] == 13)
    check("no fabricated receipts", template["runner_receipts"] == [])
    check("no fabricated human rulings", template["human_rulings"] == [])
    check("JSON and YAML templates agree", template == yaml_template)
    check("category sheet exists", (HERE / "registry" / "category_registry.csv").exists())
    pill = json.loads((HERE / "pill" / "CPELFH_MASTER_PILL.json").read_text(encoding="utf-8"))
    check("single master pill covers registry", pill["contract"]["category_count"] == len(ids))
    check("master pill JSON, Markdown and HTML exist", all((HERE / "pill" / f"CPELFH_MASTER_PILL.{ext}").exists() for ext in ("json", "md", "html")))
    check("master pill preserves authority boundary", pill["canon_state"] == "PACKAGE_FINALITY_IS_NOT_A_CLAIM_TRUTH_OR_CANON_RULING")
    check("vendored CHAPEL registry present", (HERE / "vendor" / "chapel" / "FIELD_REGISTRY.json").exists())
    check("vendored upstream prompt present", (HERE / "vendor" / "chapel" / "UPSTREAM_ONE_COMBINED_REVIEW_CALL.md").exists())
    check("vendored demo sources present", len(list((HERE / "vendor" / "demo_sources").glob("*.md"))) == 3)
    builder_text = (HERE / "scripts" / "build_package.py").read_text(encoding="utf-8")
    check("builder uses vendored registry", 'HERE / "vendor" / "chapel" / "FIELD_REGISTRY.json"' in builder_text)
    client_text = (HERE / "scripts" / "run_one_call.py").read_text(encoding="utf-8")
    check("live client validates response", "validation = validate(candidate)" in client_text and "VALIDATED_CANDIDATE_NOT_CANON" in client_text)
    generated_portable = [
        HERE / "registry" / "category_registry.json",
        HERE / "templates" / "unified_record.template.json",
        HERE / "PACKAGE_MANIFEST.json",
        *sorted((HERE / "examples").glob("article_*.record.json")),
        *sorted((HERE / "examples").glob("article_*.md")),
    ]
    check("generated records contain no package absolute path", all(str(HERE) not in p.read_text(encoding="utf-8") for p in generated_portable))
    check("semantic validator accepts template", validate(template)["status"] == "PASS")
    broken = json.loads(json.dumps(template))
    broken["applicability_matrix"][1]["category_id"] = broken["applicability_matrix"][0]["category_id"]
    try:
        validate(broken)
    except ValueError:
        checks.append("duplicate category rejected")
    else:
        raise AssertionError("duplicate category rejected")
    broken = json.loads(json.dumps(template))
    broken["coverage"]["substantive_complete"] = 1
    try:
        validate(broken)
    except ValueError:
        checks.append("false completeness rejected")
    else:
        raise AssertionError("false completeness rejected")
    for i in range(1, 4):
        record = json.loads((HERE / "examples" / f"article_{i:02d}.record.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(record)
        check(f"example {i} source-bound", len(record["source_manifest"]) == 1 and len(record["source_manifest"][0]["sha256"]) == 64)
        check(f"example {i} markdown projection", (HERE / "examples" / f"article_{i:02d}.md").exists())
        check(f"example {i} HTML projection", (HERE / "examples" / f"article_{i:02d}.html").exists())
    print(json.dumps({"status": "PASS", "checks": len(checks), "categories": len(ids), "provider_calls": 0, "formal_runs": 0}, indent=2))

if __name__ == "__main__":
    main()

