#!/usr/bin/env python3
"""Interject Theophysics glyphs at the start of sentences.

Reads a Markdown/text/HTML file, splits it into sentences, detects which
glyphs apply to each sentence, and prepends the glyph string.

USAGE
    python glyph_interjector.py INPUT.md
    python glyph_interjector.py INPUT.md --format html --output out.html
    python glyph_interjector.py INPUT.md --density 0.5
    python glyph_interjector.py INPUT.md --format html --glyphs-base-url ../svg/

OUTPUT MODES
    unicode   (default) prepend glyphs as Unicode characters.
    html      wrap in a basic HTML shell and use <img> tags for glyphs.

The glyph map is extensible: add a concept, a Unicode fallback, an SVG/PNG
file name, and the keywords that trigger it. If the image file is missing the
Unicode fallback is used.
"""

from __future__ import annotations

import argparse
import html
import random
import re
import sys
from pathlib import Path
from typing import Iterable

# Windows consoles default to cp1252; the glyphs are Unicode.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


# ---------------------------------------------------------------------------
# Glyph catalogue
# ---------------------------------------------------------------------------
GLYPHS: list[dict] = [
    {"name": "canonical",     "char": "◆", "file": "canonical.svg",     "keys": ["canonical", "canon", "locked", "source of truth"]},
    {"name": "draft",         "char": "◇", "file": "draft.svg",         "keys": ["draft", "working", "tentative", "proposed"]},
    {"name": "claim",         "char": "❖", "file": "claim.svg",         "keys": ["claim", "proposition", "assert", "argues", "argument", "hypothesis", "contends"]},
    {"name": "proof",         "char": "⟐", "file": "proof.svg",         "keys": ["proof", "prove", "derive", "derivation", "theorem", "lemma", "qed"]},
    {"name": "equation",      "char": "∫", "file": "equation.svg",      "keys": ["equation", "formula", "math", "mathematical", "χ", "∭", "∫", "="]},
    {"name": "variable",      "char": "χ", "file": "variable.svg",      "keys": ["variable", "symbol", "slot", "field variable"]},
    {"name": "definition",    "char": "≔", "file": "definition.svg",    "keys": ["definition", "define", "is defined as", "means", "≔"]},
    {"name": "invariant",     "char": "⟲", "file": "invariant.svg",     "keys": ["invariant", "conserved", "conservation", "preserved"]},
    {"name": "broken-symmetry","char": "⊘", "file": "broken-symmetry.svg","keys": ["broken symmetry", "symmetry breaking", "broken invariance"]},
    {"name": "grace",         "char": "✦", "file": "grace.svg",         "keys": ["grace"]},
    {"name": "sin",           "char": "⬒", "file": "sin.svg",           "keys": [" sin", "sinner", "sinfulness"]},
    {"name": "truth",         "char": "☉", "file": "truth.svg",         "keys": ["truth", "true", "veridical"]},
    {"name": "deception",     "char": "◒", "file": "deception.svg",     "keys": ["deception", "deceive", "lie", "false", "falsity"]},
    {"name": "justice",       "char": "⚖", "file": "justice.svg",       "keys": ["justice", "just", "ledger"]},
    {"name": "mercy",         "char": "♡", "file": "mercy.svg",         "keys": ["mercy", "merciful", "repair"]},
    {"name": "cross",         "char": "✝", "file": "cross.svg",         "keys": ["cross", "crucifixion", "atoning"]},
    {"name": "resurrection",  "char": "⟡", "file": "resurrection.svg",  "keys": ["resurrection", "raised", "restored phase"]},  # avoid matching plain 'restored'
    {"name": "faith",         "char": "⟠", "file": "faith.svg",         "keys": ["faith", "belief", "trust"]},
    {"name": "doubt",         "char": "◌", "file": "doubt.svg",         "keys": ["doubt", "uncertainty", "skeptic"]},
    {"name": "logos",         "char": "λ", "file": "logos.svg",         "keys": ["logos", "ordering word", "word of god"]},
    {"name": "coherence",     "char": "✺", "file": "coherence.svg",     "keys": ["coherence", "coherent", "integrated"]},
    {"name": "decoherence",   "char": "✣", "file": "decoherence.svg",   "keys": ["decoherence", "decoherent", "fraying"]},
    {"name": "source-term",   "char": "⇥", "file": "source-term.svg",   "keys": ["source term", "beyond-frame", "external source"]},
    {"name": "kill-condition","char": "⛔", "file": "kill-condition.svg","keys": ["kill condition", "falsifi", "break condition", "refutation"]},
    {"name": "vault",         "char": "🔒", "file": "vault.svg",         "keys": ["vault", "archive", "repository"]},
]

# Abbreviations we do NOT want to treat as sentence endings.
ABBREVS = {
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc",
    "eg", "ie", "viz", "cf", "et", "al", "vol", "vols", "fig", "figs",
    "no", "nos", "pp", "pg", "p", "ch", "chap", "sec", "eq", "eqs",
    "th", "rd", "nd", "inc", "ltd", "jr", "sr", "apt", "dept", "univ",
    "mr.", "mrs.", "ms.", "dr.", "prof.", "sr.", "jr.", "st.", "vs.", "etc.",
    "e.g.", "i.e.", "viz.", "cf.", "et al.", "vol.", "vols.", "fig.", "figs.",
    "no.", "nos.", "pp.", "pg.", "p.", "ch.", "chap.", "sec.", "eq.", "eqs.",
    "a.m.", "p.m.", "e.g", "i.e", "et al",
}


# ---------------------------------------------------------------------------
# Sentence splitting
# ---------------------------------------------------------------------------
def _sentences(text: str) -> Iterable[tuple[int, int, str]]:
    """Yield (start, end, sentence) triples for ``text``.

    Splits on . ! ? when they are not part of a known abbreviation or decimal.
    """
    # Protect decimal numbers like "3.14" and ellipsis "..."
    protected = re.sub(r"(\d)\.(\d)", r"\1<DECIMAL>\2", text)
    protected = re.sub(r"\.\.+", lambda m: m.group(0).replace(".", "<DOT>"), protected)

    pattern = re.compile(r'([.!?])(\s+|\")')
    pos = 0
    for m in pattern.finditer(protected):
        end = m.end()
        # Check abbreviation before the punctuation.
        before = protected[:m.start(1)].rstrip()
        last_word = before.split()[-1] if before.split() else ""
        last_word_lower = re.sub(r"[^a-zA-Z.]", "", last_word).lower()
        if last_word_lower in ABBREVS:
            continue
        # Extract sentence from original text.
        sentence = text[pos:end]
        yield pos, end, sentence
        pos = end

    if pos < len(text):
        yield pos, len(text), text[pos:]


# ---------------------------------------------------------------------------
# Glyph detection
# ---------------------------------------------------------------------------
def _detect_glyphs(sentence: str) -> list[dict]:
    """Return the glyphs that apply to ``sentence`` (order = catalogue order)."""
    lowered = sentence.lower()
    found: list[dict] = []
    seen = set()
    for g in GLYPHS:
        if g["name"] in seen:
            continue
        for key in g["keys"]:
            key_lower = key.lower().strip()
            if " " in key_lower:
                # Multi-word phrases: exact substring match.
                if key_lower in lowered:
                    found.append(g)
                    seen.add(g["name"])
                    break
            elif any(c.isalpha() for c in key_lower):
                # Single words: avoid matching inside larger words.
                if re.search(r"(?<![a-z])" + re.escape(key_lower) + r"(?![a-z])", lowered):
                    found.append(g)
                    seen.add(g["name"])
                    break
            else:
                # Symbols / non-letter keys: exact character match.
                if key_lower in lowered:
                    found.append(g)
                    seen.add(g["name"])
                    break
    return found


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------
def _glyphs_unicode(glyphs: list[dict]) -> str:
    return "".join(g["char"] for g in glyphs)


def _glyphs_html(glyphs: list[dict], base_url: str, glyphs_dir: Path) -> str:
    parts = []
    for g in glyphs:
        src = None
        for ext in (".svg", ".png"):
            cand = glyphs_dir / (Path(g["file"]).stem + ext)
            if cand.exists():
                src = base_url.rstrip("/") + "/" + cand.name
                break
        if src:
            parts.append(
                f'<img src="{html.escape(src)}" alt="{html.escape(g["name"])}" '
                f'title="{html.escape(g["name"])}" class="glyph" style="height:1em;vertical-align:middle;">'
            )
        else:
            parts.append(f'<span class="glyph" title="{html.escape(g["name"])}">{g["char"]}</span>')
    return "".join(parts)


def _annotate_text(text: str, fmt: str, density: float, base_url: str, glyphs_dir: Path) -> str:
    out = []
    last = 0
    for start, end, sentence in _sentences(text):
        if not sentence.strip():
            out.append(text[last:end])
            last = end
            continue
        glyphs = _detect_glyphs(sentence)
        if density < 1.0 and random.random() > density:
            out.append(text[last:end])
        elif fmt == "unicode":
            marker = _glyphs_unicode(glyphs)
            if marker:
                out.append(text[last:start])
                out.append(marker)
                out.append(" ")
                out.append(text[start:end])
            else:
                out.append(text[last:end])
        elif fmt == "html":
            marker = _glyphs_html(glyphs, base_url, glyphs_dir)
            out.append(text[last:start])
            if marker:
                out.append('<span class="glyph-cluster">')
                out.append(marker)
                out.append('</span> ')
            out.append(text[start:end])
        else:
            out.append(text[last:end])
        last = end
    out.append(text[last:])
    return "".join(out)


def _html_shell(body: str, title: str = "Glyph-Annotated Text") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: Georgia, serif; line-height: 1.6; max-width: 72ch; margin: 2em auto; padding: 0 1em; }}
  .glyph-cluster {{ white-space: nowrap; margin-right: 0.25em; }}
  .glyph {{ height: 1em; vertical-align: middle; }}
</style>
</head>
<body>
{body}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Interject Theophysics glyphs before sentences.")
    parser.add_argument("input", type=Path, help="Input text/Markdown/HTML file")
    parser.add_argument("--output", "-o", type=Path, default=None, help="Output file (default: stdout)")
    parser.add_argument("--format", choices=("unicode", "html"), default="unicode", help="Output format")
    parser.add_argument("--density", type=float, default=1.0, help="Fraction of sentences to annotate (0.0-1.0)")
    parser.add_argument("--glyphs-dir", type=Path, default=None, help="Folder containing SVG/PNG glyphs")
    parser.add_argument("--glyphs-base-url", default="svg", help="Base URL/path for HTML glyph images")
    args = parser.parse_args(argv)

    if args.density < 0.0 or args.density > 1.0:
        raise SystemExit("--density must be between 0.0 and 1.0")

    script_dir = Path(__file__).resolve().parent
    glyphs_dir = args.glyphs_dir or (script_dir / "svg")

    text = args.input.read_text(encoding="utf-8")
    annotated = _annotate_text(text, args.format, args.density, args.glyphs_base_url, glyphs_dir)

    if args.format == "html":
        # If input is already HTML, inject glyphs into text nodes; otherwise wrap.
        if text.lstrip().startswith("<") and "<html" in text.lower():
            output = _inject_into_html(text, args.glyphs_base_url, glyphs_dir, args.density)
        else:
            paragraphs = annotated.split("\n\n")
            body = "\n\n".join(f"<p>{p}</p>" for p in paragraphs if p.strip())
            output = _html_shell(body, title=args.input.stem)
    else:
        output = annotated

    if args.output:
        args.output.write_text(output, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        sys.stdout.write(output)
    return 0


# ---------------------------------------------------------------------------
# HTML-aware injection (only touches text nodes, skips script/style)
# ---------------------------------------------------------------------------
def _inject_into_html(html_text: str, base_url: str, glyphs_dir: Path, density: float) -> str:
    skip_tags = {"script", "style", "head", "title", "meta", "link"}
    tag_re = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?>")
    out: list[str] = []
    pos = 0
    depth = 0
    skip_depth = 0
    tag_stack: list[str] = []

    for m in tag_re.finditer(html_text):
        # Text before this tag.
        before = html_text[pos:m.start()]
        if skip_depth == 0 and before:
            out.append(_annotate_text(before, "html", density, base_url, glyphs_dir))
        else:
            out.append(before)
        out.append(m.group(0))

        closing = m.group(1) == "/"
        tag = m.group(2).lower()
        if closing:
            if tag_stack and tag_stack[-1] == tag:
                tag_stack.pop()
                depth -= 1
                if tag in skip_tags:
                    skip_depth -= 1
        else:
            tag_stack.append(tag)
            depth += 1
            if tag in skip_tags:
                skip_depth += 1
        pos = m.end()

    tail = html_text[pos:]
    if skip_depth == 0 and tail:
        out.append(_annotate_text(tail, "html", density, base_url, glyphs_dir))
    else:
        out.append(tail)
    return "".join(out)


if __name__ == "__main__":
    raise SystemExit(main())
