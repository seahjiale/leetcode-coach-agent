"""
Client for querying the Foundry IQ knowledge base (via Azure AI Search's
agentic retrieval REST API) to ground hints in our DSA pattern notes.
"""
import os
import requests

API_VERSION = "2026-05-01-preview"


def retrieve_context(query: str) -> str:
    """
    Query the Foundry IQ knowledge base for content relevant to `query`.
    Returns a plain-text string of relevant snippets, or "" if retrieval
    fails or nothing relevant is found (callers should treat this as
    optional - the LLM should still work without it).
    """
    endpoint = os.environ.get("SEARCH_ENDPOINT")
    key = os.environ.get("SEARCH_KEY")
    kb_name = os.environ.get("SEARCH_KB_NAME")

    if not (endpoint and key and kb_name):
        return ""

    url = f"{endpoint}/knowledgebases/{kb_name}/retrieve?api-version={API_VERSION}"
    headers = {
        "Content-Type": "application/json",
        "api-key": key,
    }
    payload = {
        "messages": [
            {
                "role": "user",
                "content": [{"type": "text", "text": query}],
            }
        ],
        "intents": [
            {
                "query": query,
            }
        ],
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return ""

    try:
        snippets = []
        for item in data.get("response", []):
            for content in item.get("content", []):
                text = content.get("text")
                if text:
                    snippets.append(text)
        return "\n\n---\n\n".join(snippets)
    except Exception:
        return ""
