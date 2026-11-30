"""Paper-linked Fruits signals and review envelope.

Lexical and semantic similarity outputs are candidate text signals. The
interpretive assessment remains unfilled until a reviewer cites source spans.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
AUDIT_PATH = REPO / "_scripts" / "fruit_audit.py"
HEARTBEAT_PATH = Path(r"X:\04_STATIONS\paper-intelligence-suite.station\12_HEARTBEAT\heartbeat_analyzer.py")
LEAN_ROOT = Path(r"D:\GitHub\Faith-Thru-Physics-Lean-4-")
FRUIT_CONDITIONS = {
    "love": ("presence", "affective", 0),
    "joy": ("delight", "affective", 1),
    "peace": ("equilibrium", "affective", 2),
    "patience": ("delay", "relational", 0),
    "kindness": ("neighborNeed", "relational", 1),
    "goodness": ("moralChoice", "relational", 2),
    "faithfulness": ("time", "regulatory", 0),
    "gentleness": ("power", "regulatory", 1),
    "self_control": ("impulse", "regulatory", 2),
}
STRESS_TESTS = ("source", "cost", "endurance", "relation", "power", "correction", "outsider", "succession")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fruit_specs():
    spec = importlib.util.spec_from_file_location("fruit_audit_for_review", AUDIT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Fruits audit script cannot be imported")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.FRUITS


def marker_spans(text: str, markers: tuple[str, ...], limit: int = 8) -> list[dict[str, Any]]:
    spans = []
    for marker in markers:
        pattern = r"(?<!\w)" + re.escape(marker).replace(r"\ ", r"[\s_-]+") + r"(?!\w)"
        for match in re.finditer(pattern, text, flags=re.I):
            spans.append({"start": match.start(), "end": match.end(), "quote": text[match.start():match.end()],
                          "marker": marker})
    spans.sort(key=lambda item: (item["start"], item["end"]))
    return spans[:limit]


def heartbeat(text: str, source_name: str, timeout: int = 120) -> dict[str, Any]:
    if not HEARTBEAT_PATH.is_file():
        return {"status": "MISSING_SCRIPT", "result": None, "script_sha256": None}
    with tempfile.TemporaryDirectory(prefix="fruits-heartbeat-") as tmp:
        source = Path(tmp) / Path(source_name).name
        output = Path(tmp) / "heartbeat.json"
        source.write_text(text, encoding="utf-8")
        code = ("import json,sys;from pathlib import Path;"
                "sys.path.insert(0,str(Path(sys.argv[1]).parent));"
                "import heartbeat_analyzer as h;"
                "r=h.analyze(sys.argv[2]);"
                "Path(sys.argv[3]).write_text(json.dumps(r,ensure_ascii=False,default=str),encoding='utf-8')")
        try:
            proc = subprocess.run([sys.executable, "-c", code, str(HEARTBEAT_PATH), str(source), str(output)],
                                  capture_output=True, text=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            return {"status": "TIMED_OUT", "result": None, "script_sha256": sha(HEARTBEAT_PATH)}
        if proc.returncode or not output.is_file():
            return {"status": "FAILED", "result": None, "script_sha256": sha(HEARTBEAT_PATH),
                    "error": proc.stderr[-1000:] or f"exit {proc.returncode}"}
        data = json.loads(output.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or "heartbeat_error" in data:
            return {"status": "FAILED", "result": data, "script_sha256": sha(HEARTBEAT_PATH)}
        return {"status": "SUCCEEDED_TEXT_SIMILARITY", "result": data, "script_sha256": sha(HEARTBEAT_PATH)}


def evaluate(text: str, paper_uuid: str, source_name: str, domain: str = "theophysics",
             run_semantic: bool = False, timeout: int = 120) -> dict[str, Any]:
    if not text.strip() or not paper_uuid.strip():
        raise ValueError("Paper text and paper_uuid are required")
    specs = _fruit_specs()
    rows = []
    for spec in specs:
        positive = marker_spans(text, spec.positive_markers)
        negative = marker_spans(text, spec.negative_markers)
        fruit_id = spec.name.lower().replace("-", "_")
        condition = FRUIT_CONDITIONS.get(fruit_id)
        rows.append({"fruit": spec.name.lower().replace("-", "_"), "fruit_class": spec.fruit_class,
                     "axiom_id": spec.axiom_id, "question": spec.question,
                     "response_condition": condition[0] if condition else None,
                     "axis": condition[1] if condition else None,
                     "stage": condition[2] if condition else None,
                     "positive_spans": positive, "negative_spans": negative,
                     "positive_hits_shown": len(positive), "negative_hits_shown": len(negative),
                     "signal_status": "LEXICAL_MARKERS_ONLY",
                     "assessment": "not_assessable", "score": None, "confidence": None,
                     "stress_tests": {name: "unknown" for name in STRESS_TESTS},
                     "mechanism": None, "counterevidence": [], "stakeholder_views": [],
                     "counterfeit": {"status": "unknown", "missing_companion": None,
                                     "anti_fruit_output": None},
                     "reasons": [], "cautions": []})
    semantic = heartbeat(text, source_name, timeout) if run_semantic else {"status": "NOT_RUN", "result": None,
                                                                      "script_sha256": sha(HEARTBEAT_PATH) if HEARTBEAT_PATH.is_file() else None}
    canonical = [row for row in rows if row["fruit_class"] == "canonical-fruit"]
    meaning_status = "NOT_APPLICABLE" if domain.lower() not in {"theophysics", "theology", "christian"} else "NOT_ASSESSED"
    return {"schema_version": "fruits-paper-review/1.0", "station": "fruits",
            "paper_uuid": paper_uuid, "source_name": Path(source_name).name,
            "source_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "domain": domain, "status": meaning_status,
            "not_applicable_reason": "Theological interpretation was not requested for this domain" if meaning_status == "NOT_APPLICABLE" else "",
            "fruits": canonical, "companion_dimensions": [row for row in rows if row["fruit_class"] != "canonical-fruit"],
            "semantic_heartbeat": semantic,
            "topbar": {"state": "TEXT_SIGNALS_ONLY", "nine_fruits": [row["fruit"] for row in canonical],
                       "heartbeat_summary": (semantic.get("result") or {}).get("summary") if semantic["status"] == "SUCCEEDED_TEXT_SIMILARITY" else None,
                       "interpretive_grade": None},
            "review_requirements": ["Each interpretive judgment needs exact source spans and reasons",
                                    "Check hostile and favorable readings", "Test source, cost, endurance, and relation",
                                    "Record counterevidence and affected stakeholders",
                                    "Do not infer truth or a person's spiritual condition from text scores"],
            "formal_structure": {
                "status": "MODEL_WITNESSED_ONLY",
                "source": str(LEAN_ROOT / "TruthLoveFruitsGauntlet.lean"),
                "source_sha256": sha(LEAN_ROOT / "TruthLoveFruitsGauntlet.lean") if (LEAN_ROOT / "TruthLoveFruitsGauntlet.lean").is_file() else None,
                "theorems": ["conditionFruitEquiv", "manifestation_preserves_axis",
                             "manifestation_preserves_stage", "all_conditions_eligible_gives_all_nine_fruits",
                             "root_truth_and_love_do_not_alone_give_nine"],
                "assumptions": "Nine response conditions, their Fruit pairing, and Truth/Love predicates are supplied to the model.",
                "boundary": "Formal results do not establish that source text or lived behavior instantiates these predicates."},
            "provenance": {"fruit_audit_script": str(AUDIT_PATH), "fruit_audit_sha256": sha(AUDIT_PATH),
                           "heartbeat_script": str(HEARTBEAT_PATH), "heartbeat_sha256": semantic.get("script_sha256")}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("--paper-uuid", required=True)
    parser.add_argument("--domain", default="theophysics")
    parser.add_argument("--semantic", action="store_true", help="Run the slower SBERT heartbeat scorer")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.paper.read_text(encoding="utf-8-sig"), args.paper_uuid, args.paper.name,
                      args.domain, args.semantic)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_suffix(args.output.suffix + ".tmp")
    temp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(args.output)
    print(json.dumps({"status": result["status"], "semantic_status": result["semantic_heartbeat"]["status"],
                      "output": str(args.output)}))


if __name__ == "__main__":
    main()
