"""
Multi-agent orchestration graph.

    entry
      |
   planner  (classifies intent)
      |
      +--> chitchat  ---------------------------------------> END
      |
      +--> retrieval  --+--> [needs_web?]--> web_search --+
                         |                                 |
                         +---------------------------------+
                                        |
                        route on intent:
                          qa         -> qa_agent
                          summarize  -> summarizer_agent
                          compare    -> comparison_agent
                          report     -> report_agent
                                        |
                                       END

Every generation agent shares the same retrieved context + citation format
(app.agents.context_utils), so citations are consistent no matter which path
the planner picked. The graph is intentionally a DAG, not a chat loop -- each
call handles one user turn; multi-turn memory is passed in via
`conversation_history` and persisted by the API layer in Postgres.
"""
from langgraph.graph import StateGraph, END

from app.agents.state import AgentState
from app.agents.planner_agent import planner_node
from app.agents.retrieval_agent import retrieval_node
from app.agents.web_search_agent import web_search_node
from app.agents.qa_agent import qa_node
from app.agents.summarizer_agent import summarizer_node
from app.agents.comparison_agent import comparison_node
from app.agents.report_agent import report_node
from app.agents.chitchat_agent import chitchat_node


def _route_after_planner(state: AgentState) -> str:
    return "chitchat" if state["intent"] == "chitchat" else "retrieval"


def _route_after_retrieval(state: AgentState) -> str:
    return "web_search" if state.get("needs_web") else "generate"


def _route_generation(state: AgentState) -> str:
    return {
        "qa": "qa_agent",
        "summarize": "summarizer_agent",
        "compare": "comparison_agent",
        "report": "report_agent",
    }.get(state["intent"], "qa_agent")


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("planner", planner_node)
    graph.add_node("retrieval", retrieval_node)
    graph.add_node("web_search", web_search_node)
    graph.add_node("chitchat", chitchat_node)
    graph.add_node("qa_agent", qa_node)
    graph.add_node("summarizer_agent", summarizer_node)
    graph.add_node("comparison_agent", comparison_node)
    graph.add_node("report_agent", report_node)

    graph.set_entry_point("planner")

    graph.add_conditional_edges("planner", _route_after_planner, {
        "chitchat": "chitchat",
        "retrieval": "retrieval",
    })
    graph.add_conditional_edges("retrieval", _route_after_retrieval, {
        "web_search": "web_search",
        "generate": "_generate_router",
    })
    # web_search always funnels into the same generation router as retrieval
    graph.add_conditional_edges("web_search", lambda s: "_generate_router", {"_generate_router": "_generate_router"})

    # A no-op passthrough node so both retrieval and web_search can share one
    # conditional dispatch into the four generation agents.
    graph.add_node("_generate_router", lambda s: s)
    graph.add_conditional_edges("_generate_router", _route_generation, {
        "qa_agent": "qa_agent",
        "summarizer_agent": "summarizer_agent",
        "comparison_agent": "comparison_agent",
        "report_agent": "report_agent",
    })

    graph.add_edge("qa_agent", END)
    graph.add_edge("summarizer_agent", END)
    graph.add_edge("comparison_agent", END)
    graph.add_edge("report_agent", END)
    graph.add_edge("chitchat", END)

    return graph.compile()


_compiled_graph = None


def get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph()
    return _compiled_graph


def run_agent_turn(query: str, conversation_history: list[dict], doc_ids: list[str] | None = None) -> AgentState:
    graph = get_graph()
    initial_state: AgentState = {
        "query": query,
        "conversation_history": conversation_history,
        "doc_ids": doc_ids,
        "retrieved_chunks": [],
        "web_results": [],
        "citations": [],
        "agent_trace": [],
    }
    return graph.invoke(initial_state)
