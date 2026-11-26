import re
from typing import List, Set

STOPWORDS: Set[str] = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being", "am",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "as", "into",
    "and", "or", "but", "if", "then", "than", "that", "this", "these", "those",
    "it", "its", "they", "their", "them", "he", "she", "we", "you", "your",
    "has", "have", "had", "do", "does", "did", "can", "could", "will", "would",
    "should", "may", "might", "must", "shall", "such", "there", "here", "when",
    "where", "which", "who", "what", "how", "why", "also", "more", "most", "some",
    "any", "all", "per", "via", "under", "over", "about", "after", "before",
}

NEGATION_WORDS: Set[str] = {
    "not", "no", "never", "none", "neither", "nor", "without", "prohibited",
    "forbidden", "excluded", "ineligible", "cannot", "can't", "won't", "don't",
    "doesn't", "didn't", "isn't", "aren't", "zero",
}

NUMBER_WORD_MAP = {
    "zero": "0", "none": "0", "one": "1", "two": "2", "three": "3",
    "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
    "nine": "9", "ten": "10",
}

_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_WORD_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9\.]*")
# Captures numbers, currency values, percentages, years, version identifiers
_NUMERIC_ANCHOR_RE = re.compile(r"(?:\$|€|£)?\d+(?:[\.,]\d+)?%?")


def split_claims(text: str) -> List[str]:
    """Splits text into normalized atomic factual statements."""
    raw_parts = _SENTENCE_RE.split(text.strip())
    claims: List[str] = []
    for part in raw_parts:
        clean = part.strip(" -*\t")
        if len(clean) < 6:
            continue
        lower = clean.lower()
        # Filter conversational openers that carry no factual assertion
        if lower in {"sure.", "certainly.", "here is the answer:", "here are the details:"}:
            continue
        claims.append(clean)
    return claims if claims else ([text.strip()] if text.strip() else [])


def tokenize_content_words(text: str) -> List[str]:
    """Extracts lowercased domain/content tokens excluding stopwords (splitting hyphenated compounds cleanly)."""
    tokens = [w.lower().strip(".,;:!?()[]{}\"'") for w in _WORD_RE.findall(text)]
    return [t for t in tokens if len(t) > 1 and t not in STOPWORDS]


def extract_bigrams(tokens: List[str]) -> Set[str]:
    return {f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)}


def extract_numeric_anchors(text: str) -> Set[str]:
    """Extracts normalized numerical/monetary/percentage anchors and number-words for contradiction checks."""
    anchors: Set[str] = set()
    for match in _NUMERIC_ANCHOR_RE.findall(text):
        normalized = match.lstrip("$€£").rstrip(".,%").replace(",", "")
        if normalized:
            anchors.add(normalized)
    for word in _WORD_RE.findall(text.lower()):
        if word in NUMBER_WORD_MAP:
            anchors.add(NUMBER_WORD_MAP[word])
    return anchors


def has_negation(text: str) -> bool:
    tokens = {w.lower().strip(".,;:!?") for w in _WORD_RE.findall(text)}
    return bool(tokens & NEGATION_WORDS)


def is_abstention(text: str) -> bool:
    lower = text.lower()
    abstention_phrases = [
        "not mentioned in the provided context",
        "not provided in the context",
        "cannot answer based on",
        "insufficient information",
        "context does not contain",
        "no information provided",
        "unable to determine from the context",
    ]
    return any(p in lower for p in abstention_phrases)
