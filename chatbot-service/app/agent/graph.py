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
        api_key=settings.gemini_api_key,
        temperature=settings.temperature,
    )


@lru_cache
def build_graph():
    """Compiled graph. Cached so we build it once per process."""
    model = _llm().bind_tools(TOOLS)

    async def agent(state: ChatState) -> dict:
        # Programmatic guardrail check
        last_msg = state["messages"][-1]
        
        # Build context for the guardrail to understand short responses like 'yes' or 'no'
        context_messages = ""
        for m in state["messages"][-3:-1]: # Get the last couple of messages before this one
            prefix = "User: " if m.type == "human" else "Bot: "
            context_messages += f"{prefix}{m.content}\n"
            
        if last_msg.type == "human":
            guard_prompt = f"""You are a strict guardrail for a real estate chatbot.
Evaluate if the following user message is SAFE or UNSAFE.
- SAFE: The message is related to real estate, finding properties, booking site visits, providing availability (dates/times), casual greetings, or short conversational answers ("yes", "no").
- UNSAFE: The message is explicitly asking about unrelated topics (e.g., writing code, math, trivia, general knowledge, other businesses).

When in doubt, or if the message is just a conversational reply, ALWAYS respond with SAFE.
Respond ONLY with the word SAFE or UNSAFE.

Recent conversation context:
{context_messages}

User message to evaluate: {last_msg.content}"""
            decision_msg = await _llm().ainvoke([{"role": "user", "content": guard_prompt}])
            content_str = str(decision_msg.content)
            if "UNSAFE" in content_str.upper():
                from langchain_core.messages import AIMessage
                return {"messages": [AIMessage(content="I'm a real estate assistant. I can only help you with finding properties, booking site visits, and related inquiries. How can I help you with your property search today?")]}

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
