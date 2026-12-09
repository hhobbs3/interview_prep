import json
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from strawberry.fastapi import GraphQLRouter
from pydantic import BaseModel, model_validator
import ollama
from schema import schema as schema_obj

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tool definitions for LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "click_counter_button",
            "description": "Clicks the counter button on the user's screen a specific number of times.",
            "parameters": {
                "type": "object",
                "properties": {
                    "times": {"type": "integer", "description": "Number of times to click the button"}
                },
                "required": ["times"],
            },
        },
    }
]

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

def interpret_click_times(arguments):
    """Return (times, error message). A non-integer or unreadable payload is an error."""
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            return None, "Could not read the click_counter_button arguments."
    if not isinstance(arguments, dict):
        return None, "click_counter_button arguments must be an object."
    times = arguments.get("times")
    if isinstance(times, bool) or not isinstance(times, int):
        return None, "click_counter_button requires an integer times."
    if times < 0:
        return None, "click_counter_button times must be zero or greater."
    return times, None

def actions_from_tool_calls(tool_calls):
    actions = []
    click_times = []
    for tool in tool_calls or []:
        function = tool.get("function") or {}
        name = function.get("name")
        if name != "click_counter_button":
            actions.append({"type": "ERROR", "message": f"Unknown tool: {name}."})
            continue
        times, error = interpret_click_times(function.get("arguments"))
        if error:
            actions.append({"type": "ERROR", "message": error})
            continue
        click_times.append(times)
        actions.append({"type": "CLICK_BUTTON", "times": times})
    reply = None
    if click_times:
        total = sum(click_times)
        reply = f"Clicking the button {total} time(s)."
    return reply, actions

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    try:
        response = ollama.chat(
            model="qwen3-coder:30b",
            messages=[{"role": message.role, "content": message.content} for message in req.messages],
            tools=tools,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    message = response["message"]
    reply_text = message.get("content") or ""
    click_reply, actions = actions_from_tool_calls(message.get("tool_calls"))
    if click_reply:
        reply_text = click_reply

    return {"reply": reply_text, "actions": actions}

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
