from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from strawberry.fastapi import GraphQLRouter
from pydantic import BaseModel, model_validator
import ollama
from registry import dispatch, tool_schemas
from schema import schema as schema_obj

MODEL = "qwen3-coder:30b"
MAX_TOOL_ROUNDS = 4

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TranscriptMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str

class ChatRequest(BaseModel):
    messages: list[TranscriptMessage]

    @model_validator(mode="after")
    def ends_with_user_turn(self):
        if not self.messages:
            raise ValueError("messages must include the new user turn")
        if self.messages[-1].role != "user":
            raise ValueError("the last message must be from the user")
        if not self.messages[-1].content.strip():
            raise ValueError("the user message is empty")
        return self

def message_payload(message):
    if isinstance(message, dict):
        return message
    if hasattr(message, "model_dump"):
        return message.model_dump(exclude_none=True)
    return message

def run_tools(messages):
    """Run registry tools. Data tools are reported back to the model. Clicks stay UI actions."""
    actions = []
    saved_counter = None
    include_saved = False
    for _ in range(MAX_TOOL_ROUNDS):
        response = ollama.chat(model=MODEL, messages=messages, tools=tool_schemas())
        message = response["message"]
        tool_calls = message.get("tool_calls") or []
        if not tool_calls:
            return (message.get("content") or ""), actions, include_saved, saved_counter

        outcomes = []
        for tool in tool_calls:
            function = tool.get("function") or {}
            name = function.get("name")
            outcome = dispatch(name, function.get("arguments"))
            outcomes.append((name, outcome))
            actions.extend(outcome.actions)
            if outcome.saved_counter is not None:
                include_saved = True
                saved_counter = outcome.saved_counter

        if not any(outcome.data for _, outcome in outcomes):
            reply = message.get("content") or ""
            click_times = [outcome.click_times for _, outcome in outcomes if outcome.click_times is not None]
            if click_times:
                reply = f"Clicking the button {sum(click_times)} time(s)."
            return reply, actions, include_saved, saved_counter

        messages.append(message_payload(message))
        for name, outcome in outcomes:
            messages.append({"role": "tool", "content": outcome.content, "tool_name": name or ""})

    reply = "The assistant asked for too many tool calls."
    actions.append({"type": "ERROR", "message": reply})
    return reply, actions, include_saved, saved_counter

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    messages = [{"role": message.role, "content": message.content} for message in req.messages]
    try:
        reply_text, actions, include_saved, saved_counter = run_tools(messages)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    body = {"reply": reply_text, "actions": actions}
    if include_saved:
        body["savedCounter"] = saved_counter
    return body

@app.get("/api/counter")
async def get_counter():
    from counter import get_counter as get_counter_fn
    return {"counter": get_counter_fn()}

@app.post("/api/counter")
async def increment_counter(req: dict = {"amount": 1}):
    from counter import increment_counter as inc_fn
    amount = req.get("amount", 1)
    new_value = inc_fn(amount=amount)
    return {"counter": new_value}

@app.get("/api/hello")
async def hello():
    return {"message": "hello world"}

graphql_router = GraphQLRouter(schema_obj, graphql_ide="graphiql")
app.include_router(graphql_router, prefix="/graphql")
