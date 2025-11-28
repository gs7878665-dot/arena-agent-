from tools.scraper_tool import extract_basic
from uuid import uuid4
from observability.logger import log

def extract_from_fetch(fetch_obj):
    html = fetch_obj.get("html")
    if not html:
        return None
    extracted = extract_basic(html)
    text = extracted.get("text","")
    # candidate facts: first 3 sentences
    sentences = text.split(".")
    facts = [s.strip() for s in sentences[:3] if s.strip()]
    record = {
        "source_id": str(uuid4()),
        "url": fetch_obj.get("url"),
        "domain": fetch_obj.get("domain"),
        "date": fetch_obj.get("date"),
        "title": extracted.get("title"),
        "facts": facts,
        "raw_excerpt": extracted.get("text")[:2000]
    }
    log({"event":"extractor_extracted","url":fetch_obj.get("url"), "source_id": record["source_id"]})
    return record
