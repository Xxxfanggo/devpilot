"""HTTP entry point for read-only diagnostics."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
import httpx
from backend.diagnosis import diagnose
from backend.config import load_settings

app = FastAPI(title="DevPilot")


class DiagnoseRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    question: str = Field(min_length=1)


class DiagnoseResponse(BaseModel):
    answer: str


@app.post("/diagnose", response_model=DiagnoseResponse)
def post_diagnose(request: DiagnoseRequest) -> DiagnoseResponse:
    try:
        settings = load_settings()
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=500, detail="服务器配置异常") from exc

    try:
        answer = diagnose(request.question, settings=settings)
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="模型请求超时") from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="模型接口返回 HTTP 错误") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="模型请求失败") from exc
    except (ValueError, TypeError, LookupError) as exc:
        raise HTTPException(status_code=502, detail="模型消息或工具调用校验失败") from exc
    return DiagnoseResponse(answer=answer)
