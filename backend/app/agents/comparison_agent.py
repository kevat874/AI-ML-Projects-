from langchain_core.messages import SystemMessage, HumanMessage

from app.agents.state import AgentState
from app.agents.context_utils import build_context_block, CITATION_INSTRUCTION
from app.services.llm import get_chat_model

COMPARE_SYSTEM = f"""You compare multiple research documents for a technical reader. \
Produce a markdown comparison table (documents as columns; rows for aspects like \
methodology, dataset, key results, and limitations), followed by a short prose summary \
of the most important differences and where the documents agree. {CITATION_INSTRUCTION}"""


def comparison_node(state: AgentState) -> AgentState:
    context_text, citations = build_context_block(state)
    user_prompt = f"Sources (may span multiple documents -- compare across them):\n{context_text}\n\n" \
                  f"Comparison request: {state['query']}"

    llm = get_chat_model(temperature=0.2)
    resp = llm.invoke([SystemMessage(content=COMPARE_SYSTEM), HumanMessage(content=user_prompt)])

    trace = state.get("agent_trace", [])
    trace.append("comparison_agent -> comparison generated")

    return {**state, "answer": resp.content, "citations": citations, "agent_trace": trace}
