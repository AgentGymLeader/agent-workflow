# agent-workflow

`agent-workflow` is a small Python project that shows a deterministic
multi-step agent loop. It keeps the moving parts visible: planning, tool
execution, verification, and one bounded retry.

The default client is a stub, so the project runs without API keys, provider
SDKs, or network access. A real LLM client can be plugged in by implementing
`LLMClient.complete(prompt: str) -> str` and passing it to `agentflow.run()`.

## What It Demonstrates

- A provider-agnostic `LLMClient` protocol.
- A deterministic `StubLLMClient` for local runs and tests.
- A registry of pure-function tools.
- A safe arithmetic tool based on a restricted AST parser, not dynamic code
  execution.
- A verifier that can request one retry and then stops.
- A structured trace for each run.

## Architecture

```mermaid
flowchart LR
    Planner --> Executor
    Executor --> Tools
    Tools --> Executor
    Executor --> Verifier
    Verifier -- one retry --> Planner
    Verifier --> Done
```

## Quickstart

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
python -m agentflow "add 2 and 3 then count the words in the result"
```

## Real LLM Client

Implement the protocol and pass the client into the runner:

```python
from agentflow import run


class MyLLMClient:
    def complete(self, prompt: str) -> str:
        return "[]"


trace = run("summarize this task", llm_client=MyLLMClient())
```

The client should return the same JSON step format used by the stub planner.
No provider package is required by this project.

## 日本語メモ

このプロジェクトは、小さなエージェント処理の流れを確認するための例です。
Planner がタスクを手順に分け、Executor が必要なツールを呼び出し、Verifier が
結果を確認します。再試行は 1 回だけに制限されています。

標準では `StubLLMClient` を使うため、API キーやネットワーク接続なしで実行で
きます。実際の LLM を使う場合は、`LLMClient.complete(prompt: str) -> str` を
実装したクライアントを `agentflow.run()` に渡します。

## License

MIT
