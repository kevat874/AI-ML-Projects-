"""
RetrievalAgent: runs hybrid (vector + BM25) search over the user's document
set and writes normalized chunk dicts into state for downstream agents.
"""
from app.agents.state import AgentState
from app.services.vector_store import hybrid_search


def retrieval_node(state: AgentState) -> AgentState:
    query = state["query"]
    doc_ids = state.get("doc_ids")

    results = hybrid_search(query, doc_ids=doc_ids)
    retrieved = [
        {
            "chunk_id": r.chunk_id,
            "doc_id": r.doc_id,
            "text": r.text,
            "page": r.page,
            "title": r.title,
            "source": r.source,
            "score": round(r.score, 4),
        }
        for r in results
    ]

    trace = state.get("agent_trace", [])
    trace.append(f"retrieval -> {len(retrieved)} chunks")

    return {**state, "retrieved_chunks": retrieved, "agent_trace": trace}
