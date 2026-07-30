"""LangGraph wiring: agent node <-> tool node loop, with in-memory checkpointing.

This runs as-is (once GEMINI_API_KEY is set): the model can already call
`search_properties`. The other tools raise NotImplementedError until you finish
them in app/agent/tools.py.

Things you may want to change:
* add a node that hard-blocks property search until name + phone are captured,
  instead of relying only on the prompt;
* swap MemorySaver for something persistent;
* add a summarisation step so long chats stay cheap.
"""
from functools import lru_cache

from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.prompts import system_prompt
from app.agent.tools import TOOLS
from app.config import settings


class ChatState(MessagesState):
    """MessagesState gives us `messages` with the right reducer already set up."""


def _llm() -> ChatGoogleGenerativeAI:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not set - copy .env.example to .env and fill it in")
    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=settings.temperature,
    )


@lru_cache
def build_graph():
    """Compiled graph. Cached so we build it once per process."""
    model = _llm().bind_tools(TOOLS)

    async def agent(state: ChatState) -> dict:
        messages = [SystemMessage(content=system_prompt()), *state["messages"]]
        response = await model.ainvoke(messages)
        return {"messages": [response]}

    builder = StateGraph(ChatState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(TOOLS))

    builder.add_edge(START, "agent")
    # tools_condition routes to "tools" when the model asked for a tool, else to END.
    builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")

    return builder.compile(checkpointer=MemorySaver())
