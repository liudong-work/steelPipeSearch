"""Agent 核心调度逻辑 — 基于 LangGraph ReAct Agent"""
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from config import settings
from agent.prompts import SYSTEM_PROMPT
from tools.knowledge_search import knowledge_search
from tools.price_query import price_query
from tools.stock_query import stock_query

ALL_TOOLS = [knowledge_search, price_query, stock_query]


def _build_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.LLM_MODEL,
        openai_api_key=settings.LLM_API_KEY,
        openai_api_base=settings.LLM_BASE_URL,
        temperature=0.1,
        streaming=True,
    )


_agent_graph = None


def get_agent():
    """单例获取 Agent（LangGraph CompiledGraph）"""
    global _agent_graph
    if _agent_graph is None:
        from agent.prompts import SYSTEM_PROMPT as _prompt
        llm = _build_llm()
        _agent_graph = create_react_agent(llm, ALL_TOOLS, prompt=_prompt)
    return _agent_graph


def reset_agent():
    """重置 Agent（提示词或配置变更后调用）"""
    global _agent_graph
    _agent_graph = None


async def chat(message: str, chat_history: list | None = None) -> dict:
    """处理一次对话，返回结果"""
    agent = get_agent()

    messages = []
    if chat_history:
        for item in chat_history:
            if isinstance(item, dict):
                role = item.get("role", "")
                content = item.get("content", "")
                if role == "user":
                    messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    messages.append(AIMessage(content=content))
            elif isinstance(item, (HumanMessage, AIMessage)):
                messages.append(item)
    messages.append(HumanMessage(content=message))

    result = await agent.ainvoke({"messages": messages})

    final_messages = result.get("messages", [])
    answer = ""
    steps = []
    for msg in final_messages:
        if hasattr(msg, "type"):
            if msg.type == "ai" and msg.content and not getattr(msg, "tool_calls", None):
                answer = msg.content
            elif msg.type == "tool":
                steps.append({
                    "tool": msg.name,
                    "output": str(msg.content)[:500],
                })

    return {"answer": answer, "steps": steps}
