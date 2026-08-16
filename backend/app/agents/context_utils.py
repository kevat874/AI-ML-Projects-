"""
Shared formatting helpers used by every generation agent (QA, summarizer,
comparison, report). Keeping this in one place guarantees every agent cites
sources the same way, with the same [n] numbering scheme.
"""
from app.agents.state import AgentState


def build_context_block(state: AgentState) -> tuple[str, list[dict]]:
    """
    Returns (context_text, ordered_citation_list).
    context_text is numbered [1], [2], ... so the LLM can cite inline as [1].
    ordered_citation_list[i] corresponds to citation number i+1.
    """
    citations: list[dict] = []
    blocks: list[str] = []

    for chunk in state.get("retrieved_chunks", []):
        citations.append({
            "doc_id": chunk["doc_id"],
            "chunk_id": chunk["chunk_id"],
            "title": chunk.get("title"),
            "snippet": chunk["text"][:280],
            "source": chunk.get("source"),
            "page": chunk.get("page"),
        })
        n = len(citations)
        blocks.append(f"[{n}] (source: {chunk.get('title') or chunk.get('source')}, "
                       f"page {chunk.get('page')})\n{chunk['text']}")

    for web in state.get("web_results", []):
        citations.append({
            "doc_id": "web",
            "chunk_id": web["url"],
            "title": web["title"],
            "snippet": web["snippet"][:280],
            "source": web["url"],
            "page": None,
        })
        n = len(citations)
        blocks.append(f"[{n}] (web: {web['title']})\n{web['snippet']}")

    context_text = "\n\n".join(blocks) if blocks else "(no supporting sources retrieved)"
    return context_text, citations


CITATION_INSTRUCTION = (
    "Cite sources inline using the bracketed numbers exactly as given, e.g. [1] or [1][3]. "
    "Only cite a number if it genuinely supports the sentence. If the sources don't cover "
    "something, say so plainly rather than inventing information."
)
