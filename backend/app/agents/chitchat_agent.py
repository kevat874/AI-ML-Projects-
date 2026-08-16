from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import AgentState
from app.services.llm import get_chat_model


def chitchat_node(state: AgentState) -> AgentState:
    llm = get_chat_model(temperature=0.4)
    resp = llm.invoke([
        SystemMessage(content="You are a friendly research assistant. Reply briefly."),
        HumanMessage(content=state["query"]),
    ])

    trace = state.get("agent_trace", [])
    trace.append("chitchat_agent -> replied without retrieval")

    return {**state, "answer": resp.content, "citations": [], "agent_trace": trace}
