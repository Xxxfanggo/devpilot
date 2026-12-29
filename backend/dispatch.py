import json

from backend.tools import TOOLS, TOOL_PARAMS


LLMcall = {
    "id": "call_1",
    "type": "function",
    "function": {
        "name": "get_request",
        "arguments": '{"request_id":"req-021"}',
    },
}


def execute_call(call: dict) -> dict:
    if not isinstance(call, dict) or call.get("type") != "function":
        raise ValueError("Invalid call type")
    call_id = call.get("id")
    if not isinstance(call_id, str) or not call_id.strip():
        raise ValueError("Invalid call ID")

    function = call.get("function")
    if not isinstance(function, dict):
        raise ValueError("Invalid function")
    name = function.get("name")
    if not isinstance(name, str) or name not in TOOLS:
        raise ValueError("Tool not found")

    raw = function.get("arguments")
    if not isinstance(raw, str):
        raise ValueError("Arguments must be a JSON string")
    arguments = json.loads(raw)
    field = TOOL_PARAMS[name]
    if not isinstance(arguments, dict) or set(arguments) != {field}:
        raise ValueError("Invalid arguments")
    param = arguments[field]
    if not isinstance(param, str) or not param.strip():
        raise ValueError(f"Invalid parameter for {name}: {field}")

    func = TOOLS[name]
    json_data = func(**arguments)
    return {"role": "tool", "tool_call_id": call_id, "content": json.dumps(json_data, ensure_ascii=False)}


if __name__ == "__main__":
    res = execute_call(LLMcall)
    print(json.dumps(res))
