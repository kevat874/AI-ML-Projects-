from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import AgentState
from app.agents.context_utils import build_context_block, CITATION_INSTRUCTION
from app.services.llm import get_chat_model

REPORT_SYSTEM = f"""You write structured research reports. Produce a well-organized markdown \
document with: a title, an executive summary, thematic sections with headers, and a \
"Sources" section listing every citation number used with its title/source. \
{CITATION_INSTRUCTION} Write in a neutral, technical register."""


def report_node(state: AgentState) -> AgentState:
    context_text, citations = build_context_block(state)
    user_prompt = f"Sources:\n{context_text}\n\nReport topic / request: {state['query']}"

    llm = get_chat_model(temperature=0.3)
    resp = llm.invoke([SystemMessage(content=REPORT_SYSTEM), HumanMessage(content=user_prompt)])

    trace = state.get("agent_trace", [])
    trace.append("report_agent -> report generated")

    return {**state, "answer": resp.content, "citations": citations, "agent_trace": trace}
