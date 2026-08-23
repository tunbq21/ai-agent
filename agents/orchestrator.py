from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
import operator
import structlog

from models.llm_factory import get_llm
from models.prompt_templates import ROUTER_PROMPT

log = structlog.get_logger(__name__)

# ── State ─────────────────────────────────────────────────────────────────────

class OrchestratorState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    session_id: str
    route: str          # "chat" | "rag" | "code" | "data"
    context: str
    response: str


# ── Nodes ─────────────────────────────────────────────────────────────────────

async def router_node(state: OrchestratorState) -> dict:
    """Phân loại intent và chọn agent phù hợp."""
    llm = get_llm()
    chain = ROUTER_PROMPT | llm | StrOutputParser()

    last_msg = state["messages"][-1].content if state["messages"] else ""
    route = await chain.ainvoke({"query": last_msg})
    route = route.strip().lower()

    # Fallback nếu route không hợp lệ
    if route not in {"chat", "rag", "code", "data"}:
        route = "chat"

    log.info("orchestrator.routed", route=route, session_id=state.get("session_id"))
    return {"route": route}


async def chat_node(state: OrchestratorState) -> dict:
    """Xử lý conversational requests."""
    from agents.chat_agent import ChatAgent
    agent = ChatAgent()
    last_msg = state["messages"][-1].content
    response = await agent.run(last_msg)
    return {
        "response": response,
        "messages": [AIMessage(content=response)],
    }


async def rag_node(state: OrchestratorState) -> dict:
    """Xử lý RAG requests — tìm kiếm tài liệu nội bộ."""
    from agents.rag_agent import RAGAgent
    agent = RAGAgent()
    last_msg = state["messages"][-1].content
    response = await agent.run(last_msg)
    return {
        "response": response,
        "messages": [AIMessage(content=response)],
    }


async def code_node(state: OrchestratorState) -> dict:
    """Xử lý code generation/review requests."""
    from agents.code_agent import CodeAgent
    agent = CodeAgent()
    last_msg = state["messages"][-1].content
    response = await agent.run(last_msg)
    return {
        "response": response,
        "messages": [AIMessage(content=response)],
    }


async def data_node(state: OrchestratorState) -> dict:
    """Xử lý data analysis requests."""
    from agents.data_agent import DataAgent
    agent = DataAgent()
    last_msg = state["messages"][-1].content
    response = await agent.run(last_msg, data_context=state.get("context", ""))
    return {
        "response": response,
        "messages": [AIMessage(content=response)],
    }


def route_decision(state: OrchestratorState) -> Literal["chat", "rag", "code", "data"]:
    """Conditional edge — chọn node tiếp theo dựa trên route."""
    return state["route"]


# ── Graph builder ─────────────────────────────────────────────────────────────

def build_orchestrator(checkpointer=None) -> StateGraph:
    """
    Xây dựng và compile multi-agent orchestrator graph.

    Args:
        checkpointer: LangGraph checkpointer (MemorySaver, PostgresSaver, v.v.)

    Returns:
        Compiled StateGraph
    """
    graph = StateGraph(OrchestratorState)

    # Add nodes
    graph.add_node("router", router_node)
    graph.add_node("chat", chat_node)
    graph.add_node("rag", rag_node)
    graph.add_node("code", code_node)
    graph.add_node("data", data_node)

    # Entry point
    graph.set_entry_point("router")

    # Conditional routing
    graph.add_conditional_edges(
        "router",
        route_decision,
        {
            "chat": "chat",
            "rag": "rag",
            "code": "code",
            "data": "data",
        },
    )

    # All agents go to END
    for node in ["chat", "rag", "code", "data"]:
        graph.add_edge(node, END)

    return graph.compile(checkpointer=checkpointer)
