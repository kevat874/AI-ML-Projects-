from app.agents.state import AgentState
from app.services.web_search import web_search


def web_search_node(state: AgentState) -> AgentState:
    query = state["query"]
    results = web_search(query)
    web_results = [{"title": r.title, "url": r.url, "snippet": r.snippet} for r in results]

    trace = state.get("agent_trace", [])
    trace.append(f"web_search -> {len(web_results)} results")

    return {**state, "web_results": web_results, "agent_trace": trace}
