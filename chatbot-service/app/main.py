"""FastAPI wrapper around the LangGraph agent.

Endpoints
---------
GET  /health          liveness + whether a Groq key is configured
POST /chat            one turn of conversation, keyed by session_id

The frontend keeps the session_id and replays it on every turn; graph state
(message history) lives in the checkpointer, not in the browser.
"""
import json
import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import BaseModel, Field

from app.agent.graph import build_graph
from app.config import settings

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str | None = Field(
        default=None, description="Omit on the first turn, then replay what you got back."
    )


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    lead_id: str | None = None


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "groq_configured": bool(settings.groq_api_key),
        "crm_base_url": settings.crm_base_url,
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    session_id = payload.session_id or str(uuid.uuid4())
    graph = build_graph()

    try:
        result = await graph.ainvoke(
            {"messages": [HumanMessage(content=payload.message)]},
            config={"configurable": {"thread_id": session_id}},
        )
    except Exception as e:
        if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
            from fastapi import HTTPException
            raise HTTPException(status_code=429, detail="API key limit reached. Please try again later.")
        raise

    return ChatResponse(
        session_id=session_id,
        reply=_last_text(result["messages"]),
        lead_id=_lead_id_from(result["messages"]),
    )


def _last_text(messages: list) -> str:
    """Newest assistant text.

    LLM answers arrive as content blocks, so read `message.text` 
    instead of `message.content`.
    """
    for message in reversed(messages):
        if isinstance(message, AIMessage) and message.text and message.text.strip():
            return message.text
    return "Sorry, I did not catch that. Could you say it again?"


def _lead_id_from(messages: list) -> str | None:
    """Digs the lead_id out of the create_lead tool result, so the UI can show it.

    ToolNode JSON-encodes any non-string tool return value, so a tool that returns
    `{"lead_id": ...}` arrives here as a JSON string.
    """
    for message in reversed(messages):
        if isinstance(message, ToolMessage) and message.name == "create_lead":
            try:
                data = json.loads(message.content) if isinstance(message.content, str) else {}
            except json.JSONDecodeError:
                return None
            if isinstance(data, dict) and data.get("lead_id"):
                return str(data["lead_id"])
    return None
