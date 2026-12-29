"""One Chat Completions request per model decision."""

import json

import httpx

from backend.config import Settings
from backend.model import parse_choice
from backend.tools import TOOL_PARAMS


def tool_schema(name: str, description: str) -> dict:
    param = TOOL_PARAMS[name]
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {param: {"type": "string"}},
                "required": [param],
                "additionalProperties": False,
            },
        },
    }


TOOLS = [
    tool_schema("get_request", "根据请求号查询订单 API 的请求记录。"),
    tool_schema("search_docs", "根据请求记录中的版本查询文档和权限要求。"),
]


def read_choice(response: httpx.Response) -> dict:
    """Collect choice zero. Never dispatch partial tool arguments."""
    if "application/json" in response.headers.get("content-type", "").lower():
        response.read()
        data = response.json()
        choices = data.get("choices") if isinstance(data, dict) else None
        if not isinstance(choices, list) or not choices:
            raise ValueError("模型响应缺少有效的 choices")
        return choices[0]

    parts = []
    calls = {}
    for line in response.iter_lines():
        if not line.startswith("data:"):
            continue
        event = line[5:].strip()
        if event == "[DONE]":
            break
        if not event:
            continue
        chunk = json.loads(event)
        if not isinstance(chunk, dict) or chunk.get("error"):
            raise ValueError("模型返回流错误")
        for choice in chunk.get("choices") or []:
            if choice.get("index", 0) != 0:
                continue
            if "message" in choice:
                return choice
            delta = choice.get("delta") or {}
            parts.append(delta.get("content") or "")
            for item in delta.get("tool_calls") or []:
                if item.get("type") not in (None, "function"):
                    raise ValueError("不支持的工具类型")
                call = calls.setdefault(item["index"], {
                    "id": "", "type": "function", "function": {"name": "", "arguments": ""},
                })
                call["id"] += item.get("id") or ""
                for field in ("name", "arguments"):
                    call["function"][field] += (item.get("function") or {}).get(field) or ""
            if choice.get("finish_reason"):
                message = {"role": "assistant", "content": "".join(parts) or None}
                if calls:
                    message["tool_calls"] = [calls[i] for i in sorted(calls)]
                return {"message": message, "finish_reason": choice["finish_reason"]}
    raise ValueError("模型响应在 finish_reason 前中断")


class LLMClient:
    def __init__(self, http: httpx.Client, settings: Settings):
        self.http = http
        self.settings = settings
        self.url = settings.base_url
        if not self.url.endswith("/chat/completions"):
            self.url += "/chat/completions"

    def chat(self, messages: list[dict], *, allow_tools: bool) -> dict:
        payload = {"model": self.settings.model, "messages": messages, "stream": True}
        if allow_tools:
            payload["tools"] = TOOLS

        with self.http.stream(
            "POST", self.url,
            headers={"Authorization": f"Bearer {self.settings.api_key}"},
            json=payload,
        ) as response:
            response.raise_for_status()
            return parse_choice(read_choice(response))
