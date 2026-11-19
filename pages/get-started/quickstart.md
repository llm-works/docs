# Hello World! agent

Build an agent with llm-gent, give it a model through llm-infer, and ask it a question. About
five minutes, and about thirty lines of Python.

## What you need

- Python 3.11 or newer.
- A model behind an OpenAI-compatible API: a local server (such as `llm-infer serve`, vLLM or
  Ollama) or a hosted provider with an API key.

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

- `build_agent` creates the agent from a plain config dict. `traits.required` picks its
  capabilities: `llm` gives it a model, `directive` gives it a system prompt.
- `llm_config` describes one model backend. llm-infer talks to it; the same shape takes
  several backends, with routing and fallback between them.
- `ask` sends one user message. The directive is added as the system message on its own.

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

- [How-to guides](../how-to/index.md): an agent with a knowledge graph, typed extraction.
- [llm-gent](../llm-gent/index.md): traits, agent configuration and the HTTP runtime.
- [llm-infer](../llm-infer/index.md): backends, routing and serving local models.
