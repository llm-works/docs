# Connect a model

llm-infer talks to any server with an OpenAI-compatible API, local or hosted. It needs the
address, the model's name and, for a hosted provider, a key.

```bash
pip install llm-infer
```

Save this as `connect_a_model.py`:

```python
--8<-- "how-to/connect_a_model.py"
```

Run it with the values for your model:

```bash
LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python connect_a_model.py
```

| Model runs on | `LLM_BASE_URL` | Key |
|---|---|---|
| `llm-infer serve` or vLLM | `http://localhost:8000/v1` | none |
| Ollama | `http://localhost:11434/v1` | none |
| OpenAI | `https://api.openai.com/v1` | `OPENAI_API_KEY` |

## Claude

Install `pip install 'llm-infer[anthropic]'`, set `ANTHROPIC_API_KEY`, and create the client with:

```python
factory.anthropic(default_model="claude-opus-5-6")
```

## In an agent

llm-gent has a default model config, so an agent needs the same two or three values and nothing
else. The [Hello World! agent](../get-started/quickstart.md) shows where they go.

## Several models

To choose between models by name, or have one stand in when another fails, see
[LLMRouter](../llm-infer/client.md#llmrouter) and
[FallbackClient](../llm-infer/client.md#fallbackclient).
