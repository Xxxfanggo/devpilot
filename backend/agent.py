from backend.dispatch import execute_call


def run(chat, question: str, max_steps: int = 5, max_calls: int = 8) -> str:
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string")
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError("max_steps must be a positive integer")
    if type(max_calls) is not int or max_calls < 0:
        raise ValueError("max_calls must be a non-negative integer")

    messages = [
        {"role": "system", "content": (
            "你是只读 API 故障排查助手。缺请求号时先追问，有编号先查请求记录。"
            "查无记录请用户核对编号，不推测原因。查到记录后按其版本查文档，"
            "根据证据回答并引用文档编号。不得重复查询、编造结果或声称已提交申请。"
            "工具不可用时说明缺少的证据。"
        )},
        {"role": "user", "content": question},
    ]
    seen = set()
    for step in range(1, max_steps + 1):
        # 最后一轮留给模型读取已有证据并回答。
        allow_tools = step < max_steps and len(seen) < max_calls
        print(f"第 {step}/{max_steps} 轮 | 消息 {len(messages)} 条 | 允许工具 {allow_tools}", flush=True)
        msg = chat(messages, allow_tools=allow_tools)
        calls = msg.get("tool_calls") or []
        if not calls:
            return msg["content"]
        if not allow_tools or len(seen) + len(calls) > max_calls:
            raise ValueError("Tool budget exceeded")

        # 先检查整批 ID，避免执行到一半才发现重复。
        for call in calls:
            call_id = call.get("id")
            if not isinstance(call_id, str) or not call_id.strip() or call_id in seen:
                raise ValueError("Invalid or duplicate tool call ID")
            seen.add(call_id)

        messages.append(msg)
        for tool_call in calls:
            result = execute_call(tool_call)
            messages.append(result)
            print(f"工具 {tool_call['function']['name']}", flush=True)

    raise ValueError("Model step budget exhausted")
