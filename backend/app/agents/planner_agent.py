"""
PlannerAgent: the entry node of the graph. Classifies the user's message into
an intent so the graph can route to the cheapest sufficient path -- e.g. a
follow-up chitchat message shouldn't trigger a full retrieval + web search pass.
"""
from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import AgentState
from app.services.llm import get_chat_model

PLANNER_PROMPT = """You are a routing agent for a research assistant. \
Classify the user's message into exactly one intent:

- "summarize": user wants a summary of one or more documents
- "compare": user wants documents/papers compared against each other
- "report": user wants a structured written report/literature review generated
- "qa": user is asking a specific question that should be answered using documents and/or the web
- "chitchat": greeting or meta-conversation with no research content

Respond with only the single intent word, nothing else."""


def planner_node(state: AgentState) -> AgentState:
    query = state["query"]
    llm = get_chat_model(temperature=0)
    resp = llm.invoke([SystemMessage(content=PLANNER_PROMPT), HumanMessage(content=query)])
    intent = (resp.content or "").strip().lower()
    if intent not in {"summarize", "compare", "report", "qa", "chitchat"}:
        intent = "qa"

    # Heuristic override: mentions of "web", "latest", "news", "current" nudge toward needing live search
    needs_web = any(w in query.lower() for w in ["latest", "news", "current", "today", "recent", "web"])

    trace = state.get("agent_trace", [])
    trace.append(f"planner -> intent={intent}")

    return {**state, "intent": intent, "needs_web": needs_web, "agent_trace": trace}
