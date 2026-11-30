"""Build a paper-linked candidate atom from station receipts.

Station output is retained verbatim in the job record. This module only creates
typed references and page projections; it does not promote NLP text to proof.
"""
from __future__ import annotations

from typing import Any


CHANNELS = {
    "master-equation-canon": "master_equation",
    "axioms": "axioms",
    "coherence-discoherence": "paragraph_coherence",
    "claim-extraction": "claims",
    "claim-classification": "claims",
    "paper-proof-grader": "proofs",
    "paper-intelligence-suite": "analysis",
    "paper-grade-composer": "dashboard",
    "exec-summary": "summaries",
    "summarizer": "summaries",
    "summary-quad": "summaries",
    "plain-language": "reading_layers",
    "reading-level-glossary": "reading_layers",
    "article-taxonomy-classifier": "classification",
    "audience-level": "classification",
    "topbar-tagger": "tags",
    "nabla-chi-classifier": "equation",
    "chi-evaluator": "equation",
    "convergence-tagger": "bridges",
    "fruits-spirit-canon": "fruits_of_spirit",
    "youtube-fact-finder": "source_checks",
}
SLOTS = ("claims", "evidence", "proofs", "arguments", "definitions", "operators",
         "truth_nodes", "master_equation", "axioms", "coherence_factor", "paragraph_coherence", "fruits_of_spirit",
         "scientific_concepts", "math_notation",
         "math_translation", "lean_formal", "bridges", "glyphs", "tags",
         "classification", "reading_layers", "summaries", "equation", "analysis",
         "dashboard", "theological_interpretation", "source_checks")


def build_paper_atom(paper_id: str | None, source_name: str, source_sha256: str,
                     results: list[dict[str, Any]], glyph_events: list[dict[str, Any]],
                     analyzer_results: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    stable_id = paper_id or "sha256:" + source_sha256
    channels: dict[str, list[dict[str, Any]]] = {slot: [] for slot in SLOTS}
    station_status: dict[str, str] = {}
    analyzer_results = analyzer_results or []
    analyzer_status = {item["analyzer"]: item["status"] for item in analyzer_results}
    text_metrics = next((item.get("result", {}) for item in analyzer_results
                         if item["analyzer"] == "text-statistics" and item["status"] == "SUCCEEDED"), {})
    by_station = {item["station"]: item for item in results}
    for item in results:
        name, status = item["station"], item["status"]
        station_status[name] = status
        channel = CHANNELS.get(name)
        if channel:
            channels[channel].append({"station": name, "status": status,
                                      "receipt_ref": f"results/{name}",
                                      "pipeline_sha256": item.get("pipeline_sha256")})
    if glyph_events:
        channels["glyphs"].append({"status": "GENERATED_FROM_SOURCE", "event_count": len(glyph_events),
                                   "receipt_ref": "glyph_projection/events"})

    topbar = by_station.get("topbar-tagger", {})
    topbar_data = topbar.get("result", {}).get("data", {}) if topbar.get("status") == "SUCCEEDED" else {}
    if not isinstance(topbar_data, dict):
        topbar_data = {}
    taxonomy = by_station.get("article-taxonomy-classifier", {})
    taxonomy_data = taxonomy.get("result", {}) if taxonomy.get("status") == "SUCCEEDED" else {}
    if not isinstance(taxonomy_data, dict):
        taxonomy_data = {}
    tag_pills = topbar_data.get("term_pills", [])
    if not isinstance(tag_pills, list):
        tag_pills = []
    # A station tag is a retrieval hint. Only an exact paper identity or source
    # span can create a canonical paper-to-node relation in a later review pass.
    return {
        "schema_version": "paper-analysis-atom/1.0",
        "paper": {"paper_id": stable_id, "source_name": source_name,
                  "source_sha256": source_sha256, "identity_basis": "supplied_paper_id" if paper_id else "source_sha256"},
        "review_status": "CANDIDATE_DRAFT_NOT_ADMITTED",
        "core_analysis": {name: {"station": station,
                                 "status": ("PROXY_ONLY" if name == "coherence_factor" and station_status.get(station) == "SUCCEEDED"
                                            else station_status.get(station, "NOT_RUN")),
                                 "receipt_ref": f"results/{station}"}
                          for name, station in (("master_equation", "master-equation-canon"),
                                                ("axioms", "axioms"),
                                                ("coherence_factor", "coherence-discoherence"),
                                                ("fruits_of_spirit", "fruits-spirit-canon"))},
        "coherence_factor_boundary": "The current coherence-discoherence station checks at most two adjacent paragraph pairs. Its score is a paragraph-consistency proxy, not the defined C/coherence factor of the master equation.",
        "channels": channels,
        "station_status": station_status,
        "analyzer_status": analyzer_status,
        "measurement_layers": {name: {"status": status, "receipt_ref": f"analyzer_results/{name}"}
                               for name, status in analyzer_status.items()},
        "links": [],
        "link_rule": "Require explicit paper_id or source hash, node identity, source span, relation, and review status; shared terms are suggestions only.",
        "page_projection": {
            "topbar": {"tag_pills": tag_pills,
                       "tag_categories": topbar_data.get("categories", []),
                       "master_equation_variables": topbar_data.get("master_equation", []),
                       "paragraph_tags": topbar_data.get("paragraph_tags", []),
                       "status": topbar.get("status", "NOT_RUN")},
            "taxonomy": {"top_categories": taxonomy_data.get("top_categories", []),
                         "audience": taxonomy_data.get("audience", []),
                         "reading_complexity": taxonomy_data.get("reading_complexity"),
                         "status": taxonomy.get("status", "NOT_RUN")},
            "reader_layers": {"source": "source_text", "plain_language": "results/plain-language",
                              "reading_levels": "results/reading-level-glossary",
                              "glyphs": "glyph_projection/annotated_text"},
            "linguistic": {"statistics": "analyzer_results/text-statistics",
                           "depth": "analyzer_results/linguistic-depth",
                           "idea_density": "analyzer_results/idea-density",
                           "emotion_profile": "analyzer_results/emotion-profile",
                           "paper_structure": "analyzer_results/paper-structure",
                           "theophysics_lexical": "analyzer_results/theophysics-lexical",
                           "academic_markers": "analyzer_results/academic-markers",
                           "nlp_deep": "analyzer_results/nlp-deep",
                           "heartbeat": "analyzer_results/heartbeat"},
            "analysis_panels": {"claims": "channels/claims", "evidence": "channels/evidence",
                                "proofs": "channels/proofs", "equation": "channels/equation",
                                "bridges": "channels/bridges", "dashboard": "channels/dashboard",
                                "master_equation": "core_analysis/master_equation",
                                "axioms": "core_analysis/axioms",
                                "coherence_factor": "core_analysis/coherence_factor",
                                "fruits_of_spirit": "core_analysis/fruits_of_spirit"},
            "paper_grade_dashboard": {
                "template_role": "reference_layout",
                "core_rails": {"master_equation": "core_analysis/master_equation",
                               "axioms": "core_analysis/axioms",
                               "coherence_factor": "core_analysis/coherence_factor",
                               "fruits_of_spirit": "core_analysis/fruits_of_spirit"},
                "metrics": {"word_count": text_metrics.get("words"), "section_count": None, "equation_count": None,
                            "claim_count": None, "evidence_marked": None, "kill_condition_count": None},
                "claim_audit_ref": "channels/claims",
                "station_marks": [{"station_name": name, "status": status,
                                   "warnings": [] if status == "SUCCEEDED" else [status]}
                                  for name, status in station_status.items()],
                "data_status": "AWAITING_PAPER_GRADE_AND_REVIEW",
            },
        },
        "gaps": [slot for slot in ("master_equation", "axioms", "coherence_factor", "fruits_of_spirit",
                                    "claims", "evidence", "proofs", "arguments", "definitions",
                                    "truth_nodes", "math_notation", "math_translation", "lean_formal")
                 if slot == "coherence_factor" or not any(ref["status"] == "SUCCEEDED" for ref in channels[slot])],
    }
