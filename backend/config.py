from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values


DEFAULT_ENV = Path(__file__).resolve().parents[1] / ".env"


@dataclass(frozen=True)
class Settings:
    base_url: str
    model: str
    api_key: str = field(repr=False)


def load_settings(path: Path = DEFAULT_ENV) -> Settings:
    if not path.is_file():
        raise ValueError("找不到配置文件，请配置项目根目录的 .env 或指定 --env-file")
    values = dotenv_values(path, encoding="utf-8-sig", interpolate=False)

    def required(name: str) -> str:
        value = (values.get(name) or "").strip()
        if not value:
            raise ValueError(f"配置文件缺少 {name}")
        return value

    base = required("LLM_BASE_URL").rstrip("/")
    url = urlsplit(base)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.query or url.fragment):
        raise ValueError("LLM_BASE_URL 应为不含凭据、查询参数或片段的 HTTPS 地址")
    return Settings(base, required("LLM_MODEL_ID"), required("LLM_API_KEY"))
