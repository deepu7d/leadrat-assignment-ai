"""LangGraph wiring: agent node <-> tool node loop, with in-memory checkpointing.

This runs as-is (once GROQ_API_KEY is set): the model can already call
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
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.prompts import system_prompt, GUARDRAIL_PROMPT
from app.agent.tools import TOOLS
from app.config import settings


class ChatState(MessagesState):
    """MessagesState gives us `messages` with the right reducer already set up."""
    is_safe: bool


def _llm() -> ChatOpenAI:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not set - copy .env.example to .env and fill it in")
    return ChatOpenAI(
        model=settings.openai_completion_model,
        api_key=settings.openai_api_key,
        temperature=settings.temperature,
    )


@lru_cache
def build_graph():
    """Compiled graph. Cached so we build it once per process."""
    model = _llm().bind_tools(TOOLS)

    async def guardrail_node(state: ChatState) -> dict:
        last_msg = state["messages"][-1]
        
        if last_msg.type != "human":
            return {"is_safe": True}
            
        # Build robust context, filtering out tool messages and empty AI messages
        context_msgs = []
        for m in state["messages"][:-1]:  # Exclude the current message
            if m.type == "human":
                context_msgs.append(f"User: {m.content}")
            elif m.type == "ai" and m.content:
                context_msgs.append(f"Bot: {m.content}")
                
        # Take the last few meaningful exchanges (e.g., last 4)
        context_messages = "\n".join(context_msgs[-4:])
        
        guard_prompt = GUARDRAIL_PROMPT.format(
            context_messages=context_messages,
            user_message=last_msg.content
        )
        
        decision_msg = await _llm().ainvoke([{"role": "user", "content": guard_prompt}])
        content_str = str(decision_msg.content).upper()
        
        if "UNSAFE" in content_str:
            from langchain_core.messages import AIMessage
            return {
                "is_safe": False,
                "messages": [AIMessage(content="I'm a real estate assistant. I can only help you with finding properties, booking site visits, and related inquiries. How can I help you with your property search today?")]
            }
            
        return {"is_safe": True}

    def route_after_guardrail(state: ChatState) -> str:
        if state.get("is_safe", True):
            return "agent"
        return END

    async def agent(state: ChatState) -> dict:
        messages = [SystemMessage(content=system_prompt()), *state["messages"]]
        response = await model.ainvoke(messages)
        return {"messages": [response]}

    builder = StateGraph(ChatState)
    builder.add_node("guardrail", guardrail_node)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(TOOLS))

    builder.add_edge(START, "guardrail")
    builder.add_conditional_edges("guardrail", route_after_guardrail, {"agent": "agent", END: END})
    # tools_condition routes to "tools" when the model asked for a tool, else to END.
    builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")

    return builder.compile(checkpointer=MemorySaver())
