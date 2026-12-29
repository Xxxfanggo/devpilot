def parse_choice(choice: dict) -> dict:
    """Validate a completed Chat Completions choice and retain the full message."""
    if not isinstance(choice, dict):
        raise ValueError("Choice must be a dictionary")
    message = choice.get("message")
    if not isinstance(message, dict):
        raise ValueError("Message must be a dictionary")
    if message.get("role") != "assistant":
        raise ValueError("Expected an assistant message")

    reason = choice.get("finish_reason")
    calls = message.get("tool_calls")
    if reason == "stop":
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Missing final answer")
        if calls is not None and calls != []:
            raise ValueError("Final answer contains unexpected tool calls")
    elif reason == "tool_calls":
        if not isinstance(calls, list) or not calls:
            raise ValueError("Tool calls must be a non-empty list")
        for tool_call in calls:
            if not isinstance(tool_call, dict):
                raise ValueError("Each tool call must be a dictionary")
    else:
        raise ValueError("Invalid finish reason")
    return message
