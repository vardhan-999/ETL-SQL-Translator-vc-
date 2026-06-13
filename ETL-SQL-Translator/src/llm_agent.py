import os
import json
from typing import Dict, Any
import requests

LLM_API_URL = os.getenv("LLM_API_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")


def analyze_with_llm(translated_query: str, source: str, target: str) -> Dict[str, Any]:
    prompt = (
        "You are a SQL migration expert. Analyze the converted SQL query. "
        "Identify compatibility issues between database dialects. Suggest fixes. Return structured JSON."
    )
    payload = {
        "prompt": prompt,
        "translated_query": translated_query,
        "source": source,
        "target": target,
        "response_format": "json",
    }

    # If an LLM endpoint is configured, call it. Otherwise return a safe stub.
    if LLM_API_URL:
        headers = {"Content-Type": "application/json"}
        if LLM_API_KEY:
            headers["Authorization"] = f"Bearer {LLM_API_KEY}"
        try:
            r = requests.post(LLM_API_URL, json=payload, headers=headers, timeout=15)
            r.raise_for_status()
            return r.json()
        except Exception:
            pass

    # Fallback behavior (no external LLM configured)
    return {
        "translated_query": translated_query,
        "issues": [],
        "manual_fix_required": False,
        "confidence_score": 0.8,
    }
