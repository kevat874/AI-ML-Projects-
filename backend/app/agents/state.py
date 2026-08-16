from typing import TypedDict, Optional


class AgentState(TypedDict, total=False):
    # input
    query: str
    conversation_history: list[dict]   # [{"role": "user"/"assistant", "content": str}, ...]
    doc_ids: Optional[list[str]]

    # routing
    intent: str                        # "qa" | "summarize" | "compare" | "report" | "chitchat"

    # retrieval
    retrieved_chunks: list[dict]       # [{chunk_id, doc_id, text, page, title, source, score}]
    web_results: list[dict]            # [{title, url, snippet}]
    needs_web: bool

    # output
    answer: str
    citations: list[dict]
    agent_trace: list[str]
