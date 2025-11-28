import requests
from bs4 import BeautifulSoup
from pathlib import Path
from observability.logger import log
from config import CANONICAL_USER_AGENT

def fetch_html(url, timeout=8):
    log({"event":"fetch_start","url":url})
    try:
        if Path(url).exists():
            # local canned file
            html = Path(url).read_text(encoding="utf8")
            log({"event":"fetch_local","url":url})
            return html
        headers = {"User-Agent": CANONICAL_USER_AGENT}
        r = requests.get(url, timeout=timeout, headers=headers)
        r.raise_for_status()
        log({"event":"fetch_success","url":url,"status":r.status_code})
        return r.text
    except Exception as e:
        log({"event":"fetch_error","url":url,"error":str(e)})
        return None

def extract_basic(html):
    soup = BeautifulSoup(html or "", "lxml")
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    date = ""
    for tag in soup.find_all(["time"]):
        if tag.get("datetime"):
            date = tag.get("datetime"); break
    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    text = "\n\n".join(paragraphs)
    # limit size to keep things reasonable
    return {"title": title, "date": date, "text": text[:20000]}
