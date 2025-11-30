# src/utils/text_utils.py
"""
Lightweight readability utilities (dependency-free).
Provides:
- flesch_reading_ease(text) -> float
- readability_score(text) -> dict

This uses a simple syllable heuristic (vowel-group counting) and
sentence splitting by punctuation. Good enough for demo/evaluation.
"""

import re
from typing import Dict

_SENTENCE_SPLIT_RE = re.compile(r'[.!?]+')
_WORD_RE = re.compile(r"[a-zA-Z']+")
_VOWEL_GROUPS = re.compile(r'[aeiouyAEIOUY]+')

def _count_sentences(text: str) -> int:
    parts = [p.strip() for p in _SENTENCE_SPLIT_RE.split(text) if p.strip()]
    return max(1, len(parts))

def _count_words(text: str) -> int:
    return max(0, len(_WORD_RE.findall(text)))

def _count_syllables_word(word: str) -> int:
    w = word.lower().strip()
    if len(w) <= 3:
        return 1
    # count vowel groups as heuristic for syllables
    groups = _VOWEL_GROUPS.findall(w)
    syll = len(groups)
    # adjust simple edge cases
    if w.endswith("e"):
        # silent e heuristic: subtract 1 if more than 1
        if syll > 1:
            syll -= 1
    if syll == 0:
        syll = 1
    return syll

def _count_syllables(text: str) -> int:
    words = _WORD_RE.findall(text)
    total = 0
    for w in words:
        total += _count_syllables_word(w)
    return max(1, total)

def flesch_reading_ease(text: str) -> float:
    """
    Approximate Flesch Reading Ease:
    206.835 - 1.015*(words/sentences) - 84.6*(syllables/words)
    Higher is easier (max ~100). Returns float.
    """
    if not text or not text.strip():
        return 0.0
    sentences = _count_sentences(text)
    words = _count_words(text)
    syllables = _count_syllables(text)
    if words == 0:
        return 0.0
    asl = words / sentences  # average sentence length
    asw = syllables / words  # avg syllables per word
    score = 206.835 - 1.015 * asl - 84.6 * asw
    # clamp to reasonable range
    return round(max(-10.0, min(120.0, score)), 2)

def readability_score(text: str) -> Dict[str, float]:
    """
    Returns a dict with a few lightweight metrics:
      - flesch_reading_ease
      - words
      - sentences
      - syllables
    """
    sentences = _count_sentences(text)
    words = _count_words(text)
    syllables = _count_syllables(text)
    fre = flesch_reading_ease(text)
    return {
        "flesch_reading_ease": fre,
        "words": words,
        "sentences": sentences,
        "syllables": syllables
    }
