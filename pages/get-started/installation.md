# Installation

## Requirements

- Python 3.11 or newer.
- A model behind an OpenAI-compatible API: a local server (such as `llm-infer serve`, vLLM or
  Ollama) or a hosted provider with an API key.
- For llm-kelt only: PostgreSQL 16 or newer with the pgvector extension.

## The whole stack

```bash
pip install llm-gent
```

llm-gent depends on the other four packages, so this installs llm-gent, llm-kelt, llm-saia,
llm-infer and appinfra.

## Single packages

Each package also works on its own, with only what it depends on:

| Package | Install | Other LLM Works packages it brings in |
|---|---|---|
| llm-kelt | `pip install llm-kelt` | llm-infer, llm-saia, appinfra |
| llm-saia | `pip install llm-saia` | none |
| llm-infer | `pip install llm-infer` | appinfra |
| appinfra | `pip install appinfra` | none |

llm-infer has extras for more backends, for example `pip install 'llm-infer[anthropic]'` for
Anthropic, and `pip install 'llm-infer[runtime]'` to serve local models with `llm-infer serve`.
See [llm-infer](../llm-infer/index.md).

## PostgreSQL for llm-kelt

llm-kelt stores facts, feedback and its knowledge graph in PostgreSQL with pgvector. appinfra,
installed with it, starts one in a container (podman or docker) on port 25432:

```bash
appinfra pg up
```

`appinfra pg down` stops it. Any other PostgreSQL 16+ where the `vector` extension can be
installed works too; see the [llm-kelt quickstart](../llm-kelt/quickstart.md) for pointing
llm-kelt at it.

## Next

[Hello World! agent](quickstart.md): a first agent, in about thirty lines.
