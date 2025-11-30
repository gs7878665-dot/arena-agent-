# -*- coding: utf-8 -*-
# src/tools/gemini_tool.py
# Simple wrapper to call a Google Generative Language endpoint (Gemini)
# It expects GEMINI_ENDPOINT (full URL, may include ?key=APIKEY) in environment.

import os
import requests
import json
from typing import Optional

def ask_gemini(prompt: str, max_tokens: int = 300, temperature: float = 0.2, timeout: int = 30) -> str:
    """
    Ask Gemini (Generative Language API) for text. Uses GEMINI_ENDPOINT env var.
    GEMINI_ENDPOINT should be a full URL (e.g. https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5:generateContent?key=YOUR_KEY)
    The function tries to handle a few common response shapes.
    """
    endpoint = os.getenv("GEMINI_ENDPOINT")
    if not endpoint:
        raise RuntimeError("GEMINI_ENDPOINT environment variable not set.")

    headers = {"Content-Type": "application/json"}
    # Basic payload shape; some Google endpoints expect "prompt" / "messages" / etc.
    payload = {
        "prompt": {"text": prompt},
        "temperature": temperature,
        "maxOutputTokens": max_tokens
    }

    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=timeout)
    except Exception as e:
        raise RuntimeError(f"HTTP request failed: {e}")

    if resp.status_code != 200:
        # show helpful debug information
        raise RuntimeError(f"Gemini request failed: {resp.status_code} {resp.text}")

    try:
        data = resp.json()
    except Exception:
        return resp.text

    # Try multiple possible response shapes:
    # 1) { "candidates": [ { "content": "..."} , ... ] }
    if isinstance(data, dict):
        # common 'candidates' shape
        if "candidates" in data and isinstance(data["candidates"], list) and data["candidates"]:
            first = data["candidates"][0]
            # content may be text or dict
            if isinstance(first, dict):
                for k in ("content","output","text","message"):
                    if k in first and first[k]:
                        return first[k] if isinstance(first[k], str) else json.dumps(first[k], ensure_ascii=False)
            return json.dumps(first, ensure_ascii=False)

        # some endpoints return 'output' with 'content' list of spans
        if "output" in data:
            out = data["output"]
            if isinstance(out, dict) and "content" in out:
                content = out["content"]
                if isinstance(content, list):
                    parts = []
                    for p in content:
                        if isinstance(p, dict) and "text" in p:
                            parts.append(p["text"])
                        elif isinstance(p, str):
                            parts.append(p)
                    if parts:
                        return "\n".join(parts)
                elif isinstance(content, str):
                    return content

        # fallback: maybe there is a top-level 'text' or 'response' field
        for k in ("text","response","message"):
            if k in data and data[k]:
                return data[k] if isinstance(data[k], str) else json.dumps(data[k], ensure_ascii=False)

    # last fallback: return full JSON
    return json.dumps(data, indent=2, ensure_ascii=False)
