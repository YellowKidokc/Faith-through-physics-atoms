"""Deterministic paper statistics; no model or theological inference."""
from __future__ import annotations

import re
from collections import Counter
from html.parser import HTMLParser
from statistics import median


class _VisibleHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self.hidden += 1
        elif tag in {"p", "div", "h1", "h2", "h3", "h4", "li", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.parts.append(data)


def visible_text(raw: str, source_name: str) -> str:
    if source_name.lower().endswith((".html", ".htm")):
        parser = _VisibleHTML()
        parser.feed(raw)
        return "".join(parser.parts)
    text = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", raw, flags=re.S)
    text = re.sub(r"```.*?```|~~~.*?~~~", "", text, flags=re.S)
    text = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"^\s{0,3}#{1,6}\s+", "", text, flags=re.M)


def analyze(raw: str, source_name: str) -> dict:
    text = visible_text(raw, source_name)
    words = re.findall(r"\b[\w]+(?:['’\-][\w]+)*\b", text, flags=re.UNICODE)
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if re.search(r"\w", s)]
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if re.search(r"\w", p)]
    letters = [c for c in text if c.isalpha()]
    lengths = [len(re.sub(r"[^\w]", "", w, flags=re.UNICODE)) for w in words]
    lowered = [w.casefold() for w in words]
    counts = Counter(lowered)
    sentence_lengths = [len(re.findall(r"\b[\w]+(?:['’\-][\w]+)*\b", s, flags=re.UNICODE)) for s in sentences]
    paragraph_lengths = [len(re.findall(r"\b[\w]+(?:['’\-][\w]+)*\b", p, flags=re.UNICODE)) for p in paragraphs]
    word_length_distribution = dict(sorted(Counter(min(n, 15) for n in lengths).items()))
    result = {
        "method": "deterministic_visible_text_counts",
        "source_name": source_name,
        "characters_total": len(text),
        "characters_non_whitespace": sum(not c.isspace() for c in text),
        "letters": len(letters),
        "digits": sum(c.isdigit() for c in text),
        "punctuation": sum(not c.isalnum() and not c.isspace() for c in text),
        "lines": len(text.splitlines()),
        "paragraphs": len(paragraphs),
        "sentences_estimated": len(sentences),
        "words": len(words),
        "unique_words": len(counts),
        "vocabulary_ratio": round(len(counts) / len(words), 4) if words else None,
        "average_word_letters": round(sum(lengths) / len(lengths), 2) if lengths else None,
        "median_word_letters": median(lengths) if lengths else None,
        "shortest_word_letters": min(lengths) if lengths else None,
        "longest_word_letters": max(lengths) if lengths else None,
        "word_length_distribution_15_includes_longer": word_length_distribution,
        "average_sentence_words": round(len(words) / len(sentences), 2) if sentences else None,
        "median_sentence_words": median(sentence_lengths) if sentence_lengths else None,
        "shortest_sentence_words": min(sentence_lengths) if sentence_lengths else None,
        "longest_sentence_words": max(sentence_lengths) if sentence_lengths else None,
        "average_paragraph_words": round(len(words) / len(paragraphs), 2) if paragraphs else None,
        "median_paragraph_words": median(paragraph_lengths) if paragraph_lengths else None,
        "shortest_paragraph_words": min(paragraph_lengths) if paragraph_lengths else None,
        "longest_paragraph_words": max(paragraph_lengths) if paragraph_lengths else None,
        "long_words_7_plus": sum(n >= 7 for n in lengths),
        "very_long_words_12_plus": sum(n >= 12 for n in lengths),
        "words_used_once": sum(c == 1 for c in counts.values()),
        "words_repeated": sum(c > 1 for c in counts.values()),
        "reading_time_minutes_at_200_wpm": round(len(words) / 200, 2),
        "questions": text.count("?"),
        "exclamations": text.count("!"),
        "top_words": [{"word": word, "count": count} for word, count in counts.most_common(20)],
        "reading_grade": None,
        "reading_grade_status": "TEXTSTAT_UNAVAILABLE",
    }
    try:
        import textstat
        if words and sentences:
            result["reading_grade"] = {
                "flesch_kincaid": round(textstat.flesch_kincaid_grade(text), 2),
                "gunning_fog": round(textstat.gunning_fog(text), 2),
                "coleman_liau": round(textstat.coleman_liau_index(text), 2),
                "automated_readability": round(textstat.automated_readability_index(text), 2),
                "flesch_reading_ease": round(textstat.flesch_reading_ease(text), 2),
                "smog_index": round(textstat.smog_index(text), 2),
                "dale_chall": round(textstat.dale_chall_readability_score(text), 2),
                "syllables_estimated": textstat.syllable_count(text),
            }
            result["reading_grade_status"] = "ESTIMATED_FROM_FORMULAS"
    except ImportError:
        pass
    return result
