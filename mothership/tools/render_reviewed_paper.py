"""Build a paper-facing Markdown projection from a CKG receipt and verified paper.

The companion is a processing receipt, never a source of displayed prose.
Pills are attached only through explicit paper/claim IDs or the paper hash.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import uuid
from pathlib import Path

import yaml
from markdown import markdown as md_to_html

ROOT = Path(__file__).resolve().parents[2]
GLYPH_DIR = ROOT / "mothership" / "theophysics_glyphs"
sys.path.insert(0, str(GLYPH_DIR))
from glyph_interjector import _detect_glyphs, _sentences  # noqa: E402


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def frontmatter(path: Path) -> dict:
    content = path.read_text(encoding="utf-8-sig")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", content, re.S)
    if not match:
        raise ValueError("CKG companion has no YAML frontmatter")
    value = yaml.safe_load(match.group(1))
    if not isinstance(value, dict):
        raise ValueError("CKG frontmatter is not a mapping")
    return value


def glyph_prose(markdown: str) -> tuple[str, list[dict]]:
    """Annotate prose sentences, leaving Markdown structure and code untouched."""
    output = []
    events = []
    fenced = False
    offset = 0
    for line in markdown.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            fenced = not fenced
            output.append(line)
        elif fenced or not line.strip() or re.match(r"\s*(?:#{1,6}\s|>|[-*+]\s|\d+\.\s|\||<|---\s*$)", line):
            output.append(line)
        else:
            # Keep inline links, code, and images intact. If present, leave the
            # line alone until a Markdown-aware parser can provide safe spans.
            if re.search(r"`|!?\[[^]]*\]\([^)]*\)|<[^>]+>", line):
                output.append(line)
            else:
                annotated = []
                for start, end, sentence in _sentences(line):
                    glyphs = _detect_glyphs(sentence)
                    names = [g["name"] for g in glyphs]
                    if glyphs and sentence.strip():
                        leading = len(sentence) - len(sentence.lstrip())
                        prefix = "".join(g["char"] for g in glyphs) + " "
                        annotated.append(sentence[:leading] + prefix + sentence[leading:])
                        events.append({"source_offset": offset + start + leading, "glyphs": names})
                    else:
                        annotated.append(sentence)
                output.append("".join(annotated))
        offset += len(line)
    return "".join(output), events


def linked_pills(root: Path, paper_id: str, paper_uuid: str, claim_ids: list[str], paper_hash: str) -> list[dict]:
    """Use only explicit identity fields; topic or term similarity is insufficient."""
    matches = []
    identities = {paper_id, paper_uuid, *claim_ids}
    paths = list((root / "canon" / "pills").rglob("*.yaml"))
    paths += list((root / "mothership" / "pills").rglob("*.pill.yaml"))
    for path in sorted(paths):
        try:
            item = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if not isinstance(item, dict):
            continue
        face = item.get("face") if isinstance(item.get("face"), dict) else {}
        source = face.get("source") if isinstance(face.get("source"), dict) else {}
        fields = (item.get("paper_id"), item.get("paper_uuid"), item.get("claim_id"), item.get("source_paper_id"),
                  source.get("doc_uuid"))
        refs = item.get("paper_ids", []) or []
        if not isinstance(refs, list):
            refs = []
        hashes = (item.get("paper_sha256"), item.get("source_sha256"), source.get("doc_sha256"))
        if any(value in identities for value in fields if isinstance(value, str)) or any(value in identities for value in refs) or paper_hash in hashes:
            if "ckg_companions" in path.parts:
                continue  # The analyst wrapper is a receipt, not a paper node.
            matches.append({"path": path.relative_to(root).as_posix(), "id": item.get("id") or item.get("node_id") or face.get("uuid") or path.stem, "type": item.get("type") or item.get("source_role") or face.get("target_type") or "pill", "status": item.get("review_status") or item.get("status") or face.get("status") or "UNREVIEWED", "sha256": sha256(path.read_bytes())})
    return matches


def paper_pill(meta: dict, paper: Path, paper_hash: str, companion: Path, pills: list[dict]) -> dict:
    """One stable paper anchor. Its edges name nodes; they do not prove them."""
    paper_id = str(meta["paper_id"])
    claims = [str(v) for v in meta.get("claim_ids", [])]
    categories = {name: [] for name in ("claim", "evidence", "proof", "lean4", "definition", "math_notation", "math_translation", "other")}
    for pill in pills:
        kind = str(pill["type"]).lower()
        category = next((name for name in ("claim", "evidence", "proof", "definition") if name in kind), "other")
        if "lean" in kind or "formal" in kind:
            category = "lean4"
        categories[category].append(pill["id"])
    for claim in claims:
        if claim not in categories["claim"]:
            categories["claim"].append(claim)
    lean_receipts = meta.get("lean_receipts") or []
    if not isinstance(lean_receipts, list):
        lean_receipts = []
    return {
        "schema_version": "paper-pill/1.0", "id": f"tp:paper/{paper_id}", "paper_id": paper_id,
        "paper_uuid": str(meta["paper_uuid"]), "title": str(meta.get("original_title") or meta.get("title") or paper.stem),
        "source": {"path": str(paper), "sha256": paper_hash},
        "state": {"review": "CKG_PROCESSED", "canon": "NOT_INFERRED", "proof": "NOT_INFERRED"},
        "relations": categories, "linked_pills": pills,
        "declared_lean_receipts": lean_receipts,
        "unresolved": {"evidence": not categories["evidence"], "proof": not categories["proof"],
                       "lean4": not categories["lean4"] and not lean_receipts},
        "processing_receipt": {"companion_sha256": sha256(companion.read_bytes())},
    }


MATH_RE = re.compile(r"\$([^$\n]+)\$|\\\((.+?)\\\)|\\\[(.+?)\\\]|(?<!\w)([A-ZχΦ]\s*=\s*[^\n,.;]{2,100})")
MATH_SYMBOL_RE = re.compile(r"[χΦψΨλΛ∑∫∂∇∞≈≠≤≥↔→∘∀∃⊢⊨]")


def math_pills(paper_id: str, paper_text: str, source_hash: str, ckg: dict) -> list[dict]:
    """Discover source notation and create a separate translation obligation."""
    found: dict[str, dict] = {}
    fenced = False
    for line_no, line in enumerate(paper_text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if fenced or line.lstrip().startswith("<!--"):
            continue
        for match in MATH_RE.finditer(line):
            expression = next(value for value in match.groups() if value is not None).strip()
            if not expression or expression.isdigit():
                continue
            key = expression.casefold()
            entry = found.setdefault(key, {"expression": expression, "occurrences": []})
            entry["occurrences"].append({"line": line_no, "column": match.start() + 1, "source_excerpt": line.strip()[:350]})
        for match in MATH_SYMBOL_RE.finditer(line):
            if any(span.start() <= match.start() < span.end() for span in MATH_RE.finditer(line)):
                continue
            expression = match.group(0)
            entry = found.setdefault(expression, {"expression": expression, "occurrences": []})
            entry["occurrences"].append({"line": line_no, "column": match.start() + 1, "source_excerpt": line.strip()[:350]})
    output = []
    for entry in found.values():
        expr = entry["expression"]
        seed = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{paper_id}:{expr}"))
        notation_id = f"tp:math-notation/{seed}"
        translation_id = f"tp:math-translation/{seed}"
        background = [d for d in ckg.get("definitions", []) if expr in d.get("term", "") or d.get("term", "") in expr]
        common = {"paper_id": paper_id, "paper_sha256": source_hash, "expression": expr,
                  "source_occurrences": entry["occurrences"], "review_status": "REVIEW_REQUIRED"}
        output.append({"schema_version": "math-notation-pill/1.0", "id": notation_id, "type": "math_notation", **common,
                       "background": {"paper_context": entry["occurrences"][0]["source_excerpt"],
                                      "ckg_candidate_definitions": background, "verified_definition": None},
                       "translation_id": translation_id})
        output.append({"schema_version": "math-translation-pill/1.0", "id": translation_id, "type": "math_translation", **common,
                       "notation_id": notation_id,
                       "system_pill_id": "tp:system/math-translation-layer",
                       "mtl_layers": {
                           "provenance": {"paper_id": paper_id, "paper_sha256": source_hash, "source_span": entry["occurrences"][0], "known_equation": None, "symbol_ambiguities": []},
                           "symbolic": {"exact_source_expression": expr, "normalized_display": None},
                           "word_for_word": {"text": None, "symbol_glossary": {}, "grouping_preserved": None},
                           "spoken": {"text": None, "tts_reviewed": False},
                           "analogy": {"text": None, "where_it_breaks": None},
                       },
                       "translation": {"plain_language": None, "variables": [], "domain": None, "assumptions": [],
                                       "derivation": None, "physical_interpretation": None, "theological_interpretation": None,
                                       "bridge_boundary": None, "test_or_defeat_condition": None},
                       "status_note": "Translation is owed; CKG background and symbol matching do not fill or prove it."})
    return output


def ckg_analysis(companion: Path, paper_text: str, meta: dict) -> dict:
    """One compartment for CKG output; none is admitted as paper fact."""
    text = companion.read_text(encoding="utf-8-sig")
    review = text.split("<!-- ===== ORIGINAL ARTICLE BELOW", 1)[0]
    def section(label: str) -> str:
        match = re.search(r"^###\s+" + re.escape(label) + r"\s*$\n(.*?)(?=^#{2,3}\s|\Z)", review, re.M | re.S | re.I)
        return match.group(1).strip() if match else ""
    predicates = []
    for line in section("Extracted Truth Predicates").splitlines():
        cells = [v.strip() for v in line.strip().strip("|").split("|")]
        if len(cells) >= 6 and re.fullmatch(r"P\d+", cells[0]):
            predicates.append(dict(zip(("label", "proposition", "source_role", "modality", "formal_form", "claimed_warrant"), cells[:6])))
    arguments = []
    for line in section("Primary argument").splitlines():
        match = re.match(r"^\d+\.\s+(.+)", line)
        if match:
            arguments.append(match.group(1))
    hidden = []
    for line in section("Hidden premises").splitlines():
        cells = [v.strip() for v in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and re.search(r"-HP\d+", cells[0]):
            hidden.append(dict(zip(("id", "premise", "required_by", "if_false", "blast_radius"), cells[:5])))
    definitions = []
    match = re.search(r"^## Definitions\s*$\n(.*?)(?=^##\s|\Z)", review, re.M | re.S)
    for line in (match.group(1) if match else "").splitlines():
        cells = [v.strip() for v in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[0] not in ("Term", "---") and not cells[0].startswith("-"):
            definitions.append(dict(zip(("term", "proposed_definition", "domain", "first_used_in"), cells[:4])))
    # A lexical scan is discovery only. It cannot establish a shared mechanism.
    physics_terms = {"general relativity": "GR", "quantum mechanics": "QM", "thermodynamic": "thermodynamics",
                     "landauer": "Landauer principle", "schrödinger": "Schrodinger equation", "einstein": "Einstein gravity"}
    lines = paper_text.splitlines()
    physics_spans = [{"line": n, "term": label, "text": line.strip()[:300]}
                     for n, line in enumerate(lines, 1) for term, label in physics_terms.items() if term in line.lower()]
    bridge_text = section("Argument strengthening")
    isomorphism = {"status": "REVIEW_REQUIRED", "kind": "CANDIDATE_STRUCTURAL_MAPPING",
                   "physics_source_spans": physics_spans[:30], "ckg_bridge_excerpt": bridge_text[:1200] or None,
                   "mapping": None, "invariant": None, "failure_case": None,
                   "rule": "Shared wording or a claimed parallel is not a demonstrated physical isomorphism."}
    # CKG versions vary. Extract sections by heading where present; leave an
    # explicit gap rather than manufacture a prediction, objection, or proof.
    review_sections = {}
    for match in re.finditer(r"^#{2,3}\s+([^\n]+)\n(.*?)(?=^#{2,3}\s|\Z)", review, re.M | re.S):
        review_sections[match.group(1).strip()] = match.group(2).strip()
    def relevant(*terms: str) -> list[dict]:
        return [{"heading": heading, "excerpt": body[:2000], "status": "CKG_EXTRACTED_UNREVIEWED"}
                for heading, body in review_sections.items() if body and any(term in heading.lower() for term in terms)]
    return {
        "status": "CKG_EXTRACTED_UNREVIEWED", "source": "CKG_COMPANION_RECEIPT_ONLY",
        "source_sha256": sha256(companion.read_bytes()),
        "summary": {"one_sentence_finding": meta.get("one_sentence_finding"), "governing_question": meta.get("governing_question"),
                    "score_total": meta.get("score_total"), "score_ceiling": meta.get("score_ceiling"),
                    "score_class": meta.get("score_class"), "build_next": meta.get("build_next")},
        "truth_predicates": predicates, "arguments": arguments, "hidden_premises": hidden,
        "definitions": definitions, "physics_isomorphism_scan": isomorphism,
        "evidence_and_support": relevant("evidence", "support"),
        "objections_and_counterexamples": relevant("objection", "counterexample", "survival"),
        "bridge_boundaries": relevant("bridge", "mapping"),
        "predictions_and_kill_conditions": relevant("prediction", "falsifiab", "kill condition", "defeat boundary"),
        "open_proof_obligations": relevant("proof obligation", "formal", "lean", "open problem", "argument strengthening"),
        "unavailable_sections": [name for name, terms in {
            "evidence_and_support": ("evidence", "support"),
            "objections_and_counterexamples": ("objection", "counterexample", "survival"),
            "bridge_boundaries": ("bridge", "mapping"),
            "predictions_and_kill_conditions": ("prediction", "falsifiab", "kill condition", "defeat boundary"),
            "open_proof_obligations": ("proof obligation", "formal", "lean", "open problem", "argument strengthening"),
        }.items() if not relevant(*terms)],
    }


def _embed_pills_jsonld(anchor: dict[str, Any], linked_pills: list[dict], math_nodes: list[dict]) -> str:
    """Build a JSON-LD script block embedding the paper pill and linked pills."""
    payload = {
        "@context": ["https://schema.org", "https://faiththruphysics.com/vocab/context.jsonld"],
        "@graph": [
            {"@type": "FaithThroughPhysicsPaperPill", "pill": anchor},
            *linked_pills,
            *math_nodes,
        ],
    }
    return f'<script type="application/ld+json">\n{json.dumps(payload, indent=2, ensure_ascii=False)}\n</script>'


def _build_html(markdown_text: str, anchor: dict[str, Any], linked_pills: list[dict], math_nodes: list[dict]) -> str:
    """Render Markdown to HTML and embed pill graph as JSON-LD."""
    body_html = md_to_html(markdown_text, extensions=["toc", "fenced_code"])
    jsonld = _embed_pills_jsonld(anchor, linked_pills, math_nodes)
    title = anchor.get("title", "Paper View")
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        '<meta charset="UTF-8">\n'
        f"<title>{title}</title>\n"
        f"{jsonld}\n"
        "</head>\n<body>\n"
        f"{body_html}\n"
        "</body>\n</html>\n"
    )


def render(companion: Path, paper: Path, out_dir: Path, root: Path = ROOT) -> dict:
    meta = frontmatter(companion)
    paper_id = str(meta.get("paper_id") or "").strip()
    paper_uuid = str(meta.get("paper_uuid") or "").strip()
    expected = str(meta.get("source_sha256") or meta.get("source_hash") or "").removeprefix("sha256:").lower()
    claim_ids = meta.get("claim_ids") or []
    if not paper_id or not paper_uuid or not re.fullmatch(r"[0-9a-f]{64}", expected) or not isinstance(claim_ids, list):
        raise ValueError("INSUFFICIENT_SOURCE: paper ID, UUID, source hash, or claim ID list missing")
    raw = paper.read_bytes()
    actual = sha256(raw)
    if actual != expected:
        raise ValueError(f"INSUFFICIENT_SOURCE: original paper hash mismatch (expected {expected}, got {actual})")
    source = raw.decode("utf-8-sig")
    annotated, glyphs = glyph_prose(source)
    pills = linked_pills(root, paper_id, paper_uuid, claim_ids, actual)
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9_-]+", "-", paper_id.lower()).strip("-")
    md = out_dir / f"{slug}.paper.md"
    html = out_dir / f"{slug}.paper.html"
    receipt = out_dir / f"{slug}.receipt.json"
    pill_path = out_dir / f"{slug}.paper.pill.yaml"
    anchor = paper_pill(meta, paper, actual, companion, pills)
    anchor["ckg_analysis"] = ckg_analysis(companion, source, meta)
    math_nodes = math_pills(paper_id, source, actual, anchor["ckg_analysis"])
    math_dir = out_dir / "math"
    math_dir.mkdir(parents=True, exist_ok=True)
    for node in math_nodes:
        node_path = math_dir / (node["id"].split("/")[-1] + (".notation" if node["type"] == "math_notation" else ".translation") + ".pill.yaml")
        node_path.write_text(yaml.safe_dump(node, sort_keys=False, allow_unicode=True), encoding="utf-8")
        anchor["relations"][node["type"]].append(node["id"])
    pill_lines = [f"- `{p['id']}` · {p['type']} · {p['status']} · `{p['path']}`" for p in pills]
    for claim_id in anchor["relations"]["claim"]:
        if not any(p["id"] == claim_id for p in pills):
            pill_lines.append(f"- `{claim_id}` · declared claim ID · NODE_NOT_LINKED")
    pill_lines.extend(f"- `{node['id']}` · {node['type']} · REVIEW_REQUIRED" for node in math_nodes)
    view = (
        f"---\npaper_id: {json.dumps(paper_id)}\npaper_uuid: {json.dumps(paper_uuid)}\n"
        f"source_sha256: {actual}\npaper_pill: {pill_path.name}\nview_status: CANDIDATE_PROJECTION\n"
        f"ckg_processed: true\n---\n\n"
        f"{annotated.rstrip()}\n\n---\n\n## Linked pills\n\n"
        + ("\n".join(pill_lines) if pill_lines else "No pills are linked by a verified paper or claim ID yet.")
        + "\n"
    )
    record = {"paper_id": paper_id, "paper_uuid": paper_uuid, "paper_path": str(paper), "paper_sha256": actual,
              "companion_path": str(companion), "companion_sha256": sha256(companion.read_bytes()),
              "processing_state": "CKG_PROCESSED", "admission_state": "NOT_INFERRED",
              "projection_path": str(md), "projection_sha256": sha256(view.encode("utf-8")),
              "linked_pills": pills, "glyph_events": glyphs}
    md.write_text(view, encoding="utf-8")
    html.write_text(_build_html(view, anchor, pills, math_nodes), encoding="utf-8")
    pill_path.write_text(yaml.safe_dump(anchor, sort_keys=False, allow_unicode=True), encoding="utf-8")
    record["projection_html_path"] = str(html)
    record["projection_html_sha256"] = sha256(html.read_bytes())
    receipt.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"paper_view": str(md), "paper_html": str(html), "paper_pill": str(pill_path), "receipt": str(receipt), "linked_pills": len(pills), "math_pills": len(math_nodes), "glyph_events": len(glyphs)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--companion", type=Path, required=True)
    parser.add_argument("--paper", type=Path, required=True, help="Original paper whose bytes match the CKG source hash")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "mothership" / "paper_views")
    args = parser.parse_args()
    try:
        print(json.dumps(render(args.companion, args.paper, args.output_dir), indent=2))
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
