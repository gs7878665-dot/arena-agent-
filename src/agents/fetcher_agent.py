import concurrent.futures
from tools.google_search_tool import search
from tools.code_exec_tool import run_scraper
from observability.logger import log
from config import PARALLEL_WORKERS, FETCH_TOP_N

def fetch_for_query(query, mode="canned", top_n=FETCH_TOP_N):
    results = search(query, top_n=top_n, mode=mode)
    fetches = []
    for r in results:
        url = r["url"]
        html = run_scraper(url)
        fetches.append({
            "url": url,
            "snippet": r.get("snippet"),
            "domain": r.get("domain"),
            "date": r.get("date"),
            "html": html
        })
        log({"event":"fetcher_fetched","url":url})
    return fetches

def parallel_fetch(queries, mode="canned"):
    all = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=PARALLEL_WORKERS) as ex:
        futures = [ex.submit(fetch_for_query, q, mode) for q in queries]
        for fut in concurrent.futures.as_completed(futures):
            try:
                all.extend(fut.result())
            except Exception as e:
                log({"event":"fetcher_error","error":str(e)})
    return all
