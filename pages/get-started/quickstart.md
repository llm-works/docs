# Hello World! agent

Build an agent with llm-gent, give it a model through llm-infer, and ask it a question. About
five minutes, and about fifty lines of Python.

## What you need

- Python 3.11 or newer.
- A model behind an OpenAI-compatible API: a local server (such as `llm-infer serve`, vLLM or
  Ollama) or a hosted provider with an API key. The model needs to support tool calls: the agent
  gives its answer through one.

## Install

```bash
pip install llm-gent
```

This installs the whole stack: llm-gent, llm-kelt, llm-saia, llm-infer and appinfra.

## The agent

Save this as `hello_world.py`:

```python
--8<-- "get-started/hello_world.py"
```

- `MODEL` says where your model is; llm-gent's default config covers the rest.
  [Connect a model](../how-to/connect-a-model.md) has the addresses of common servers.
- `PlatformFactory` builds the platform: what all agents of a program share, here the connection
  to the model. The end of the `with` block closes it.
- `build_agent` creates the agent on that platform from a plain config dict. `directive` is its
  system prompt, `chat` makes it answer questions, and `complete_task` is the tool it calls to
  give its answer.
- `agent.ask` sends one question and returns the answer. To continue the conversation, pass the
  answer's `session` to the next `ask`.

## Run it

Point it at your model and run it:

```bash
LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python hello_world.py
```

For a hosted provider, use its base URL and model name, and set `OPENAI_API_KEY`.

The agent answers:

```text
Hello!
```

## Next

- [Use a knowledge graph](../how-to/knowledge-and-memory.md): an agent that knows more than its
  model does.
- [llm-gent](../llm-gent/index.md): traits, agent configuration and the HTTP runtime.
- [llm-infer](../llm-infer/index.md): backends, routing and serving local models.
