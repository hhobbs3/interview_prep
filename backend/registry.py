import json

from counter import get_counter, increment_counter

def parse_arguments(arguments, tool_name):
    """Return (object, error). A JSON string or object is accepted."""
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            return None, f"Could not read the {tool_name} arguments."
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        return None, f"{tool_name} arguments must be an object."
    return arguments, None

def require_int(arguments, field, tool_name, minimum=None):
    if field not in arguments:
        return None, f"{tool_name} requires an integer {field}."
    value = arguments[field]
    if isinstance(value, bool) or not isinstance(value, int):
        return None, f"{tool_name} requires an integer {field}."
    if minimum is not None and value < minimum:
        return None, f"{tool_name} {field} must be {minimum} or greater."
    return value, None

class ToolOutcome:
    def __init__(self, content, actions=None, data=False, click_times=None, saved_counter=None):
        self.content = content
        self.actions = actions or []
        self.data = data
        self.click_times = click_times
        self.saved_counter = saved_counter

def _error(tool_name, message):
    return ToolOutcome(
        content=message,
        actions=[{"type": "ERROR", "message": message}],
        data=tool_name != "click_counter_button",
    )

def click_counter_button(arguments):
    parsed, error = parse_arguments(arguments, "click_counter_button")
    if error:
        return _error("click_counter_button", error)
    times, error = require_int(parsed, "times", "click_counter_button", minimum=0)
    if error:
        return _error("click_counter_button", error)
    return ToolOutcome(
        content=f"The local counter button will be clicked {times} time(s).",
        actions=[{"type": "CLICK_BUTTON", "times": times}],
        click_times=times,
    )

def get_saved_counter(_arguments):
    try:
        value = int(get_counter())
    except Exception as exc:
        return _error("get_saved_counter", f"Saved counter is unavailable: {exc}")
    return ToolOutcome(
        content=f"The saved counter is {value}.",
        data=True,
        saved_counter=value,
    )

def increment_saved_counter(arguments):
    parsed, error = parse_arguments(arguments, "increment_saved_counter")
    if error:
        return _error("increment_saved_counter", error)
    amount, error = require_int(parsed, "amount", "increment_saved_counter")
    if error:
        return _error("increment_saved_counter", error)
    try:
        value = int(increment_counter(amount=amount))
    except Exception as exc:
        return _error("increment_saved_counter", f"Saved counter is unavailable: {exc}")
    return ToolOutcome(
        content=f"The saved counter is now {value}.",
        data=True,
        saved_counter=value,
    )

ACTIONS = [
    {
        "name": "click_counter_button",
        "description": "Clicks the local counter button on the user's screen a specific number of times. Does not change the saved counter.",
        "parameters": {
            "type": "object",
            "properties": {
                "times": {"type": "integer", "description": "Number of times to click the button"}
            },
            "required": ["times"],
        },
        "run": click_counter_button,
    },
    {
        "name": "get_saved_counter",
        "description": "Read the saved counter. Does not change the local on-screen counter.",
        "parameters": {"type": "object", "properties": {}},
        "run": get_saved_counter,
    },
    {
        "name": "increment_saved_counter",
        "description": "Add an integer amount to the saved counter and return the new value. Does not change the local on-screen counter.",
        "parameters": {
            "type": "object",
            "properties": {
                "amount": {"type": "integer", "description": "Amount to add. A negative amount subtracts."}
            },
            "required": ["amount"],
        },
        "run": increment_saved_counter,
    },
]

_BY_NAME = {action["name"]: action for action in ACTIONS}

def tool_schemas():
    return [
        {
            "type": "function",
            "function": {
                "name": action["name"],
                "description": action["description"],
                "parameters": action["parameters"],
            },
        }
        for action in ACTIONS
    ]

def dispatch(name, arguments):
    action = _BY_NAME.get(name)
    if action is None:
        message = f"Unknown tool: {name}."
        return ToolOutcome(content=message, actions=[{"type": "ERROR", "message": message}])
    try:
        return action["run"](arguments)
    except Exception as exc:
        return _error(name, f"{name} failed: {exc}")
