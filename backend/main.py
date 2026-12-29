import argparse
from pathlib import Path
import sys

import httpx

from backend.config import DEFAULT_ENV, load_settings
from backend.diagnosis import diagnose


def main() -> int:
    parser = argparse.ArgumentParser(description="DevPilot 只读 API 诊断")
    parser.add_argument("question", nargs="?", default="req-017 返回 403，需要申请 orders:read 吗？")
    parser.add_argument("--env-file", type=Path, default=DEFAULT_ENV, help="默认使用项目根目录 .env")
    parser.add_argument("--max-steps", type=int, default=5, help="模型轮数上限，默认 5")
    parser.add_argument("--max-calls", type=int, default=2, help="工具次数上限，默认 2")
    args = parser.parse_args()
    if not args.question.strip() or args.max_steps < 1 or args.max_calls < 0:
        parser.error("问题不能为空，模型轮数至少为 1，工具次数不能为负数")

    try:
        settings = load_settings(args.env_file)
    except (ValueError, OSError) as exc:
        print(f"配置错误：{exc}", file=sys.stderr)
        return 2

    try:
        answer = diagnose(args.question, settings=settings,
                          max_steps=args.max_steps, max_calls=args.max_calls)
    except httpx.HTTPStatusError as exc:
        print(f"模型接口返回 HTTP {exc.response.status_code}，诊断未完成", file=sys.stderr)
        return 1
    except httpx.HTTPError as exc:
        print(f"模型请求失败（{type(exc).__name__}）", file=sys.stderr)
        return 1
    except (ValueError, TypeError, LookupError) as exc:
        print(f"模型消息或工具调用校验失败（{type(exc).__name__}）", file=sys.stderr)
        return 1

    print(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
