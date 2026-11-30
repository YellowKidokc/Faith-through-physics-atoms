"""Create source-backed MTL definition pills without changing source material."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(r"D:\Math Translation Layer")
OUT = ROOT / "canon" / "pills" / "math-translation"


def digest(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(value, sort_keys=False, allow_unicode=True), encoding="utf-8")


def build() -> list[Path]:
    overview = SOURCE / "MATH_TRANSLATION_LAYER_FULL_BREAKDOWN_2026-09-23.md"
    if not overview.is_file():
        raise FileNotFoundError(overview)
    paths = []
    system = {
        "schema_version": "math-translation-system-pill/1.0",
        "id": "tp:system/math-translation-layer", "type": "math_translation_system",
        "status": "CANDIDATE_DESIGN_REVIEW_REQUIRED",
        "purpose": "Translate a paper's exact math while preserving source, operator structure, context, limits, and review state.",
        "source": {"path": str(overview), "sha256": digest(overview), "kind": "user_supplied_breakdown"},
        "layers": [
            {"name": "provenance", "question": "Where did this expression come from, which version is it, and are symbols ambiguous?"},
            {"name": "symbolic", "question": "What exact expression does the source state, with a normalized display form kept separate?"},
            {"name": "word_for_word", "question": "What does each symbol and operator say in the same grouping and order?"},
            {"name": "spoken", "question": "How can this be read accurately in plain speech or TTS?"},
            {"name": "analogy", "question": "What everyday picture helps, and exactly where does it break?"},
        ],
        "review_fields": ["paper_id", "paper_sha256", "source_span", "equation_id", "notation_ids", "claim_ids",
                          "domain", "units", "assumptions", "derivation_status", "physical_interpretation",
                          "theological_interpretation", "bridge_boundary", "kill_condition", "human_review"],
        "reader_levels": ["easy", "standard", "academic", "proof"],
        "rules": [
            "A word reading or analogy does not prove the equation or its physical interpretation.",
            "A review claim about an API or deployment is not a runtime receipt.",
            "Reuse an approved symbol meaning only when its scope and version match this paper.",
            "Keep the source expression and paper hash unchanged; translations are versioned projections.",
        ],
        "known_local_components": [
            {"path": "_scripts/math_translation.py", "role": "draft claim equation translator"},
            {"path": "mothership/tools/render_reviewed_paper.py", "role": "paper notation discovery and candidate pill output"},
            {"path": str(SOURCE / "math-translation-layer" / "mtl-overlay.js"), "role": "copied browser overlay kit"},
            {"path": str(SOURCE / "theophysics_normalizer.py"), "role": "copied speech normalizer"},
        ],
        "unverified_components": ["Cloudflare Worker source and live endpoint", "full batch completion", "translation CSV contents"],
    }
    path = OUT / "system.pill.yaml"; dump(path, system); paths.append(path)
    for source in sorted((ROOT / "canon" / "atoms" / "symbols").glob("*.json")):
        record = json.loads(source.read_text(encoding="utf-8"))
        symbol = str(record["symbol"])
        pill = {
            "schema_version": "math-notation-definition-pill/1.0", "id": record["id"],
            "type": "math_notation_definition", "status": "SOURCE_RECORDED_REVIEW_REQUIRED",
            "symbol": symbol, "aliases": record.get("aliases", []),
            "target_equation_id": record.get("target"),
            "definition": None, "plain_background": None,
            "scope_note": "The source registry identifies the symbol and target; its precise meaning must be checked against the equation version and paper context.",
            "source": {"path": source.relative_to(ROOT).as_posix(), "sha256": digest(source)},
            "translation_layer_id": system["id"],
        }
        path = OUT / f"symbol-{source.stem}.pill.yaml"; dump(path, pill); paths.append(path)
    return paths


if __name__ == "__main__":
    for item in build():
        print(item)
