# DevPilot

DevPilot 是一个开发者支持助手，目标是结合 API 文档和请求记录排查接入问题，并在用户确认后创建待审工单。

> 订单查询从 v1 切换到 v2 后返回 403。请求号是 req-017，帮我查原因，先别提交权限申请。

这个例子里，排查时要区分旧版文档和当前接口要求，核对实际请求的拒绝原因，再判断是否需要申请权限。仅凭 403 无法确定根因。

## 当前状态

项目提供一份[合成案例](evals/cases/api-403.json)和两个[只读工具](backend/tools.py)。`get_request` 按请求号查询记录，`search_docs` 按接口版本匹配文档。[命令行入口](backend/main.py)调用 [diagnose](backend/diagnosis.py)，将 [LLM 客户端](backend/llm.py) 的 chat 方法交给 [Agent 循环](backend/agent.py)。[HTTP 接口](backend/api.py)处于开发中，当前合法请求返回 501。全文检索和工单服务尚未实现。

## 运行只读诊断

在项目根目录运行 `uv sync --locked`。参照 [.env.example](.env.example) 在本地配置 `.env`，也可用 `--env-file` 指向现有文件。仅从所选文件读取以下三项。

| 配置项 | 内容 |
| --- | --- |
| LLM_BASE_URL | 兼容 Chat Completions 的 HTTPS API 地址，包含服务商要求的版本路径，如 /v1。也可填完整的 /chat/completions 地址 |
| LLM_API_KEY | 模型服务凭据，仅保存在本地 |
| LLM_MODEL_ID | 支持函数调用的模型名 |

```shell
uv run --locked python -m backend.main
uv run --locked python -m backend.main "req-999 返回 403，是什么原因？"
uv run --locked python -m backend.main "订单返回 403，怎么排查？"
```

默认问题是 req-017 是否需要 orders:read。每次运行都会将问题和查询到的合成记录发给模型服务，产生实际用量。命令行默认最多 5 轮模型决策、2 次工具调用，可通过 `--max-steps` 和 `--max-calls` 设置。最后一轮关闭工具。

客户端请求流式响应，收齐一轮消息并校验后才允许执行工具。收到 HTTP 错误即停止。模型接口返回 HTTP 403 表示本次模型请求被拒绝，业务请求记录中的 403 则是待排查的数据。

## 现有测试

在仓库根目录使用 Python 3.11 或更新版本运行测试，无需密钥、数据库或第三方依赖。

```shell
python -m unittest discover -s tests -v
```

## 开发计划

1. **只读诊断**　接入请求记录和文档查询工具。证据不够时向用户追问，回答中标明文档版本及引用。
2. **受控操作**　核对租户权限，生成工单草稿。用户确认后才提交，超时重试时复用业务幂等键。
3. **评测与演示**　对比固定流程和模型选工具的效果，报告任务成功率、引用品质、延迟和模型用量。

## 目录约定

| 路径 | 内容 |
| --- | --- |
| `backend/` | Python 服务与 Agent 代码 |
| `tests/` | 可离线运行的自动化测试 |
| `evals/cases/` | 合成输入、工具返回样例与预期结果 |

仓库样例仅使用虚构数据。不要提交真实请求日志、访问凭证或内部文档。
