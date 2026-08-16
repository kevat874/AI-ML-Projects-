from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import AgentState
from app.agents.context_utils import build_context_block, CITATION_INSTRUCTION
from app.services.llm import get_chat_model

QA_SYSTEM = f"""You are a meticulous research assistant answering questions using the \
provided numbered sources plus recent conversation history. {CITATION_INSTRUCTION}
Be concise and direct. If sources conflict, point that out."""


def qa_node(state: AgentState) -> AgentState:
    context_text, citations = build_context_block(state)
    history = state.get("conversation_history", [])[-6:]
    history_text = "\n".join(f"{m['role']}: {m['content']}" for m in history) or "(no prior turns)"

    user_prompt = (
        f"Conversation so far:\n{history_text}\n\n"
        f"Sources:\n{context_text}\n\n"
        f"Question: {state['query']}"
    )

    llm = get_chat_model(temperature=0.2)
    resp = llm.invoke([SystemMessage(content=QA_SYSTEM), HumanMessage(content=user_prompt)])

    trace = state.get("agent_trace", [])
    trace.append("qa_agent -> answer generated")

    return {**state, "answer": resp.content, "citations": citations, "agent_trace": trace}
