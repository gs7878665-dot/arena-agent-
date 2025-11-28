# For demo/kaggle: canned search results mapping
CANNED = {
  "carbon capture small industries": [
    {"url":"examples/predownloaded_pages/carbon_capture/page1.html","snippet":"A review of carbon capture methods...","domain":"example.edu","date":"2024-10-01"},
    {"url":"examples/predownloaded_pages/carbon_capture/page2.html","snippet":"Industry report on capture tech","domain":"industry.org","date":"2025-01-15"}
  ],
  "ai policy": [
    {"url":"examples/predownloaded_pages/ai_policy/page1.html","snippet":"Policy think tank brief...","domain":"thinktank.org","date":"2025-02-10"}
  ]
}

def search(query, top_n=3, mode="canned"):
    if mode == "canned":
        return CANNED.get(query.lower(), [])[:top_n]
    # For live mode: implement API call to Google Programmable Search / SerpAPI
    return []
