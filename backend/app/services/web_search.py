"""
Thin wrapper around DuckDuckGo search (no API key required, good for a
portfolio/demo build). Swap in Tavily/Bing/SerpAPI here for production without
touching the agent that calls it.
"""
from dataclasses import dataclass

from duckduckgo_search import DDGS

from app.core.config import settings


@dataclass
class WebResult:
    title: str
    url: str
    snippet: str


def web_search(query: str, max_results: int | None = None) -> list[WebResult]:
    max_results = max_results or settings.WEB_SEARCH_MAX_RESULTS
    results: list[WebResult] = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append(WebResult(
                    title=r.get("title", ""),
                    url=r.get("href", ""),
                    snippet=r.get("body", ""),
                ))
    except Exception:
        # Network-restricted environments (CI, offline dev) shouldn't crash the agent graph.
        return []
    return results
