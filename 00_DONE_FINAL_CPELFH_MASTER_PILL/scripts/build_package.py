from __future__ import annotations

import hashlib
import html
import json
import csv
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
ATOMS = Path(r"D:\GitHub\Faith-through-physics-atoms")
CHAPEL = ATOMS / "FINAL_VERIFICATION_CONTRACTS" / "02_CHAPEL_ONE_RECORD"
FIELD_REGISTRY = HERE / "vendor" / "chapel" / "FIELD_REGISTRY.json"
UPSTREAM_PROMPT = HERE / "vendor" / "chapel" / "UPSTREAM_ONE_COMBINED_REVIEW_CALL.md"

SOURCES = [
    HERE / "vendor" / "demo_sources" / "W7.6-how-claims-live-and-die.canonical.md",
    HERE / "vendor" / "demo_sources" / "CLAIM_BOUNDARIES.md",
    HERE / "vendor" / "demo_sources" / "lean4-lane4-plan.md",
]

CORE = {
    "claim": [
        "assertion.descriptive", "assertion.causal", "assertion.correlational", "assertion.predictive",
        "assertion.normative", "assertion.definitional", "assertion.mathematical", "assertion.logical",
        "assertion.metaphysical", "assertion.theological", "assertion.historical", "assertion.methodological",
        "assertion.identity", "assertion.existence", "assertion.universality", "assertion.uniqueness",
        "assertion.necessity", "assertion.sufficiency", "assertion.impossibility", "assertion.completeness",
        "assertion.equivalence", "assertion.bridge", "assertion.isomorphism", "assertion.analogy",
        "assertion.interpretation", "assertion.model", "assertion.measurement", "assertion.publication"
    ],
    "proof": [
        "proof.deductive", "proof.constructive", "proof.contradiction", "proof.induction", "proof.exhaustion",
        "proof.equivalence", "proof.uniqueness", "proof.impossibility", "proof.bound", "proof.convergence",
        "proof.invariance", "proof.symmetry", "proof.conservation", "proof.probabilistic", "proof.statistical",
        "proof.causal", "proof.abductive", "proof.transcendental", "proof.computational", "proof.formal_kernel",
        "proof.argumentative", "proof.source_synthesis", "proof.none"
    ],
    "evidence": [
        "evidence.primary_document", "evidence.peer_reviewed", "evidence.dataset", "evidence.measurement",
        "evidence.experiment", "evidence.observation", "evidence.simulation", "evidence.testimony",
        "evidence.historical", "evidence.scripture", "evidence.formal_receipt", "evidence.computational_receipt",
        "evidence.replication", "evidence.meta_analysis", "evidence.review", "evidence.prior_art",
        "evidence.negative", "evidence.contrary", "evidence.null", "evidence.missing", "evidence.dependent_source",
        "evidence.independent_source", "evidence.retracted", "evidence.unverified_citation"
    ],
    "hypothesis": [
        "hypothesis.empirical", "hypothesis.formal", "hypothesis.model", "hypothesis.causal",
        "hypothesis.statistical", "hypothesis.comparative", "hypothesis.mechanistic", "hypothesis.boundary",
        "hypothesis.bridge", "hypothesis.interpretive", "hypothesis.root_conditioned", "hypothesis.exploratory",
        "hypothesis.confirmatory", "hypothesis.preregistered", "hypothesis.retrospective"
    ],
    "falsification": [
        "falsification.counterexample", "falsification.countermodel", "falsification.failed_prediction",
        "falsification.contrary_measurement", "falsification.nonreplication", "falsification.inconsistency",
        "falsification.unsatisfiable_premises", "falsification.vacuity", "falsification.definitional_triviality",
        "falsification.false_positive", "falsification.ablation", "falsification.role_permutation",
        "falsification.stronger_rival", "falsification.scope_failure", "falsification.source_failure",
        "falsification.bridge_failure", "falsification.alignment_failure", "falsification.none_by_type"
    ],
    "lean4": [
        "lean4.theorem", "lean4.definition", "lean4.model", "lean4.nonvacuity", "lean4.countermodel",
        "lean4.negative_control", "lean4.ablation", "lean4.axiom_audit", "lean4.sorry_audit",
        "lean4.source_alignment", "lean4.replay", "lean4.not_applicable"
    ],
    "z3": [
        "z3.satisfiability", "z3.unsatisfiability", "z3.countermodel", "z3.independence",
        "z3.minimal_assumptions", "z3.necessity", "z3.sufficiency", "z3.consistency",
        "z3.control_sat", "z3.control_unsat", "z3.unknown_boundary", "z3.not_applicable"
    ],
    "cross_cutting": [
        "domain.physics", "domain.mathematics", "domain.logic", "domain.information", "domain.consciousness",
        "domain.morality", "domain.theology", "domain.philosophy", "domain.history", "domain.scripture",
        "domain.computer_science", "domain.biology", "domain.psychology", "domain.social_science",
        "inference.deductive", "inference.inductive", "inference.abductive", "inference.analogical",
        "inference.statistical", "inference.causal", "inference.interpretive", "inference.theological",
        "bridge.identity", "bridge.isomorphism", "bridge.partial_isomorphism", "bridge.analogy",
        "bridge.metaphor", "bridge.identification", "status.unknown", "status.open", "status.conditional",
        "status.supported", "status.contested", "status.refuted", "status.formally_derived",
        "status.empirically_supported", "status.not_assessed"
    ]
}

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def category_registry():
    categories = []
    for family, ids in CORE.items():
        for cid in ids:
            categories.append({"id": cid, "family": family, "source": "unified-contract/1.0"})
    stations = json.loads(FIELD_REGISTRY.read_text(encoding="utf-8-sig"))
    for station in stations:
        for field, shape in station["payload_fields"].items():
            categories.append({
                "id": f"chapel.{station['station_code'].lower()}.{field}",
                "family": f"chapel:{station['station_code']}",
                "source": "vendor/chapel/FIELD_REGISTRY.json",
                "value_shape": shape,
                "question": station["question"],
                "boundary": station["boundary"],
            })
    ids = [c["id"] for c in categories]
    assert len(ids) == len(set(ids))
    return {
        "registry_schema": "cpe-lfh-category-registry/1.0",
        "standing": "PROPOSAL_FOR_REVIEW",
        "categories": categories,
        "counts": {
            "total": len(categories),
            "core": sum(len(v) for v in CORE.values()),
            "imported_chapel_fields": len(categories) - sum(len(v) for v in CORE.values()),
            "chapel_stations": len(stations),
        },
    }

def template(registry):
    matrix = [{"category_id": c["id"], "state": "not_assessed", "reason": "No paper-specific assessment yet.", "record_refs": []} for c in registry["categories"]]
    stations = ["CLS", "EVD", "PRF", "HYP", "FAL", "A-L4", "A-Z3", "A-PY", "DEF", "ORB", "LNK", "ISO", "RIV", "VER"]
    return {
        "schema_version": "cpe-lfh-unified/1.0",
        "authority_state": "PROPOSAL",
        "identity": {"record_id": None, "paper_id": None, "paper_version": None, "title": None},
        "source_manifest": [],
        "registry": {"schema": registry["registry_schema"], "sha256": None, "category_count": len(matrix)},
        "coverage": {"registry_total": len(matrix), "accounted_for": len(matrix), "applicable_total": 0, "substantive_complete": 0},
        "applicability_matrix": matrix,
        "model_draft": {
            "claims": [], "proofs": [], "evidence": [], "hypotheses": [], "falsification": [],
            "formal_jobs": {"lean4": [], "z3": [], "python": []},
            "supporting_stations": {s: {"state": "not_assessed", "records": [], "missing_information": ["No paper-specific assessment yet."]} for s in stations},
            "beacon": {"have": [], "need": [], "break_if": [], "category_ids": [], "dependency_ids": [], "bridge_candidates": []},
            "bounded_review": {"supported": [], "conditional": [], "overstated": [], "failed": [], "unknown": []},
        },
        "runner_receipts": [],
        "human_rulings": [],
    }

def schema(registry):
    category_ids = [c["id"] for c in registry["categories"]]
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "cpe-lfh-unified/1.0",
        "type": "object",
        "required": ["schema_version", "authority_state", "identity", "source_manifest", "registry", "coverage", "applicability_matrix", "model_draft", "runner_receipts", "human_rulings"],
        "properties": {
            "schema_version": {"const": "cpe-lfh-unified/1.0"},
            "authority_state": {"enum": ["PROPOSAL", "REVIEWED", "ADMITTED", "REJECTED", "SUPERSEDED"]},
            "identity": {"type": "object", "required": ["record_id", "paper_id", "paper_version", "title"]},
            "source_manifest": {"type": "array", "items": {"type": "object", "required": ["path", "sha256", "bytes"]}},
            "registry": {"type": "object", "required": ["schema", "sha256", "category_count"]},
            "coverage": {"type": "object", "required": ["registry_total", "accounted_for", "applicable_total", "substantive_complete"]},
            "applicability_matrix": {
                "type": "array",
                "minItems": len(category_ids),
                "maxItems": len(category_ids),
                "items": {
                    "type": "object",
                    "required": ["category_id", "state", "reason", "record_refs"],
                    "properties": {
                        "category_id": {"enum": category_ids},
                        "state": {"enum": ["applicable", "not_applicable", "unknown", "not_assessed"]},
                        "reason": {"type": ["string", "null"]},
                        "record_refs": {"type": "array", "items": {"type": "string"}},
                    },
                    "additionalProperties": False,
                },
            },
            "model_draft": {"type": "object", "required": ["claims", "proofs", "evidence", "hypotheses", "falsification", "formal_jobs", "supporting_stations", "beacon", "bounded_review"]},
            "runner_receipts": {"type": "array"},
            "human_rulings": {"type": "array"},
        },
        "additionalProperties": False,
    }

def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def write_registry_csv(path: Path, registry):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["id", "family", "source", "value_shape", "question", "boundary"])
        writer.writeheader()
        for row in registry["categories"]:
            writer.writerow({key: row.get(key, "") for key in writer.fieldnames})

def render_examples(base_template, registry_hash):
    out = HERE / "examples"
    out.mkdir(parents=True, exist_ok=True)
    for index, source in enumerate(SOURCES, 1):
        text = source.read_text(encoding="utf-8-sig", errors="replace")
        record = json.loads(json.dumps(base_template))
        record["identity"] = {"record_id": f"DEMO-{index:02d}", "paper_id": source.stem, "paper_version": "source-bound-demo", "title": source.stem.replace("_", " ")}
        snapshot_path = str(source.relative_to(HERE)).replace("\\", "/")
        record["source_manifest"] = [{"path": snapshot_path, "sha256": sha(source), "bytes": source.stat().st_size}]
        record["registry"]["sha256"] = registry_hash
        record["model_draft"]["bounded_review"]["unknown"] = ["Demonstration projection only; no model assessment or formal execution performed."]
        record_path = out / f"article_{index:02d}.record.json"
        write_json(record_path, record)
        payload = json.dumps(record, indent=2, ensure_ascii=False)
        excerpt = text[:1200]
        md = f"# {record['identity']['title']} — C-P-E-L-F-H demonstration\n\nSnapshot: `{snapshot_path}`\n\nOriginal path and hash: `vendor/demo_sources/SOURCE_PROVENANCE.json`\n\nSource SHA-256: `{sha(source)}`\n\n> Demonstration only. The full taxonomy is present but not assessed. No API or formal tool ran.\n\n## Source excerpt\n\n{excerpt}\n\n## Embedded record\n\n```cpe-lfh-record\n{payload}\n```\n"
        (out / f"article_{index:02d}.md").write_text(md, encoding="utf-8")
        page = "<!doctype html><meta charset='utf-8'><title>" + html.escape(record['identity']['title']) + "</title><main><h1>" + html.escape(record['identity']['title']) + "</h1><p><strong>Demonstration only.</strong> No API or formal tool ran.</p><p>Source SHA-256: <code>" + sha(source) + "</code></p><h2>Source excerpt</h2><pre>" + html.escape(excerpt) + "</pre><details><summary>Embedded C-P-E-L-F-H record</summary><pre>" + html.escape(payload) + "</pre></details></main><script type='application/json' class='cpe-lfh-record' data-schema='cpe-lfh-unified/1.0'>" + payload.replace("</", "<\\/") + "</script>"
        (out / f"article_{index:02d}.html").write_text(page, encoding="utf-8")

def build_master_pill(registry, registry_hash):
    pill = {
        "pill_schema": "cpe-lfh-master-pill/1.0",
        "pill_id": "CPELFH-MASTER-PILL-001",
        "title": "Claims, Proof, Evidence, Lean 4, Z3, Hypothesis and Falsification",
        "package_state": "DONE_FINAL",
        "canon_state": "PACKAGE_FINALITY_IS_NOT_A_CLAIM_TRUTH_OR_CANON_RULING",
        "purpose": "One embeddable doorway to the complete C-P-E-L-F-H contract and its machine-readable implementation.",
        "contract": {
            "record_schema": "schemas/unified_record.schema.json",
            "category_registry": "registry/category_registry.json",
            "category_sheet": "registry/category_registry.csv",
            "category_registry_sha256": registry_hash,
            "category_count": registry["counts"]["total"],
            "core_category_count": registry["counts"]["core"],
            "imported_chapel_field_count": registry["counts"]["imported_chapel_fields"],
            "station_count": registry["counts"]["chapel_stations"],
        },
        "api": {
            "combined_prompt": "prompts/ONE_COMBINED_DRAFT_CALL.md",
            "request_client": "scripts/run_one_call.py",
            "model_scope": "draft_only",
            "execution_receipts_separate": True,
            "human_rulings_separate": True,
        },
        "templates": {
            "json": "templates/unified_record.template.json",
            "yaml": "templates/unified_record.template.yaml",
        },
        "verification": {
            "validator": "scripts/validate_record.py",
            "offline_tests": "tests/test_contract.py",
            "manifest": "PACKAGE_MANIFEST.json",
            "provider_calls_in_build": 0,
            "formal_runs_in_build": 0,
        },
        "embedding": {
            "markdown": "Embed this pill as a fenced cpe-lfh-master-pill JSON block or link it by ID and SHA-256.",
            "html": "Embed this exact JSON in script[type=application/json].cpe-lfh-master-pill.",
            "examples": [f"examples/article_{i:02d}.record.json" for i in range(1, 4)],
        },
        "beacon_protocol": {
            "fields": ["have", "need", "break_if", "category_ids", "dependency_ids", "bridge_candidates"],
            "automatic_matches_are_proposals_only": True,
            "falsification_propagation_requires_accepted_identity_or_isomorphism": True,
        },
        "authority_boundaries": [
            "A model may draft but may not invent execution.",
            "Lean and Z3 receipts establish only recorded conditional results.",
            "Evidence existence, fidelity, bearing and truth remain distinct.",
            "Package finality does not declare any contained claim true or canonical.",
        ],
    }
    pill_dir = HERE / "pill"
    write_json(pill_dir / "CPELFH_MASTER_PILL.json", pill)
    payload = json.dumps(pill, indent=2, ensure_ascii=False)
    markdown = "# C-P-E-L-F-H master pill\n\nThis is the single embeddable doorway to the complete contract. Package state: **DONE FINAL**. That finality applies to the package, not automatically to the truth or canon status of analyzed claims.\n\n```cpe-lfh-master-pill\n" + payload + "\n```\n"
    (pill_dir / "CPELFH_MASTER_PILL.md").write_text(markdown, encoding="utf-8")
    page = "<!doctype html><meta charset='utf-8'><title>C-P-E-L-F-H master pill</title><main><h1>C-P-E-L-F-H master pill</h1><p><strong>DONE FINAL package.</strong> Claim truth and canon remain separately governed.</p><details open><summary>Complete pill</summary><pre>" + html.escape(payload) + "</pre></details></main><script type='application/json' class='cpe-lfh-master-pill' data-schema='cpe-lfh-master-pill/1.0'>" + payload.replace("</", "<\\/") + "</script>"
    (pill_dir / "CPELFH_MASTER_PILL.html").write_text(page, encoding="utf-8")
    return pill

def main():
    registry = category_registry()
    write_json(HERE / "registry" / "category_registry.json", registry)
    write_registry_csv(HERE / "registry" / "category_registry.csv", registry)
    registry_hash = sha(HERE / "registry" / "category_registry.json")
    base = template(registry)
    base["registry"]["sha256"] = registry_hash
    write_json(HERE / "templates" / "unified_record.template.json", base)
    (HERE / "templates" / "unified_record.template.yaml").write_text(yaml.safe_dump(base, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    write_json(HERE / "schemas" / "unified_record.schema.json", schema(registry))
    render_examples(base, registry_hash)
    build_master_pill(registry, registry_hash)
    inputs = [FIELD_REGISTRY, UPSTREAM_PROMPT, *SOURCES]
    manifest = {"package": "cpe-lfh-unified/1.0", "generated": [{"path": str(p.relative_to(HERE)).replace("\\", "/"), "sha256": sha(p), "bytes": p.stat().st_size} for p in inputs], "outputs": []}
    for p in sorted(HERE.rglob("*")):
        if p.is_file() and p.name != "PACKAGE_MANIFEST.json" and "__pycache__" not in p.parts:
            manifest["outputs"].append({"path": str(p.relative_to(HERE)), "sha256": sha(p), "bytes": p.stat().st_size})
    write_json(HERE / "PACKAGE_MANIFEST.json", manifest)
    print(json.dumps({"status": "BUILT", "categories": registry["counts"], "examples": len(SOURCES), "provider_calls": 0}, indent=2))

if __name__ == "__main__":
    main()

