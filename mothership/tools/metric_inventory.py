"""Source-backed question and metric inventory for X:/Python API.

Static inspection only. A declared key is a candidate output field, not a
runtime receipt or a validated scientific measure.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from script_catalog import ROOT, QUESTIONS, SAFE_ADAPTERS, catalog

FOCUS = {
    "text_and_readability": ["text_analyzer.py", "linguistic_analyzer.py", "idea_density_analyzer.py", "paper_analyzer.py", "nlp_analyzer.py"],
    "academic_claims_evidence": ["academic_scorer.py", "claim_inventory.py", "evidence_map.py", "kill_conditions.py", "equation_audit.py", "assumption_stack.py", "overstatement_detector.py", "coherence_score.py"],
    "framework_and_truth_heuristics": ["theophysics_scorer.py", "truth_runner.py", "truth_coherence_scanner.py", "chi_computation.py", "heartbeat_analyzer.py", "word_level_mapper.py"],
    "emotion_and_fruit_text_signals": ["emotion_analyzer.py", "heartbeat_analyzer.py", "word_level_mapper.py"],
    "corpus_and_graph": ["graph_builder.py", "co_term_density.py", "cooccurrence_analyzer.py", "correlation_engine.py", "paper_compare.py", "run_series_analytics.py"],
    "physics_and_theory": ["physics.py", "physics_comparison.py", "matter_analysis.py", "novelty_classification.py", "overlap_calculator.py"],
    "schema_and_review": ["snapshot_schema.py", "snapshot_merge.py", "validation_scaffold.py", "spine_analysis.py", "revision_plan.py"],
}
OUTPUT_FUNCTIONS = {"analyze", "analyze_paper", "score_paper", "run", "l1_structural", "l2_grammar",
                    "l3_semantic", "l4_density", "l5_readability", "l6_argument", "l7_flow", "l8_links",
                    "readability_suite", "build_graph", "compute", "write_word_matrix"}
GENERIC = {"file", "text", "name", "status", "error", "errors", "data", "source", "title", "id",
           "path", "result", "success", "input_file", "station_id", "station_name", "processed_at"}


def _fields(path: Path) -> tuple[list[str], list[str]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig", errors="replace"))
    except (SyntaxError, OSError):
        return [], []
    names: set[str] = set()
    dataclass_fields: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in OUTPUT_FUNCTIONS:
            for inner in ast.walk(node):
                if isinstance(inner, ast.Dict):
                    for key in inner.keys:
                        if isinstance(key, ast.Constant) and isinstance(key.value, str):
                            names.add(key.value)
                if isinstance(inner, ast.Subscript) and isinstance(inner.value, ast.Name) and inner.value.id in {"result", "out", "entry", "flat"}:
                    key = inner.slice
                    if isinstance(key, ast.Constant) and isinstance(key.value, str):
                        names.add(key.value)
        if isinstance(node, ast.ClassDef):
            for inner in node.body:
                if isinstance(inner, ast.AnnAssign) and isinstance(inner.target, ast.Name):
                    dataclass_fields.add(f"{node.name}.{inner.target.id}")
    return sorted(x for x in names if x not in GENERIC and len(x) <= 80), sorted(dataclass_fields)


def _constants(path: Path, constant_names: set[str]) -> dict[str, list[str]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig", errors="replace"))
    except (SyntaxError, OSError):
        return {}
    found = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign) or not any(isinstance(t, ast.Name) and t.id in constant_names for t in node.targets):
            continue
        name = next(t.id for t in node.targets if isinstance(t, ast.Name) and t.id in constant_names)
        try:
            value = ast.literal_eval(node.value)
        except (ValueError, TypeError):
            continue
        if isinstance(value, dict):
            found[name] = list(map(str, value.keys()))
        elif isinstance(value, (list, tuple, set)):
            found[name] = list(map(str, value))
    return found


def build_registry() -> dict:
    base = catalog()
    groups = []
    seen = set()
    for group, filenames in FOCUS.items():
        scripts = []
        for filename in filenames:
            path = ROOT / filename
            if not path.is_file():
                continue
            fields, dataclass_fields = _fields(path)
            scripts.append({"script": filename, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                            "api_analyzer": SAFE_ADAPTERS.get(filename),
                            "execution_state": "WIRED" if filename in SAFE_ADAPTERS else "INVENTORY_ONLY",
                            "questions": QUESTIONS.get(filename, []),
                            "declared_field_candidates": fields,
                            "schema_fields": dataclass_fields})
            seen.add(filename)
        groups.append({"folder": group, "scripts": scripts})
    special = {
        "word_level_mapper.py": _constants(ROOT / "word_level_mapper.py", {"GOEMOTIONS_LABELS", "FRUIT_BLEND", "ANTI_FRUIT_MAP"}),
        "canonical_anchors.py": _constants(ROOT / "canonical_anchors.py", {"PROPERTIES_24", "LAWS_CONSTRUCTIVE", "LAWS_DESTRUCTIVE", "FRUITS_PHYSICS", "ANTI_FRUITS_PHYSICS", "ARMOR", "BEATITUDES", "GIFTS", "COUPLINGS"}),
        "heartbeat_analyzer.py": _constants(ROOT / "heartbeat_analyzer.py", {"FRUIT_ANCHORS", "CHI_ANCHORS", "STRUCTURAL_PATTERNS"}),
    }
    metric_questions = []
    visited = set()
    for group in groups:
        for script in group["scripts"]:
            for field in script["declared_field_candidates"]:
                key = (script["script"], field)
                if key in visited:
                    continue
                visited.add(key)
                metric_questions.append({"script": script["script"], "field": field,
                                         "question": f"What value, method, and status does {script['script']} report for {field} on this paper?",
                                         "state": "FIELD_DECLARED_NOT_COMPUTED"})
    return {"schema_version": "paper-metric-inventory/1.0", "root": str(ROOT),
            "source_script_count": base["script_count"], "focused_scripts": len(seen),
            "groups": groups, "channel_definitions": special, "metric_questions": metric_questions,
            "all_scripts": base["scripts"],
            "interpretation": {"declared_field_candidates": "Static keys found in output functions; not guaranteed runtime fields.",
                               "schema_fields": "Typed fields declared in source; may be empty in a paper.",
                               "questions": "Candidate questions, not completed answers.",
                               "scores": "Text similarity, emotion labels, and lexical rubrics do not measure truth, grace, holiness, or proof."}}


def markdown(registry: dict) -> str:
    lines = ["# Paper analysis question and metric inventory", "",
             f"Source: `{registry['root']}` · {registry['source_script_count']} Python files · {registry['focused_scripts']} focused producer scripts.",
             "", "Each field below is source-declared. A blank, fallback, or prompt-only result must stay blank in the paper atom. Scores based on wording or similarity are text signals, not proof.", ""]
    for group in registry["groups"]:
        lines.extend(["## " + group["folder"].replace("_", " ").title(), ""])
        for script in group["scripts"]:
            lines.append(f"### {script['script']} — {script['execution_state']}")
            lines.append("")
            for q in script["questions"]:
                lines.append("- **Question:** " + q)
            if script["declared_field_candidates"]:
                lines.append("- **Declared output keys:** " + ", ".join(f"`{x}`" for x in script["declared_field_candidates"]))
            if script["schema_fields"]:
                lines.append("- **Schema fields:** " + ", ".join(f"`{x}`" for x in script["schema_fields"]))
            if not script["questions"] and not script["declared_field_candidates"] and not script["schema_fields"]:
                lines.append("- Contract requires direct review; no paper metric was statically confirmed.")
            lines.append("")
    lines.extend(["## Word-level channel families", ""])
    for source, constants in registry["channel_definitions"].items():
        lines.append("### " + source)
        lines.append("")
        for name, values in constants.items():
            lines.append(f"- **{name} ({len(values)}):** " + ", ".join(values))
        lines.append("")
    lines.extend(["## Additional word-level questions", "",
                  "The word-level mapper declares channels A–N. Its source includes 28 GoEmotions labels including neutral, while the comment calls the channel 27. The counts below use the actual declared labels. Values are aligned to word positions but several are computed at sentence level and copied to those positions.", "",
                  "- Which emotion model labels are assigned to each sentence/word position?",
                  "- Which nine fruit and nine anti-fruit blends are calculated from those model labels?",
                  "- Which semantic similarities are assigned for nine fruit anchors and ten χ variables?",
                  "- Which of 11 structural patterns appear at each position?",
                  "- Which of 24 properties, ten constructive laws, and ten destructive laws are closest to each sentence?",
                  "- Which Fruits-as-Physics and anti-fruit anchors, six Armor pieces, eight Beatitudes, nine Gifts, and eight Couplings are closest?",
                  "- If OpenAI scoring was explicitly run, what sentence type, bridge score, logic score, falsifiability, axiom dependency count, theory count, and objection marker were returned?",
                  "- Which channel values were unavailable, model fallback, or copied from a sentence rather than measured for that exact word?", ""])
    focused = {script["script"] for group in registry["groups"] for script in group["scripts"]}
    by_role = defaultdict(list)
    for entry in registry["all_scripts"]:
        if entry["script"] not in focused:
            by_role[entry["role"]].append(entry)
    lines.extend(["## Remaining scripts by role", "",
                  "These scripts are included for completeness. A source writer, renderer, fixture, or orchestrator is not automatically a per-paper measurement.", ""])
    for role, entries in sorted(by_role.items()):
        lines.extend(["### " + role.replace("_", " ").title(), ""])
        for entry in entries:
            question = entry["paper_questions"]
            label = f"`{entry['script']}`"
            if question:
                label += " — " + " / ".join(question)
            lines.append("- " + label)
        lines.append("")
    lines.extend(["## Field-by-field API questions", "",
                  "These questions are generated from source-declared field keys. The field may be absent at runtime, so every answer needs a status and method.", ""])
    for item in registry["metric_questions"]:
        lines.append(f"- `{item['script']}` · `{item['field']}` — {item['question']}")
    lines.append("")
    return "\n".join(lines)


def prompt() -> str:
    return """# Paper analysis prompt pack

Use one prompt per folder. Supply the original paper text, paper ID, SHA-256, and the exact registry section. Return JSON under that paper ID. Quote exact source spans for claims and mark every unanswered field `null` with a reason. Distinguish extraction, heuristic text signal, mathematical derivation, empirical observation, Lean receipt, and theological interpretation. Never infer truth, proof, or spiritual condition from a lexical or emotion score.

## Text and readability
Count visible words, letters, paragraphs, estimated sentences, unique terms, length distributions, and grade estimates. State cleaning rules and formula names. Provide counts separately from interpretations.

## Academic claims and evidence
List exact claim spans. For each, give lane, physics claim type if relevant, defense class, evidence needed/present/gap, proof boundary, and kill condition. A citation marker is not verified evidence.

## Framework and truth heuristics
Identify explicit master-equation variables, axioms, coherence definitions, and Fruits language. Separate quotations and term hits from proposed mappings. Do not assign a truth or spiritual score without an explicit reviewed measurement contract.

## Emotion and fruit text signals
Report model labels as labels about text. Include model/version and any fallback. Do not treat labels as measurements of a person or as evidence of spiritual fruit.

## Corpus and graph
Compare papers only when both source identities and hashes are supplied. Return suggested links with span, relation, and confidence; do not promote shared terms to corroboration.

## Physics and theory
Identify each established theory, model, hypothesis, or analogy. State its source, domain, equation, scope, evidence burden, and what would break the proposed bridge. Keep mainstream status separate from the paper's interpretation.

## Schema and review
Populate the paper snapshot with explicit nulls for missing data. Preserve original text and hash, attach provenance for each node, and keep candidate admission status until human review.
"""


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Inventory X:/Python API metrics without executing source scripts")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--markdown", type=Path)
    parser.add_argument("--prompts", type=Path)
    args = parser.parse_args()
    registry = build_registry()
    for target, content in ((args.json, json.dumps(registry, ensure_ascii=False, indent=2) + "\n"),
                            (args.markdown, markdown(registry)), (args.prompts, prompt())):
        if target:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    print(json.dumps({"scripts": registry["source_script_count"], "focused": registry["focused_scripts"],
                      "groups": len(registry["groups"])}))
