"""Additive, source-preserving YAML catalog for the canon folder."""
from __future__ import annotations

import hashlib
import argparse
import json
import re
from collections import Counter
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
CANON = ROOT / "canon"
SOURCE_PILLS = ROOT / "mothership" / "pills"
CATALOG = CANON / "pills"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def record_key(path: str) -> str:
    return "tp:record/" + hashlib.sha256(path.encode("utf-8")).hexdigest()[:20]


def category(record: dict) -> str:
    kind = record.get("type")
    if kind and kind != "unclassified":
        return kind
    path = record["pill"].lower()
    semantic_id = str(record.get("id") or "")
    if "/evidence/" in path or semantic_id.startswith("tp:evidence:"):
        return "evidence"
    if "/papers/" in path or "/paper/" in path:
        return "paper"
    if "/vocab/" in path or "/_vocab/" in path:
        return "vocabulary"
    if "/_protocol/" in path:
        return "protocol"
    if "/03_synthesis/" in path or semantic_id.startswith("tp:bridges/"):
        return "bridge"
    if "/01_canonical/" in path:
        return "claim"
    if "/registry" in path:
        return "registry"
    return "unclassified"


def write_new(path: Path, record: dict, generated: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = yaml.safe_dump(record, allow_unicode=True, sort_keys=False, width=1000)
    if path.exists():
        if path.read_text(encoding="utf-8") != data:
            if not generated:
                raise RuntimeError(f"Refusing to overwrite changed file: {path}")
            temporary = path.with_suffix(path.suffix + ".tmp")
            temporary.write_text(data, encoding="utf-8")
            temporary.replace(path)
    else:
        path.write_text(data, encoding="utf-8")


def main(check: bool = False) -> None:
    connection_path = CATALOG / "paper-connections.v1.yaml"
    if not connection_path.exists():
        write_new(connection_path, {"schema_version": "canon-paper-connections/1.0", "status": "REVIEW_REQUIRED", "connections": []})
    connections_file = yaml.safe_load(connection_path.read_text(encoding="utf-8")) or {}
    if connections_file.get("schema_version") != "canon-paper-connections/1.0":
        raise RuntimeError("Unsupported paper connection schema")
    counts = Counter()
    records = []
    links = []
    aliases = {}
    for source in sorted(SOURCE_PILLS.rglob("*.pill.yaml")):
        pill = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
        face = pill.get("face") or {}
        veins = pill.get("veins") or {}
        counts[face.get("target_type") or "unclassified"] += 1
        item_id = face.get("node_id") or face.get("claim_id")
        if face.get("claim_id") and item_id and face["claim_id"] != item_id:
            aliases[face["claim_id"]] = item_id
        records.append({
            "record_id": record_key(relative(source)),
            "id": item_id,
            "type": face.get("target_type") or "unclassified",
            "status_as_recorded": face.get("status"),
            "pill": relative(source),
            "source": relative(source),
            "source_sha256": "sha256:" + digest(source),
        })
        for edge in veins.get("edges") or []:
            if isinstance(edge, dict) and item_id and edge.get("target"):
                links.append({"from": item_id, "relation": edge.get("type") or "relatedTo", "to": edge["target"], "status_as_recorded": edge.get("status"), "source": relative(source)})

    for source in sorted((ROOT / "lean" / "Theophysics").glob("*.lean")):
        body = source.read_text(encoding="utf-8")
        names = re.findall(r"(?m)^\s*(?:theorem|lemma)\s+([A-Za-z_][A-Za-z_0-9]*)", body)
        assumptions = re.findall(r"(?m)^\s*(?:structure|class|axiom)\s+([A-Za-z_][A-Za-z_0-9]*)", body)
        record = {
            "schema_version": "canon-catalog/1.0",
            "id": "tp:lean/" + source.stem,
            "type": "formal_source",
            "status": "SOURCE_INSPECTED_BUILD_UNVERIFIED",
            "source": {"path": relative(source), "sha256": "sha256:" + digest(source)},
            "declarations": names,
            "assumption_structures": assumptions,
            "scope": "Lean declarations are conditional on their typed premises and structures; this record is not a build receipt or empirical proof.",
            "paper_refs": [],
        }
        target = CATALOG / "formal" / (source.stem + ".pill.yaml")
        if not check:
            write_new(target, record, generated=True)
        records.append({"record_id": record_key(relative(target)), "id": record["id"], "type": record["type"], "status_as_recorded": record["status"], "pill": relative(target), "source": relative(source), "source_sha256": record["source"]["sha256"]})
        counts["formal_source"] += 1

    concept_specs = [
        ("tp:truth/TruthConditionsAvailable", "truth_node", "Truth conditions available", ROOT / "lean" / "Theophysics" / "TruthSubstrateKernel.lean", "41-42", "The Lean predicate states that some proposition in the typed world is truth-apt.", "tp:lean/TruthSubstrateKernel"),
        ("tp:eq/master-equation/v3", "equation", "Master Equation v3", ROOT / "canon" / "atoms" / "equations" / "master-equation.v3.json", "canonicalForm, dynamicForm, rules", "The recorded equation and its stated rules; mathematical and empirical warrant must be assessed separately.", None),
        ("tp:operator/C_W", "operator", "C_W coherence wrapper", ROOT / "canon" / "atoms" / "equations" / "master-equation.v3.json", "canonicalForm, wrapper, rules", "The equation record names C_W as the wrapper and currently constrains it to be identity and zero-preserving.", "tp:eq/master-equation/v3"),
    ]
    for item_id, kind, label, source, span, description, related in concept_specs:
        record = {"schema_version": "canon-concept/1.0", "id": item_id, "type": kind, "status": "CANDIDATE_CLASSIFICATION_NOT_ADMITTED", "label": label, "description": description, "source": {"path": relative(source), "sha256": "sha256:" + digest(source), "span": span}, "related_id": related, "review_required": True}
        target = CATALOG / "concepts" / (item_id.rsplit("/", 1)[-1] + ".pill.yaml")
        if not check:
            write_new(target, record, generated=True)
        records.append({"record_id": record_key(relative(target)), "id": item_id, "type": kind, "status_as_recorded": record["status"], "pill": relative(target), "source": relative(source), "source_sha256": record["source"]["sha256"]})
        if related:
            links.append({"from": item_id, "relation": "dependsOn", "to": related, "status_as_recorded": "candidate", "source": relative(target)})
        counts[kind] += 1

    science_registry_path = CANON / "science" / "registry.v1.json"
    science_candidates_path = CANON / "science" / "candidates.v1.json"
    science_registry = json.loads(science_registry_path.read_text(encoding="utf-8"))
    science_candidates = json.loads(science_candidates_path.read_text(encoding="utf-8"))
    hypothesis_sources = {candidate["source_path"] for candidate in science_candidates.get("hypothesis_candidates", [])}
    if science_candidates["registry_sha256"] != "sha256:" + digest(science_registry_path):
        raise RuntimeError("Science registry changed after candidate scan")
    for concept in science_registry["concepts"]:
        record = {"schema_version": "canon-science-pill/1.0", "id": concept["id"], "type": "scientific_concept", "title": concept["name"], "kind": concept["kind"], "scientific_standing": concept["scientific_standing"], "review_status": concept["review_status"], "status": "CANDIDATE_CLASSIFICATION_NOT_ADMITTED", "source_registry": relative(science_registry_path), "source_registry_sha256": "sha256:" + digest(science_registry_path), "mention_rule": "Lexical mentions are discovery leads, not support or proof."}
        target = CATALOG / "science" / (concept["id"].rsplit("/", 1)[-1] + ".pill.yaml")
        if not check:
            write_new(target, record, generated=True)
        records.append({"record_id": record_key(relative(target)), "id": record["id"], "type": record["type"], "status_as_recorded": record["status"], "pill": relative(target), "source": relative(science_registry_path), "source_sha256": record["source_registry_sha256"]})
        counts["scientific_concept"] += 1
    for sighting in science_candidates["sightings"]:
        source = ROOT / sighting["source_path"]
        if not source.is_file() or "sha256:" + digest(source) != sighting["source_sha256"]:
            raise RuntimeError(f"Science sighting source changed: {source}")
        if sighting.get("atom_id"):
            links.append({"from": sighting["atom_id"], "relation": "mentions", "to": sighting["concept_id"], "status_as_recorded": "UNREVIEWED_MATCH", "source": sighting["source_path"]})

    crown = ROOT / "master-equation" / "07_paper" / "crown"
    for folder in sorted(crown.iterdir()):
        if not folder.is_dir() or not (folder / "claims.md").exists():
            continue
        sources = []
        for name, role in (("claims.md", "claim_extraction"), ("evidence.md", "evidence_review"), ("breaks.md", "objections"), ("formal-proof.md", "proof_scaffold")):
            path = folder / name
            if path.exists():
                sources.append({"role": role, "path": relative(path), "sha256": "sha256:" + digest(path)})
        record = {
            "schema_version": "canon-catalog/1.0",
            "id": "tp:paper/crown/" + folder.name,
            "paper_id": "tp:paper/crown/" + folder.name,
            "type": "paper_component",
            "status": "SOURCE_PENDING",
            "title": folder.name.replace("-", " ").title(),
            "sources": sources,
            "claim_ids": [],
            "evidence_ids": [],
            "formal_source_ids": [],
            "definition_ids": [],
            "argument_ids": [],
            "operator_ids": [],
            "truth_node_ids": [],
            "proof_obligation_ids": [],
            "link_rule": "A usedByPaper edge requires an exact source span and a reviewed classification; catalog availability alone is not use.",
            "catalog_ref": "canon/pills/index.v1.yaml",
            "graph_ref": "canon/pills/graph.v1.yaml",
            "available_classifications": "canon/pills/classification.v1.yaml",
            "classification_note": "Crown source chapter was absent when these extraction scaffolds were made. No substantive claim or evidence link is inferred from a placeholder.",
        }
        target = CATALOG / "papers" / "crown" / (folder.name + ".pill.yaml")
        if not check:
            write_new(target, record, generated=True)
        records.append({"record_id": record_key(relative(target)), "id": record["id"], "type": record["type"], "status_as_recorded": record["status"], "pill": relative(target), "source": relative(folder / "claims.md"), "source_sha256": "sha256:" + digest(folder / "claims.md")})
        counts["paper_component"] += 1

    # MTL source-backed definitions are authored by their dedicated builder.
    # Index them as records without deriving a translation or proof from them.
    for target in sorted((CATALOG / "math-translation").glob("*.pill.yaml")):
        pill = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
        if not pill.get("id") or not pill.get("type"):
            raise RuntimeError(f"Invalid math translation pill: {target}")
        records.append({"record_id": record_key(relative(target)), "id": pill["id"], "type": pill["type"],
                        "status_as_recorded": pill.get("status"), "pill": relative(target),
                        "source": relative(target), "source_sha256": "sha256:" + digest(target)})
        counts[pill["type"]] += 1
        if pill["type"] == "math_notation_definition":
            links.append({"from": pill["id"], "relation": "usesTranslationSystem",
                          "to": pill["translation_layer_id"], "source": relative(target)})

    taxonomy = {
        "schema_version": "canon-catalog/1.0",
        "status": "CANDIDATE_DRAFT_NOT_ADMITTED",
        "object_types": ["paper", "paper_component", "claim", "argument", "premise", "inference", "conclusion", "proof_obligation", "formal_source", "formal_proof_receipt", "empirical_evidence", "textual_evidence", "evidence", "source", "definition", "operator", "truth_node", "scientific_concept", "math_translation_system", "math_notation_definition", "math_notation", "math_translation", "axiom", "assumption", "symbol", "equation", "bridge", "analogy", "objection", "counterexample", "prediction", "test", "result", "person", "place", "event", "time_period", "vocabulary", "protocol", "registry", "unclassified"],
        "claim_classes": ["floor_axiom", "definition", "theorem", "bridge", "empirical_anchor", "prediction", "boundary"],
        "evidence_tiers": ["source_text", "formal_proof_given_assumptions", "empirical_observation", "structural_analogy", "theological_interpretation", "unverified"],
        "review_fields": ["source_path", "source_sha256", "claim_ids", "evidence_ids", "formal_source_ids", "defeat_condition", "verification_status", "human_ruling"],
        "identity_contract": {"paper_id": "Permanent key for a paper and every relation that uses it.", "node_id": "Permanent semantic identity; duplicate source records retain separate record IDs.", "record_id": "Unique catalog identity for one physical source record."},
        "relation_types": ["usedByPaper", "defines", "dependsOn", "supports", "challenges", "provesGivenAssumptions", "hasPremise", "hasInference", "hasConclusion", "hasProofObligation", "usesOperator", "constrainsTruthNode", "tests", "reportsResult", "bridgesTo", "citesSource", "mentions"],
        "rigor_contract": {"paper_membership": "Exact paper_id, node_id, source path, source hash, source span, relation, and review status required.", "proof": "State proposition, premises, formal artifact, build receipt, checked theorem dependencies, and remaining interpretation gap.", "evidence": "State source identity, extract or dataset location, method, relevant observation, limits, and whether it supports or challenges the claim.", "truth_node": "Specify proposition, domain, truth conditions, dependencies, and defeat condition; no automatic promotion to verified.", "operator": "Specify input type, output type, transformation, assumptions, and scope."},
        "rule": "A source mention does not establish a claim link, a Lean build, a historical fact, or admission to canon. Add person, place, event, and timeline records only with explicit source spans and identities.",
    }
    ids = {r["id"] for r in records if r["id"]}
    for link in links:
        if link["to"] in aliases:
            link["resolved_to"] = aliases[link["to"]]
    for record in records:
        if record["type"] == "paper_component":
            links.append({"from": record["id"], "relation": "usesCatalog", "to": "tp:catalog/all", "source": record["pill"]})
    unresolved = sorted({link["to"] for link in links if link["to"] not in ids and link["to"] not in aliases and link["to"] != "tp:catalog/all"})
    graph = {"schema_version": "canon-graph/1.0", "identity_rule": "IDs are stable; paths and SHA-256 hashes detect displacement or changes.", "aliases": aliases, "links": links, "unresolved_targets": unresolved}
    index = {"schema_version": "canon-catalog/1.0", "counts": dict(sorted(counts.items())), "records": records}
    by_semantic = {}
    for record in records:
        if record["id"]:
            by_semantic.setdefault(record["id"], []).append(record)
    preferred = {key: sorted(group, key=lambda r: ("/06_EXAMPLES/" in r["pill"], len(r["pill"]), r["pill"]))[0] for key, group in by_semantic.items()}
    lane_index_path = CANON / "claim-evidence" / "index.v1.json"
    lane_index = json.loads(lane_index_path.read_text(encoding="utf-8"))
    lane_records = {}
    for entry in lane_index["records"]:
        lane_record = json.loads((ROOT / entry["json"]).read_text(encoding="utf-8"))
        pill_path = lane_record["beacon"]["source_pill"]
        if "sha256:" + digest(ROOT / pill_path) != lane_record["beacon"]["source_pill_sha256"]:
            raise RuntimeError(f"Claim evidence lane source changed: {pill_path}")
        lane_records[pill_path] = lane_record
    framework = json.loads((CANON / "claim-evidence" / "framework.v1.json").read_text(encoding="utf-8"))
    facet_nodes = [
        {"id": "tp:facet/lean", "label": "Lean", "type": "facet", "tags": ["facet:formal"]},
        {"id": "tp:facet/mathematical-formalism", "label": "Mathematical formalism", "type": "facet", "tags": ["facet:formal"]},
        {"id": "tp:facet/definitions", "label": "Definitions", "type": "facet", "tags": ["facet:vocabulary"]},
    ]
    facet_nodes += [{"id": "tp:facet/framework/" + lane, "label": lane, "type": "framework_lane", "tags": ["facet:framework"]} for lane in framework["framework_lanes"]]
    facet_nodes += [{"id": "tp:facet/evidence/" + lane, "label": lane, "type": "evidence_lane", "tags": ["facet:evidence"]} for lane in framework["evidence_lanes"]]
    mind_nodes = [{"id": "tp:catalog/all", "label": "Shared Canon Catalog", "type": "catalog", "tags": ["type:catalog"]}] + facet_nodes
    facet_edges = [{"from": "tp:facet/evidence/lean_formal", "relation": "subfacetOf", "to": "tp:facet/lean"}, {"from": "tp:facet/evidence/math_derivation", "relation": "subfacetOf", "to": "tp:facet/mathematical-formalism"}]
    for record in records:
        source = ROOT / record["pill"]
        pill = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
        face = pill.get("face") or {}
        veins = pill.get("veins") or {}
        kind = category(record)
        parts = Path(record["pill"]).parts
        domain = parts[2] if len(parts) > 2 and parts[0] == "mothership" else ("lean" if kind == "formal_source" else "paper")
        tags = ["type:" + kind, "domain:" + domain]
        for field, prefix in (("stage", "stage:"), ("claimClass", "claim-class:")):
            value = veins.get(field)
            if isinstance(value, str) and value:
                tags.append(prefix + value)
        if kind == "scientific_concept":
            tags.extend(["science-kind:" + pill["kind"], "science-standing:" + pill["scientific_standing"]])
        if (pill.get("_metadata") or {}).get("source_path") in hypothesis_sources:
            tags.append("source-label:hypothesis-or-prediction")
        lane_record = lane_records.get(record["pill"])
        if lane_record:
            tags.extend(["framework-lane:" + lane_record["framework_lane"]["value"], "defense-class:" + lane_record["defense_class"]])
        label = face.get("name") or face.get("term") or pill.get("title") or (record.get("id") or Path(record["pill"]).stem)
        node = {"id": record["record_id"], "semantic_id": record["id"], "label": label, "type": kind, "status_as_recorded": record["status_as_recorded"], "tags": sorted(set(tags)), "pill": record["pill"], "source": record["source"], "source_sha256": record["source_sha256"]}
        if lane_record:
            node["claim_evidence_id"] = lane_record["id"]
            node["claim_evidence_json"] = "canon/claim-evidence/claims/" + lane_record["id"].rsplit("/", 1)[-1] + ".json"
            node["evidence_gap"] = lane_record["evidence_gap"]
            facet_edges.append({"from": record["record_id"], "relation": "candidateFrameworkLane", "to": "tp:facet/framework/" + lane_record["framework_lane"]["value"], "status_as_recorded": lane_record["framework_lane"]["status"]})
        mind_nodes.append(node)
        sources_to_search = []
        if kind == "paper_component":
            sources_to_search = [ROOT / s["path"] for s in pill.get("sources", [])]
        elif kind == "formal_source":
            sources_to_search = [ROOT / record["source"]]
        elif (pill.get("_metadata") or {}).get("source_path"):
            original_path = ROOT / pill["_metadata"]["source_path"]
            if original_path.is_file():
                sources_to_search = [original_path]
        if not sources_to_search:
            sources_to_search = [ROOT / record["source"]]
        structured_math = bool((pill.get("veins") or {}).get("mathematicalForm"))
        for target, pattern, relation in (("tp:facet/lean", r"\blean\b", "mentionsFacet"), ("tp:facet/mathematical-formalism", r"mathematicalForm|mathematical formalism|formal proof|derivation", "mentionsFacet"), ("tp:facet/definitions", r"\bdefinitions?\b", "mentionsFacet")):
            hits = []
            for search_path in sources_to_search:
                for number, line in enumerate(search_path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if re.search(pattern, line, re.IGNORECASE):
                        hits.append({"path": relative(search_path), "line": number, "sha256": "sha256:" + digest(search_path)})
                        break
            if hits:
                edge_relation = "isFormalSource" if target == "tp:facet/lean" and kind == "formal_source" else "isDefinition" if target == "tp:facet/definitions" and kind == "definition" else "hasMathematicalForm" if target == "tp:facet/mathematical-formalism" and structured_math else relation
                facet_edges.append({"from": record["record_id"], "relation": edge_relation, "to": target, "status_as_recorded": "SOURCE_FIELD_OR_MENTION_NOT_PROOF", "source_hits": hits})
            elif target == "tp:facet/definitions" and kind == "definition":
                facet_edges.append({"from": record["record_id"], "relation": "isDefinition", "to": target, "status_as_recorded": "STRUCTURED_TYPE"})
    mind_edges = list(facet_edges)
    mind_unresolved = []
    for link in links:
        if link["relation"] == "usesCatalog":
            source_record = preferred.get(link["from"])
            target_record = {"record_id": "tp:catalog/all"}
        else:
            candidates = [r for r in records if r["pill"] == link["source"]]
            source_record = candidates[0] if candidates else preferred.get(link["from"])
            target_record = preferred.get(link.get("resolved_to") or link["to"])
        if source_record and target_record:
            mind_edges.append({"from": source_record["record_id"], "relation": link["relation"], "to": target_record["record_id"], "status_as_recorded": link.get("status_as_recorded")})
        else:
            mind_unresolved.append(link)
    valid_relations = set(taxonomy["relation_types"])
    for connection in connections_file.get("connections") or []:
        required = ("paper_id", "node_id", "relation", "source_path", "source_sha256", "source_span", "review_status")
        if not isinstance(connection, dict) or any(not connection.get(key) for key in required):
            raise RuntimeError(f"Incomplete paper connection: {connection}")
        if connection["relation"] not in valid_relations:
            raise RuntimeError(f"Unknown relation: {connection['relation']}")
        paper = preferred.get(connection["paper_id"])
        node = preferred.get(connection["node_id"])
        if not paper or category(paper) not in ("paper", "paper_component") or not node:
            raise RuntimeError(f"Unknown paper or node ID: {connection}")
        path = ROOT / connection["source_path"]
        if not path.is_file() or "sha256:" + digest(path) != connection["source_sha256"]:
            raise RuntimeError(f"Missing or changed connection source: {connection['source_path']}")
        span = connection["source_span"]
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        if not isinstance(span, dict) or not isinstance(span.get("start_line"), int) or not isinstance(span.get("end_line"), int) or not (1 <= span["start_line"] <= span["end_line"] <= len(lines)):
            raise RuntimeError(f"Invalid source line span: {connection['source_path']}")
        if connection["review_status"] not in ("proposed", "source_checked", "reviewed", "rejected"):
            raise RuntimeError(f"Invalid review status: {connection['review_status']}")
        if connection["relation"] == "provesGivenAssumptions" and not all(connection.get(k) for k in ("proposition", "premises", "formal_artifact", "build_receipt")):
            raise RuntimeError("Proof links require proposition, premises, formal_artifact, and build_receipt")
        if connection["relation"] == "provesGivenAssumptions":
            receipt = connection["build_receipt"]
            if not isinstance(receipt, dict) or not receipt.get("path") or not receipt.get("sha256"):
                raise RuntimeError("Formal proof build receipt requires a path and SHA-256")
            receipt_path = ROOT / receipt["path"]
            if not receipt_path.is_file() or "sha256:" + digest(receipt_path) != receipt["sha256"]:
                raise RuntimeError("Formal proof build receipt is missing or changed")
        mind_edges.append({"from": paper["record_id"], "relation": connection["relation"], "to": node["record_id"], "review_status": connection["review_status"], "source_path": connection["source_path"], "source_sha256": connection["source_sha256"], "source_span": connection["source_span"]})
    mindmap = {"schema_version": "canon-mindmap/1.0", "status": "GENERATED_VIEW_NOT_CANON_ADMISSION", "identity": "Mind-map node IDs identify source records; semantic_id identifies the concept. Duplicate example pills stay separate.", "nodes": mind_nodes, "edges": mind_edges, "unresolved_links": mind_unresolved, "duplicate_semantic_ids": {key: [r["record_id"] for r in group] for key, group in sorted(by_semantic.items()) if len(group) > 1}}
    tag_index = {}
    for node in mind_nodes:
        for tag in node.get("tags", []):
            tag_index.setdefault(tag, []).append(node["id"])
    paper_index = {}
    for node in mind_nodes:
        if node.get("type") in ("paper", "paper_component"):
            paper_index[node.get("semantic_id") or node["id"]] = {"record_id": node["id"], "pill": node.get("pill"), "direct_connections": [edge for edge in mind_edges if edge.get("from") == node["id"] and edge.get("review_status") in ("source_checked", "reviewed")]}
    knowledge_bank = {"schema_version": "canon-knowledge-bank/1.0", "status": "GENERATED_INDEX_NOT_CANON_ADMISSION", "catalog_ref": "canon/pills/index.v1.yaml", "mind_map_ref": "canon/pills/mind-map.v1.yaml", "claim_evidence_ref": "canon/claim-evidence/index.v1.json", "nodes": mind_nodes, "edges": mind_edges, "semantic_index": {key: [r["record_id"] for r in group] for key, group in sorted(by_semantic.items())}, "tag_index": dict(sorted(tag_index.items())), "paper_index": paper_index, "unresolved_links": mind_unresolved}
    knowledge_path = CANON / "knowledge-bank" / "knowledge-bank.v1.json"
    knowledge_json = json.dumps(knowledge_bank, ensure_ascii=False, indent=2) + "\n"
    bank_pill = {"schema_version": "canon-knowledge-bank-pill/1.0", "status": "GENERATED_VIEW_NOT_CANON_ADMISSION", "json_source": relative(knowledge_path), "node_count": len(mind_nodes), "edge_count": len(mind_edges), "paper_count": len(paper_index), "claim_evidence_count": len(lane_records), "facet_hubs": [node["id"] for node in facet_nodes], "unresolved_link_count": len(mind_unresolved)}
    if check:
        for name, expected in (("classification.v1.yaml", taxonomy), ("index.v1.yaml", index), ("graph.v1.yaml", graph), ("mind-map.v1.yaml", mindmap)):
            actual = yaml.safe_load((CATALOG / name).read_text(encoding="utf-8"))
            if actual != expected:
                raise RuntimeError(f"Catalog drift: {name}")
        if knowledge_path.read_text(encoding="utf-8") != knowledge_json:
            raise RuntimeError("Knowledge bank drift")
        if yaml.safe_load((CATALOG / "knowledge-bank.v1.pill.yaml").read_text(encoding="utf-8")) != bank_pill:
            raise RuntimeError("Knowledge bank pill drift")
        print(f"PASS: {len(records)} source records, {len(links)} links, {len(unresolved)} unresolved targets; source paths and hashes match")
    else:
        write_new(CATALOG / "classification.v1.yaml", taxonomy, generated=True)
        write_new(CATALOG / "index.v1.yaml", index, generated=True)
        write_new(CATALOG / "graph.v1.yaml", graph, generated=True)
        write_new(CATALOG / "mind-map.v1.yaml", mindmap, generated=True)
        knowledge_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = knowledge_path.with_suffix(".json.tmp")
        temporary.write_text(knowledge_json, encoding="utf-8")
        temporary.replace(knowledge_path)
        write_new(CATALOG / "knowledge-bank.v1.pill.yaml", bank_pill, generated=True)
        print(f"Built {len(records)} records and {len(links)} links; {len(unresolved)} unresolved targets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
