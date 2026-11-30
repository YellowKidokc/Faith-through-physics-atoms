"""Read-only inventory of the flat X:/Python API script library."""
from __future__ import annotations

import ast
import hashlib
from pathlib import Path

ROOT = Path(r"X:\Python API")

# Questions describe possible analysis, not an assertion that the script was
# safely run or that its answer has passed an evidence review.
QUESTIONS = {
    "academic_scorer.py": ["What academic claims, citations, and overstatements does the paper contain?"],
    "analyze_coherence.py": ["How consistent are concepts across a paper series?"],
    "analyze_paper.py": ["What does the local paper analyzer report?"],
    "assumption_stack.py": ["Which assumptions does each argument require?"],
    "canonical_anchors.py": ["Which canonical anchors are relevant for review?"],
    "chi_computation.py": ["Which inputs would a chi calculation require?"],
    "claim_inventory.py": ["What exact assertions are candidates for claim review?"],
    "co_term_density.py": ["Which concepts co-occur within a chosen text window?"],
    "coherence_score.py": ["What consistency analysis is proposed for the text?"],
    "cooccurrence_analyzer.py": ["Which concepts co-occur across the indexed corpus?"],
    "correlation_engine.py": ["What cross-document term correspondence is suggested?"],
    "dns_calculator.py": ["How does the defined semantic novelty formula score an input?"],
    "duplicate_finder.py": ["Which indexed notes may be duplicates?"],
    "emotion_analyzer.py": ["Which emotion terms or model labels appear in the text?"],
    "equation_audit.py": ["What equations and assumptions need mathematical review?"],
    "evidence_map.py": ["Which evidence statements are linked to which claims?"],
    "extract_text.py": ["What visible paper text can be extracted without changing the source?"],
    "heartbeat_analyzer.py": ["What structural motifs recur across the paper?"],
    "idea_density_analyzer.py": ["What is the text's estimated idea density?"],
    "kill_conditions.py": ["What would defeat each exact claim?"],
    "linguistic_analyzer.py": ["How complex are the sentences, vocabulary, and syntax?"],
    "master_equation_network.py": ["Which master equation variables are referenced or mapped?"],
    "matter_analysis.py": ["What matter-related analysis does the script define?"],
    "nlp_analyzer.py": ["Which entities, topics, and key sentences are detected?"],
    "novelty_classification.py": ["Which claims are new relative to the reviewed corpus?"],
    "overlap_calculator.py": ["How much do two supplied proposition sets overlap?"],
    "overstatement_detector.py": ["Where does wording exceed the available evidence?"],
    "paper_analyzer.py": ["What are the paper's structural, grammatical, argument, flow, and link metrics?"],
    "paper_compare.py": ["How do two or more papers differ on measured features?"],
    "physics.py": ["Which physics analogies and kill tests are proposed?"],
    "physics_comparison.py": ["What claimed physics mapping needs a boundary check?"],
    "quick_stats.py": ["What counts exist in a specified vault?"],
    "revision_plan.py": ["What revisions would address identified gaps?"],
    "run_series_analytics.py": ["What patterns emerge across a paper series?"],
    "scorer.py": ["How does the defined 7Q scoring model combine supplied inputs?"],
    "smart_breakthrough_detector.py": ["Which passages are candidate breakthroughs for human review?"],
    "spine_analysis.py": ["What thesis and dependency spine does the paper present?"],
    "text_analyzer.py": ["How many words, paragraphs, keywords, and reading-grade estimates does the paper have?"],
    "theophysics_scorer.py": ["Which framework terms appear, as lexical signals only?"],
    "truth_coherence_scanner.py": ["Which text markers does the heuristic scanner label?"],
    "truth_runner.py": ["Which scanner metrics are returned for the document?"],
    "validation_scaffold.py": ["Which indexed claims still lack validation?"],
    "word_level_mapper.py": ["Which words or sentences match supplied anchor sets?"],
}
LLM_PROMPTS = {"assumption_stack.py", "claim_inventory.py", "coherence_score.py", "equation_audit.py",
               "evidence_map.py", "kill_conditions.py", "novelty_classification.py", "overstatement_detector.py",
               "physics_comparison.py", "revision_plan.py", "spine_analysis.py"}
SAFE_ADAPTERS = {"text_analyzer.py": "text-statistics", "linguistic_analyzer.py": "linguistic-depth",
                 "idea_density_analyzer.py": "idea-density", "emotion_analyzer.py": "emotion-profile",
                 "paper_analyzer.py": "paper-structure", "theophysics_scorer.py": "theophysics-lexical"}
SAFE_ADAPTERS.update({"academic_scorer.py": "academic-markers", "nlp_analyzer.py": "nlp-deep",
                      "heartbeat_analyzer.py": "heartbeat"})


def role(name: str) -> str:
    if name in LLM_PROMPTS or name.startswith(("openai_", "ollama_")):
        return "llm_or_prompt"
    if name in {"app.py", "main.py", "intake.py", "docker_entrypoint.py"} or name.startswith(("run_", "pipeline")):
        return "orchestrator_or_intake"
    if name.startswith(("add_", "clean_", "consolidate_", "create_", "sync_", "vault_", "grace_vault")) or name in {"toolkit_manager.py", "promotion_pass.py", "auto_linker.py"}:
        return "source_or_vault_mutation"
    if name.startswith(("render_", "generate_", "dashboard_", "build_", "html_report", "template_", "paper_i_", "concept_hub")):
        return "renderer_or_generator"
    if name.startswith(("snapshot_", "id_", "uid_", "canonical_", "validation_")):
        return "identity_schema_or_validation"
    if name.startswith("_"):
        return "fixture_or_helper"
    return "candidate_analysis_or_helper"


def catalog() -> dict:
    entries = []
    for path in sorted(ROOT.glob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8-sig", errors="replace"))
            functions = [node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
            parse_status = "OK"
        except (SyntaxError, OSError) as exc:
            functions, parse_status = [], type(exc).__name__
        entries.append({"script": path.name, "path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "role": role(path.name), "parse_status": parse_status,
                        "top_level_functions": functions,
                        "paper_questions": QUESTIONS.get(path.name, []),
                        "callable_analyzer": SAFE_ADAPTERS.get(path.name),
                        "execution_state": "WIRED_READ_ONLY" if path.name in SAFE_ADAPTERS else "INVENTORIED_NOT_WIRED"})
    return {"root": str(ROOT), "script_count": len(entries), "scripts": entries,
            "boundary": "Questions are capability prompts; script names, heuristic scores, and shared terms are not evidence or proof."}
