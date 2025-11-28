import re
from textstat import flesch_reading_ease

def split_sentences(text, max_sentences=3):
    s = re.split(r'(?<=[.!?])\s+', text.strip())
    return s[:max_sentences]

def readability_score(text):
    try:
        return flesch_reading_ease(text)
    except Exception:
        return None
