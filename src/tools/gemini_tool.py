
import os, json, requests
from typing import Optional

def _get_config():
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")
    return api_key, model

def _call_gemini(model: str, api_key: str, payload: dict, timeout: int = 30) -> dict:
    url = f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    r = requests.post(url, json=payload, headers=headers, timeout=timeout)
    try:
        data = r.json()
    except Exception:
        r.raise_for_status()
    if r.status_code < 200 or r.status_code >= 300:
        # raise detailed runtime error for debugging
        raise RuntimeError(f"Gemini request failed: {r.status_code} {r.text}")
    return data

def ask_gemini(prompt: str, max_tokens: int = 300, temperature: float = 0.0) -> str:
    """
    Ask Gemini to generate a textual answer. Returns text (string).
    """
    api_key, model = _get_config()
    # payload format compatible with the generateContent method
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        # model-specific options may vary; keep minimal for compatibility
    }
    # call
    out = _call_gemini(model, api_key, payload)
    # parse candidate text(s)
    try:
        candidates = out.get("candidates", [])
        if not candidates:
            # some responses include 'output' or different shapes; try to extract best guess
            if "content" in out:
                # maybe single content
                parts = out["content"].get("parts", [])
                return " ".join(p.get("text","") for p in parts).strip()
            return json.dumps(out)
        # join candidate parts into string
        text = []
        for c in candidates:
            cont = c.get("content", {})
            parts = cont.get("parts", [])
            for p in parts:
                text.append(p.get("text",""))
            # use only first candidate by default
            break
        return "\n".join([t for t in text if t]).strip()
    except Exception:
        return json.dumps(out)
