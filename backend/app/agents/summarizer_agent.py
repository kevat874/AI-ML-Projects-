from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import AgentState
from app.agents.context_utils import build_context_block, CITATION_INSTRUCTION
from app.services.llm import get_chat_model

SUMMARY_SYSTEM = f"""You are summarizing research paper(s) for a technical reader. \
Produce: (1) a 2-3 sentence high-level summary, (2) key findings as bullet points, \
(3) methodology in 1-2 sentences if present, (4) limitations if the source discusses any. \
{CITATION_INSTRUCTION}"""


def summarizer_node(state: AgentState) -> AgentState:
    context_text, citations = build_context_block(state)
    user_prompt = f"Sources to summarize:\n{context_text}\n\nFocus: {state['query']}"

    llm = get_chat_model(temperature=0.2)
    resp = llm.invoke([SystemMessage(content=SUMMARY_SYSTEM), HumanMessage(content=user_prompt)])

    trace = state.get("agent_trace", [])
    trace.append("summarizer_agent -> summary generated")

    return {**state, "answer": resp.content, "citations": citations, "agent_trace": trace}
