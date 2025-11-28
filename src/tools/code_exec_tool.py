# Minimal safe wrapper that would run isolated scrapers in a sandbox in production.
# For demo we just call the scraper function.
from tools.scraper_tool import fetch_html
from observability.logger import log

def run_scraper(url):
    # In production: run inside container with resource limits
    log({"event":"code_exec_run","url":url})
    return fetch_html(url)
